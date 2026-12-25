"""Real Chromium/Pyodide smoke test against the built MkDocs site, mounted at /clarent/.

Install tests/playground-requirements.txt and `playwright install chromium`, build the
site, then run python tools/playground_smoke.py. No mocked Python or CDN responses.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import base64
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import threading
import zlib

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
for method in ("ach", "triz-matrix", "redteam"):
    sys.path.insert(0, str(ROOT / "methods" / method))
import csv
import io

from clarent_ach import engine as ach, i18n as ach_i18n, model as ach_model
from clarent_triz import engine as triz, model as triz_model
from clarent_redteam import engine as redteam, model as redteam_model


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if not self.path.startswith("/clarent/"):
            self.send_error(404)
            return
        self.path = self.path[len("/clarent"):]
        super().do_GET()

    def log_message(self, *args):
        pass


def report(page, method):
    return page.evaluate("method => lastResults[method].result", method)


def run(page, method):
    page.locator(f'[data-run="{method}"]').click()
    page.wait_for_function("method => !document.querySelector(`[data-run=\"${method}\"]`).disabled", arg=method)
    assert page.locator(f"#{method}-error").is_hidden(), page.locator(f"#{method}-error").inner_text()


def plain_errors(page):
    """No visible error may show a Python traceback; only the engine's own message."""
    for method in ('ach', 'triz', 'redteam', 'kt'):
        box = page.locator(f'#{method}-error')
        if box.is_visible():
            text = box.inner_text()
            assert 'Traceback' not in text and 'File "' not in text, text


def open_json(page):
    if not page.evaluate("document.getElementById('ach-json').open"):
        page.locator('#ach-json summary').click()


def ach_json(page):
    return json.loads(page.locator('#ach-input').input_value())


HYPOTHESES = ["Race in the cache warm-up", "Clock skew between runners", "Flaky network mock", "Something else"]
EVIDENCE = [  # text, ref, status, credibility, relevance, ratings for H1..H4
    ("Fails only with -n 4 | never with -n 1\nseen in 12 of 40 runs", "ci.log:120", "observed", "high", "high", "C I N C"),
    ('=HYPERLINK("http://example.invalid","x")', "@ops note", "observed", "medium", "high", "I C C N"),
    ("<script>window.__xss = 1</script> appears in a test name", "test_names.txt:3", "observed", "low", "medium", "N I II C"),
    ("+1 retry makes it pass", "-v output", "observed", "high", "medium", "C II I N"),
    ("Same failure on a single runner", "run 881", "observed", "medium", "medium", "CC I N N"),
    ("Pin the clock and rerun 50 times", "", "proposed", "medium", "high", "C I C N"),
]
TABLE_TEXT = {
    "en": {"blank": "Start a blank matrix", "incomplete": "This matrix is not finished yet.", "bad": "Invalid JSON",
           "ratings": "12 cells are not rated yet", "engine": "The engine says:", "undo": "Undo: bring back {}",
           "undo_blank": "Undo: bring back the previous matrix", "title": "Flaky CI suite", "question": "Why does test_sync fail only on CI?"},
    "es": {"blank": "Empezar una matriz en blanco", "incomplete": "Esta matriz aún no está terminada.", "bad": "JSON inválido",
           "ratings": "Hay 12 celdas sin valorar", "engine": "El motor dice:", "undo": "Deshacer: recuperar {}",
           "undo_blank": "Deshacer: recuperar la matriz anterior", "title": "Suite inestable en CI", "question": "¿Por qué test_sync falla solo en CI?"},
}


def native_ach(data, lang):
    ach_i18n.set_lang(lang)
    try:
        return json.loads(json.dumps(ach.to_dict(ach.score(ach_model.parse(data)))))
    finally:
        ach_i18n.set_lang("en")


def native_error(data, lang):
    ach_i18n.set_lang(lang)
    try:
        ach.score(ach_model.parse(data))
    except Exception as exc:  # the engine's own message, as the CLI prints it
        return str(exc)
    finally:
        ach_i18n.set_lang("en")
    raise AssertionError("expected an engine error")


def table_layout(page):
    """Below 640 px: stacked hypotheses and evidence cards. Above: a table. Never an inner vertical scroll."""
    box = page.evaluate("""() => { const b = document.getElementById('ach-table-box');
        return {sw: b.scrollWidth, cw: b.clientWidth, sh: b.scrollHeight, ch: b.clientHeight,
                page: document.documentElement.scrollWidth <= innerWidth, width: innerWidth}; }""")
    assert box["page"] and box["sh"] <= box["ch"] + 1, box
    if box["width"] <= 640:
        assert box["sw"] <= box["cw"] + 1, box
        lefts = page.evaluate("[...document.querySelectorAll('#ach-table .hyp-head')].map(el => Math.round(el.getBoundingClientRect().left))")
        assert len(set(lefts)) == 1, lefts
        labels = page.locator('#ach-table tbody tr').first.locator('.rating-label')
        assert labels.count() == page.locator('#ach-table .hyp-head').count() and labels.first.is_visible()
        assert labels.first.inner_text().startswith('H1 · ')
        assert page.evaluate("""[...document.querySelectorAll('#ach-table select, #ach-table textarea, #ach-table input')]
            .every(el => { const r = el.getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth; })""")
    else:
        assert not page.locator('.rating-label').first.is_visible()
        # The type select must show its longest option in full ("Observation", "Prueba propuesta").
        assert page.evaluate("""[...document.querySelectorAll('#ach-table select[data-kind=e-status]')].every(sel => {
            const cs = getComputedStyle(sel), ctx = document.createElement('canvas').getContext('2d');
            ctx.font = `${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
            const widest = Math.max(...[...sel.options].map(o => ctx.measureText(o.text).width));
            return sel.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight) - 18 >= widest; })""")


def unescaped_pipes(line):
    return sum(1 for i, ch in enumerate(line) if ch == "|" and (i == 0 or line[i - 1] != "\\"))


def table_editor_checks(page, lang):
    """Build a 4 x 6 matrix from blank with the table controls only, then exercise sync, removal and exports."""
    text = TABLE_TEXT[lang]
    page.locator('[data-method=ach]').click()
    assert page.locator('#ach-blank').inner_text() == text["blank"]
    before, case_index = page.locator('#ach-input').input_value(), page.evaluate("document.getElementById('case').selectedIndex")
    page.locator('#ach-blank').click()
    assert page.locator('#ach-undo').inner_text() == text["undo_blank"]
    page.locator('#ach-undo').click()
    assert page.locator('#ach-input').input_value() == before and page.locator('#ach-undo').is_hidden()
    assert page.evaluate("document.getElementById('case').selectedIndex") == case_index
    assert page.evaluate("document.activeElement.id") == 'ach-blank'
    page.locator('#ach-blank').click()
    assert page.evaluate("document.activeElement.id") == 'ach-h-text-0'
    assert page.locator('#ach-table thead .hyp-head').count() == 4
    assert page.locator('#ach-table tbody tr').count() == 3
    blank = ach_json(page)
    assert [h["text"] for h in blank["hypotheses"]] == [""] * 4 and [e["text"] for e in blank["evidence"]] == [""] * 3
    page.locator('[data-run=ach]').click()
    page.wait_for_function("!document.querySelector('[data-run=ach]').disabled")
    message = page.locator('#ach-error').inner_text()
    assert text["incomplete"] in message and "H1, H2, H3, H4" in message and "E1, E2, E3" in message, message
    assert text["ratings"] in message, message
    assert message.endswith(f'{text["engine"]} {native_error(blank, lang)}'), message
    plain_errors(page)
    assert page.locator('#ach-results').inner_text() == ''

    # Keyboard only: Enter on "add evidence" adds a row and moves focus into its text box.
    page.locator('#ach-add-evidence').focus()
    assert page.locator('#ach-undo').is_visible()
    page.keyboard.press('Enter')
    assert page.evaluate("document.activeElement.id") == 'ach-e-text-3'
    assert page.locator('#ach-undo').is_hidden()
    page.keyboard.type('typed with the keyboard')
    assert ach_json(page)["evidence"][3]["text"] == 'typed with the keyboard'
    page.locator('#ach-add-evidence').click()
    page.locator('#ach-add-evidence').click()
    assert page.locator('#ach-table tbody tr').count() == 6
    assert [e["id"] for e in ach_json(page)["evidence"]] == ["E1", "E2", "E3", "E4", "E5", "E6"]

    page.fill('#ach-analysis-title', text["title"])
    page.fill('#ach-question', text["question"])
    for i, statement in enumerate(HYPOTHESES):
        page.fill(f'#ach-h-text-{i}', statement)
    page.locator('#ach-h-ca-3').check()
    for j, (body, ref, status, cred, rel, ratings) in enumerate(EVIDENCE):
        page.fill(f'#ach-e-text-{j}', body)
        page.fill(f'#ach-e-ref-{j}', ref)
        page.select_option(f'#ach-e-status-{j}', status)
        page.select_option(f'#ach-e-cred-{j}', cred)
        page.select_option(f'#ach-e-rel-{j}', rel)
        for i, rating in enumerate(ratings.split()):
            page.select_option(f'#ach-r-{j}-{i}', rating)
    expected = {
        "title": text["title"], "question": text["question"],
        "hypotheses": [{"id": f"H{i + 1}", "text": h} for i, h in enumerate(HYPOTHESES)],
        "evidence": [{"id": f"E{j + 1}", "text": body, "ref": ref, "status": status, "credibility": cred,
                      "relevance": rel, "ratings": dict(zip(["H1", "H2", "H3", "H4"], ratings.split()))}
                     for j, (body, ref, status, cred, rel, ratings) in enumerate(EVIDENCE)],
    }
    expected["hypotheses"][3]["catch_all"] = True
    assert ach_json(page) == expected
    run(page, 'ach')
    assert report(page, 'ach') == native_ach(expected, lang)
    assert page.evaluate("document.querySelectorAll('#ach script').length === 0 && window.__xss === undefined")
    assert '<script>window.__xss = 1</script>' in page.locator('#ach-results').inner_text()
    assert page.locator('#ach-e-text-2').input_value() == EVIDENCE[2][0]

    # Every control in the ACH panel has an accessible name.
    unnamed = page.evaluate("""() => [...document.querySelectorAll('#ach button, #ach input, #ach select, #ach textarea')]
        .filter(el => !((el.getAttribute('aria-label') || [...(el.labels || [])].map(l => l.textContent).join(' ')
                         || (el.tagName === 'BUTTON' ? el.textContent : '')).trim()))
        .map(el => el.id || el.outerHTML.slice(0, 80))""")
    assert not unnamed, unnamed

    # Table -> JSON.
    page.select_option('#ach-r-0-1', 'II')
    assert ach_json(page)["evidence"][0]["ratings"]["H2"] == 'II'
    assert page.locator('#ach-r-0-1').evaluate("el => el.parentElement.classList.contains('inconsistent')")
    page.select_option('#ach-r-0-1', '')
    assert "H2" not in ach_json(page)["evidence"][0]["ratings"]
    page.select_option('#ach-r-0-1', 'I')
    assert ach_json(page) == expected

    # JSON -> table, with fields the table does not show.
    open_json(page)
    edited = json.loads(json.dumps(expected))
    edited["hypotheses"][0]["text"] = "Edited in JSON"
    edited["x_note"] = {"keep": [1, 2]}
    edited["refute_threshold"] = 6
    edited["evidence"][1]["x_extra"] = "kept"
    edited["evidence"][1]["cost"] = "low"
    edited["hypotheses"][2]["x_h"] = True
    page.fill('#ach-input', json.dumps(edited, ensure_ascii=False))
    assert page.locator('#ach-h-text-0').input_value() == "Edited in JSON"

    # Remove a column: its ratings leave every row, other fields survive, ids stay stable.
    before = page.locator('#ach-input').input_value()
    page.locator('#ach-h-del-1').click()
    assert page.locator('#ach-undo').inner_text() == text["undo"].format("H2")
    page.locator('#ach-undo').click()
    assert page.locator('#ach-input').input_value() == before
    assert page.locator('#ach-table thead .hyp-head').count() == 4 and page.locator('#ach-r-0-1').input_value() == 'I'
    assert page.evaluate("document.activeElement.id") == 'ach-h-del-1'
    page.locator('#ach-h-del-1').click()
    data = ach_json(page)
    assert [h["id"] for h in data["hypotheses"]] == ["H1", "H3", "H4"]
    assert all("H2" not in e["ratings"] for e in data["evidence"])
    assert page.locator('#ach-table thead .hyp-head').count() == 3
    assert data["x_note"] == {"keep": [1, 2]} and data["refute_threshold"] == 6 and data["hypotheses"][1]["x_h"] is True
    assert data["evidence"][1]["x_extra"] == "kept" and data["evidence"][1]["cost"] == "low"
    page.locator('#ach-add-hypothesis').click()
    assert ach_json(page)["hypotheses"][-1] == {"id": "H5", "text": ""} and page.locator('#ach-undo').is_hidden()
    page.locator('#ach-h-del-3').click()
    before = page.locator('#ach-input').input_value()
    page.locator('#ach-e-del-5').click()
    assert page.locator('#ach-table tbody tr').count() == 5
    assert page.locator('#ach-undo').inner_text() == text["undo"].format("E6")
    page.locator('#ach-undo').click()
    assert page.locator('#ach-input').input_value() == before and page.locator('#ach-table tbody tr').count() == 6
    page.locator('#ach-e-del-5').click()
    page.locator('#ach-add-evidence').click()
    assert ach_json(page)["evidence"][-1]["id"] == "E6"
    page.locator('#ach-e-del-5').click()
    data = ach_json(page)
    assert len(data["evidence"]) == 5 and data["evidence"][1]["x_extra"] == "kept"
    run(page, 'ach')
    scored = report(page, 'ach')
    assert scored == native_ach(data, lang)

    # Exports: CSV quoting and formula neutralisation, Markdown escaping, engine ranking.
    with page.expect_download() as info:
        page.locator('#ach-csv').click()
    assert info.value.suggested_filename == 'ach-matrix.csv'
    raw = Path(info.value.path()).read_bytes().decode('utf-8')
    assert raw.startswith('\ufeff') and raw.endswith('\r\n')
    assert '"\'=HYPERLINK(""http://example.invalid"",""x"")"' in raw
    rows = list(csv.reader(io.StringIO(raw[1:], newline='')))
    cells = [c for row in rows for c in row]
    assert ["'=HYPERLINK(\"http://example.invalid\",\"x\")", "'@ops note"] == next(r for r in rows if r and r[0] == "E2")[1:3]
    e4 = next(r for r in rows if r and r[0] == "E4")
    assert e4[1:3] == ["'+1 retry makes it pass", "'-v output"]
    assert EVIDENCE[0][0] in cells and EVIDENCE[2][0] in cells
    assert not any(c[:1] in "=+-@" and c for c in cells), [c for c in cells if c[:1] in "=+-@" and c]
    ranking = [r for r in rows if len(r) == 5 and r[1] in {s["id"] for s in scored["scores"]}]
    assert [(int(r[0]), r[1], r[2], int(r[3])) for r in ranking] == \
        [(s["rank"], s["id"], s["text"], s["inconsistency"]) for s in scored["scores"]]
    with page.expect_download() as info:
        page.locator('#ach-md').click()
    assert info.value.suggested_filename == 'ach-matrix.md'
    md = Path(info.value.path()).read_bytes().decode('utf-8')
    assert 'Fails only with -n 4 \\| never with -n 1<br>seen in 12 of 40 runs' in md
    assert '\\<script\\>window.\\_\\_xss = 1\\</script\\>' in md and '<script>' not in md
    table_lines = [line for line in md.splitlines() if line.startswith('|')]
    for line in table_lines:
        assert unescaped_pipes(line) in {4, 5, 6, 10}, line
    leader = next(s for s in scored["scores"])
    assert f'| {leader["rank"]} | {leader["id"]} |' in md

    # Invalid JSON keeps the last valid table and locks it until the JSON parses again.
    good = page.locator('#ach-input').input_value()
    page.fill('#ach-input', '{"hypotheses":')
    assert page.locator('#ach-error').is_visible() and text["bad"] in page.locator('#ach-error').inner_text()
    plain_errors(page)
    assert page.locator('#ach-table tbody tr').count() == 5 and page.locator('#ach-h-text-0').input_value() == "Edited in JSON"
    assert page.evaluate("document.getElementById('ach-editor').disabled") and page.locator('#ach-table-locked').is_visible()
    assert page.locator('#ach-h-text-0').is_disabled() and page.locator('#ach-add-evidence').is_disabled()
    assert page.locator('#ach-csv').is_disabled()
    page.fill('#ach-input', good)
    assert page.locator('#ach-error').is_hidden() and page.locator('#ach-table-locked').is_hidden()
    assert not page.evaluate("document.getElementById('ach-editor').disabled") and page.locator('#ach-r-0-0').is_enabled()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    assert page.evaluate('localStorage.length === 0 && sessionStorage.length === 0')


def check_requests(requests, context):
    assert all(method == 'GET' for method, _ in requests), requests
    assert all(u.startswith(('http://127.0.0.1:', 'https://cdn.jsdelivr.net/pyodide/')) for _, u in requests), requests
    assert not context.cookies()


def compress_fragment(raw_bytes):
    co = zlib.compressobj(level=6, wbits=-15)
    comp = co.compress(raw_bytes) + co.flush()
    return base64.urlsafe_b64encode(comp).decode("ascii").rstrip("=")


def open_fresh(browser, target_url, *, wait_results=True):
    ctx = browser.new_context(viewport={"width": 1280, "height": 900}, permissions=["clipboard-read", "clipboard-write"])
    pg = ctx.new_page()
    errs, reqs = [], []
    pg.on("pageerror", lambda err: errs.append(str(err)))
    pg.on("request", lambda req: reqs.append((req.method, req.url)))
    pg.goto(target_url)
    pg.wait_for_function("ready && !!lastResults.ach" if wait_results else "ready", timeout=180000)
    assert not errs, errs
    check_requests(reqs, ctx)
    assert "Traceback" not in pg.locator("body").inner_text()
    assert pg.evaluate("localStorage.length === 0 && sessionStorage.length === 0")
    return ctx, pg


def share_link_checks(browser, page, url, cases):
    """Verify share links: 10 real cases, rich 4x6 round-trip, oversized, damaged, bomb, wrong-version, start=blank."""
    prod_base = "https://joaquincuevas.github.io/clarent/playground/"
    case_links = {}
    print("Share link lengths for the 10 real ACH cases:")
    for case in cases:
        page.select_option('#case', case['id'])
        page.wait_for_function("!document.querySelector('[data-run=ach]').disabled")
        page.locator('#ach-share').click()
        page.wait_for_function("document.getElementById('ach-share').textContent === 'Link copied'")
        link = page.evaluate("navigator.clipboard.readText()")
        assert link.startswith(url + "#ach=v1."), link[:80]
        assert len(link) <= 8000, (case['id'], len(link))
        prod_len = len(prod_base + "#" + link.split("#", 1)[1])
        case_links[case['id']] = link
        print(f"  {case['id']:20s} {prod_len} chars")

    # Round-trip a real case in a fresh browser context.
    first = cases[0]
    ctx, fresh = open_fresh(browser, case_links[first['id']], wait_results=True)
    try:
        assert ach_json(fresh) == first['analysis']
        assert report(fresh, 'ach') == native_ach(first['analysis'], 'en')
        assert fresh.locator('#ach-link-banner').is_visible()
        assert "shared link" in fresh.locator('#ach-link-banner').inner_text().lower()
        assert fresh.evaluate("location.hash") == ""
        assert fresh.evaluate("document.getElementById('case').selectedIndex") == -1
    finally:
        ctx.close()
    print(f"PASS: real case ({first['id']}) round-trips through a share link in a fresh context")

    # Round-trip a 4 x 6 matrix with accents, emoji, quotes and <script>.
    rich = {
        "title": 'Análisis rápido 🧪 — "quotes" & \'ticks\' <script>window.__xss=2</script>',
        "question": "¿Por qué falló el envío con café, naïve, über, ñandú y 🔥?",
        "hypotheses": [
            {"id": "H1", "text": 'Caché con "comillas" y acentos (áéíóú)'},
            {"id": "H2", "text": "Timeout en red ⚠️ con 'apóstrofos'"},
            {"id": "H3", "text": "<script>window.__xss=3</script> en encabezado"},
            {"id": "H4", "text": "Otra causa 🤷", "catch_all": True},
        ],
        "evidence": [
            {"id": "E1", "text": 'Log: "timeout" en café-01 🔥', "ref": "https://example.invalid/log?a=1", "status": "observed", "credibility": "high", "relevance": "high", "ratings": {"H1": "I", "H2": "CC", "H3": "I", "H4": "N"}},
            {"id": "E2", "text": "Sin error con caché vacía (ñandú)", "ref": "javascript:alert(1)", "status": "observed", "credibility": "high", "relevance": "medium", "ratings": {"H1": "C", "H2": "I", "H3": "N", "H4": "N"}},
            {"id": "E3", "text": "<script>window.__xss=4</script> literal en payload", "ref": "<script>window.__xss=5</script>", "status": "observed", "credibility": "medium", "relevance": "high", "ratings": {"H1": "N", "H2": "C", "H3": "II", "H4": "N"}},
            {"id": "E4", "text": "Reintento con “comillas curvas” y `backticks`", "ref": "ops.log:42", "status": "observed", "credibility": "medium", "relevance": "medium", "ratings": {"H1": "II", "H2": "C", "H3": "I", "H4": "N"}},
            {"id": "E5", "text": "Misma latencia en nodo über-2 🧪", "ref": "metrics:99", "status": "observed", "credibility": "low", "relevance": "medium", "ratings": {"H1": "N", "H2": "CC", "H3": "N", "H4": "N"}},
            {"id": "E6", "text": "Probar con proxy desactivado — ¿se repite?", "ref": "", "status": "proposed", "credibility": "high", "relevance": "high", "ratings": {"H1": "I", "H2": "CC", "H3": "N", "H4": "N"}},
        ],
    }
    open_json(page)
    page.fill('#ach-input', json.dumps(rich, ensure_ascii=False))
    page.locator('#ach-share').click()
    page.wait_for_function("document.getElementById('ach-share').textContent === 'Link copied'")
    rich_link = page.evaluate("navigator.clipboard.readText()")
    ctx, fresh = open_fresh(browser, rich_link, wait_results=True)
    try:
        assert ach_json(fresh) == rich
        assert report(fresh, 'ach') == native_ach(rich, 'en')
        assert fresh.locator('#ach-link-banner').is_visible()
        assert fresh.evaluate("location.hash") == ""
        assert fresh.evaluate("window.__xss === undefined && document.querySelectorAll('#ach script').length === 0")
        assert fresh.evaluate("document.querySelectorAll('#ach a[href*=\"example.invalid\"], #ach a[href^=\"javascript:\"]').length === 0")
        assert fresh.locator('#ach-e-ref-0').input_value() == "https://example.invalid/log?a=1"
        assert fresh.locator('#ach-e-ref-1').input_value() == "javascript:alert(1)"
    finally:
        ctx.close()
    print("PASS: 4 x 6 matrix with accents, emoji, quotes and <script> round-trips safely")

    # Oversized matrix refused when generating a link.
    rng = random.Random(42)
    alphabet = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    huge = {
        "title": "Oversized matrix",
        "hypotheses": [{"id": "H1", "text": "A"}, {"id": "H2", "text": "B"}],
        "evidence": [
            {"id": f"E{i}", "text": "".join(rng.choices(alphabet, k=500)), "ref": f"r:{i}",
             "status": "observed", "credibility": "medium", "relevance": "medium", "ratings": {"H1": "C", "H2": "I"}}
            for i in range(1, 25)
        ],
    }
    page.fill('#ach-input', json.dumps(huge))
    page.locator('#ach-share').click()
    page.locator('#ach-error').wait_for(state='visible', timeout=5000)
    err_text = page.locator('#ach-error').inner_text()
    assert "too large" in err_text.lower() and "json" in err_text.lower() and "markdown" in err_text.lower(), err_text
    plain_errors(page)
    page.select_option('#case', first['id'])
    page.wait_for_function("!document.querySelector('[data-run=ach]').disabled")
    if page.evaluate("document.getElementById('ach-json').open"):
        page.locator('#ach-json summary').click()
    print("PASS: oversized matrix refuses link creation and directs to JSON/Markdown")

    # Damaged, decompression-bomb, wrong-version and invalid-structure links show plain messages and stay usable.
    bomb = compress_fragment(b" " * (300 * 1024))
    invalid_struct = compress_fragment(json.dumps({"hypotheses": "not-a-list"}).encode("utf-8"))
    bad_cases = [
        ("damaged-chars", f"{url}#ach=v1.not_valid!!!", "damaged"),
        ("damaged-deflate", f"{url}#ach=v1.AAAA", "damaged"),
        ("oversized-bomb", f"{url}#ach=v1.{bomb}", "too large"),
        ("wrong-version", f"{url}#ach=v99.eJw", "unsupported format (v99)"),
        ("invalid-structure", f"{url}#ach=v1.{invalid_struct}", "valid ach matrix"),
    ]
    for label, bad_url, expected_phrase in bad_cases:
        ctx, fresh = open_fresh(browser, bad_url, wait_results=True)
        try:
            banner = fresh.locator('#ach-link-banner')
            assert banner.is_visible(), label
            assert expected_phrase in banner.inner_text().lower(), (label, banner.inner_text())
            assert fresh.evaluate("location.hash") == "", label
            # Page remains usable: default case loaded and scored.
            assert report(fresh, 'ach') == native_ach(first['analysis'], 'en'), label
        finally:
            ctx.close()
    print("PASS: damaged, oversized (bomb), wrong-version and invalid links show plain messages and stay usable")

    # A link pasted into an open tab only changes the hash: it must load, and undo must bring the old matrix back.
    ctx, fresh = open_fresh(browser, url, wait_results=True)
    try:
        before = fresh.locator('#ach-input').input_value()
        last = cases[-1]
        fresh.evaluate("hash => { location.hash = hash }", case_links[last['id']].split('#', 1)[1])
        fresh.wait_for_function("title => JSON.parse(document.querySelector('#ach-input').value).title === title", arg=last['analysis'].get('title'))
        assert json.loads(fresh.locator('#ach-input').input_value()) == last['analysis']
        assert fresh.evaluate("location.hash") == ""
        fresh.locator('#ach-undo').click()
        assert fresh.locator('#ach-input').input_value() == before
        fresh.evaluate("location.hash = 'ach=v1.AAAA'")
        fresh.wait_for_function("document.querySelector('#ach-link-banner').classList.contains('is-error')")
        assert 'unchanged' in fresh.locator('#ach-link-banner').inner_text()
        assert fresh.locator('#ach-input').input_value() == before
    finally:
        ctx.close()
    print("PASS: a link pasted into an open tab loads, can be undone, and a damaged one changes nothing")

    # ?method=ach&start=blank opens a blank 4 x 3 matrix directly.
    ctx, fresh = open_fresh(browser, f"{url}?method=ach&start=blank", wait_results=False)
    try:
        assert fresh.locator('#ach-table thead .hyp-head').count() == 4
        assert fresh.locator('#ach-table tbody tr').count() == 3
        blank = ach_json(fresh)
        assert [h["text"] for h in blank["hypotheses"]] == [""] * 4
        assert [e["text"] for e in blank["evidence"]] == [""] * 3
        assert fresh.evaluate("document.getElementById('case').selectedIndex") == -1
        assert fresh.locator('#case-source').is_hidden()
        assert fresh.locator('#ach-error').is_hidden()
        assert fresh.locator('#ach-results').inner_text() == ""
    finally:
        ctx.close()
    print("PASS: ?method=ach&start=blank opens a blank matrix directly")


def native_kt_cli(lang):
    kt_dir = ROOT / "evals/kt/pytest-unittest-skip"
    meta = json.loads((kt_dir / "case.json").read_text(encoding="utf-8"))
    opts = meta["options"]
    base = [
        sys.executable, "-m", "clarent", "--lang", lang, "kt",
    ]
    common = [
        str(kt_dir / "runs.csv"),
        "--outcome", opts["outcome"],
        "--time", opts["time_col"],
        "--when", opts["when"],
        "--dims", opts["dims"],
        "--changes", str(kt_dir / "changes.json"),
    ]
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    rep = subprocess.run(base + ["analyze"] + common + ["--format", "json"],
                         env=env, capture_output=True, text=True, check=True)
    to_ach = subprocess.run(base + ["to-ach"] + common,
                            env=env, capture_output=True, text=True, check=True)
    return json.loads(rep.stdout), json.loads(to_ach.stdout)


def kt_checks(page, lang):
    """Verify KT parity and kt to-ach handoff against the native CLI, plus custom table and bad table."""
    expected_rep, expected_ach = native_kt_cli(lang)
    page.locator('[data-method=kt]').click()
    page.wait_for_function(
        "lang => !document.querySelector('[data-run=kt]').disabled && !!lastResults.kt && lastResults.kt.lang === lang",
        arg=lang,
    )
    assert page.locator('#kt-error').is_hidden(), page.locator('#kt-error').inner_text()
    assert report(page, 'kt') == expected_rep, lang
    results_text = page.locator('#kt-results').inner_text()
    assert '#9352' in results_text and '62ca6426' in results_text, results_text
    assert '∈' not in results_text and '∧' not in results_text, results_text
    expected_clause = (
        'run is #9352 or #9358, and sha is b8570390 or fd90f701'
        if lang == 'en'
        else 'run es #9352 o #9358, y sha es b8570390 o fd90f701'
    )
    assert expected_clause in results_text, results_text
    assert '--' not in page.locator('#kt-results').text_content(), page.locator('#kt-results').text_content()
    dim_vals = page.evaluate("[...document.querySelectorAll('#kt-dims-list input[type=checkbox]')].map(i => i.value)")
    assert 'failed' not in dim_vals and 'started' not in dim_vals and 'job' in dim_vals, dim_vals
    links = page.evaluate(
        "[...document.querySelectorAll('#kt-results a')].map(a => [a.href, a.target, a.rel])"
    )
    assert links and all(h.startswith('https://') and tgt == '_blank' and rel == 'noopener noreferrer' for h, tgt, rel in links), links

    # Every control in the KT panel has an accessible name.
    unnamed = page.evaluate("""() => [...document.querySelectorAll('#kt button, #kt input, #kt select, #kt textarea')]
        .filter(el => !((el.getAttribute('aria-label') || [...(el.labels || [])].map(l => l.textContent).join(' ')
                         || (el.tagName === 'BUTTON' ? el.textContent : '')).trim()))
        .map(el => el.id || el.outerHTML.slice(0, 80))""")
    assert not unnamed, unnamed

    # Edit ACH first, then chain kt -> ACH and verify undo brings back the unsaved ACH edit.
    page.locator('[data-method=ach]').click()
    page.fill('#ach-analysis-title', f'Unsaved ACH edit ({lang})')
    before_ach = page.locator('#ach-input').input_value()
    page.locator('[data-method=kt]').click()
    page.locator('#kt-to-ach').click()
    page.locator('#ach').wait_for(state='visible', timeout=10000)
    assert ach_json(page) == expected_ach, lang
    assert page.locator('#ach-link-banner').is_visible()
    assert page.locator('#ach-undo').is_visible()
    page.locator('#ach-undo').click()
    assert page.locator('#ach-input').input_value() == before_ach
    assert page.locator('#ach-undo').is_hidden()

    # Custom JSON table with outcome named 'status': says failures, shows ∞ for inf RR.
    page.locator('[data-method=kt]').click()
    small = [
        {"env": "prod" if i < 6 else "stage", "region": "us" if i % 2 else "eu", "status": 1 if i < 6 else 0}
        for i in range(12)
    ]
    page.fill('#kt-runs', json.dumps(small))
    if not page.evaluate("document.getElementById('kt-changes-details').open"):
        page.locator('#kt-changes-details summary').click()
    page.fill('#kt-changes', '')
    opts = page.evaluate("[...document.querySelectorAll('#kt-outcome option')].map(o => o.value)")
    assert opts == ['env', 'region', 'status'], opts
    page.select_option('#kt-outcome', 'status')
    page.select_option('#kt-time', '')
    dim_vals = page.evaluate("[...document.querySelectorAll('#kt-dims-list input[type=checkbox]')].map(i => i.value)")
    assert dim_vals == ['env', 'region'], dim_vals
    run(page, 'kt')
    assert any(d['dim'] == 'env' and d['value'] == 'prod' for d in report(page, 'kt')['distinctions'])
    custom_text = page.locator('#kt-results').inner_text()
    assert ('6 failures' in custom_text and 'Fails in 6/12 rows' in custom_text) if lang == 'en' else ('6 fallos' in custom_text and 'Falla en 6/12 filas' in custom_text), custom_text
    assert '∞' in custom_text and '\tinf\t' not in custom_text, custom_text

    # Semicolon- and tab-separated tables (Excel Spanish / TSV) with quoted values.
    semi = 'env;note;status\n' + '\n'.join(
        f'{"prod" if i < 6 else "stage"};"a;b";{1 if i < 6 else 0}' for i in range(12)
    )
    page.fill('#kt-runs', semi)
    assert page.evaluate("[...document.querySelectorAll('#kt-outcome option')].map(o => o.value)") == ['env', 'note', 'status']
    run(page, 'kt')
    assert any(d['dim'] == 'env' and d['value'] == 'prod' for d in report(page, 'kt')['distinctions'])
    tsv = 'env\tstatus\n' + '\n'.join(f'{"prod" if i < 6 else "stage"}\t{1 if i < 6 else 0}' for i in range(12))
    page.fill('#kt-runs', tsv)
    assert page.evaluate("[...document.querySelectorAll('#kt-outcome option')].map(o => o.value)") == ['env', 'status']
    run(page, 'kt')
    assert any(d['dim'] == 'env' and d['value'] == 'prod' for d in report(page, 'kt')['distinctions'])

    # Send to ACH when nothing stands out gives a plain browser message.
    flat = 'env,status\n' + '\n'.join(f'{"a" if i % 2 else "b"},{1 if i < 6 else 0}' for i in range(12))
    page.fill('#kt-runs', flat)
    run(page, 'kt')
    page.locator('#kt-to-ach').click()
    page.wait_for_function("!document.querySelector('#kt-to-ach').disabled")
    nothing_err = page.locator('#kt-error').inner_text()
    assert ('no hypothesis to send' in nothing_err) if lang == 'en' else ('no hay hipótesis que enviar' in nothing_err), nothing_err
    assert '--' not in nothing_err and 'nothing to import' not in nothing_err, nothing_err

    # Broken JSON says invalid JSON with no CLI flags.
    page.fill('#kt-runs', '[{"a":1,')
    page.locator('[data-run=kt]').click()
    page.wait_for_function("!document.querySelector('[data-run=kt]').disabled")
    bad_json_err = page.locator('#kt-error').inner_text()
    assert ('Invalid JSON' in bad_json_err) if lang == 'en' else ('JSON inválido' in bad_json_err), bad_json_err
    assert '--' not in bad_json_err, bad_json_err

    # Bad table shows a plain error message with no Python traceback and no CLI flags.
    page.fill('#kt-runs', 'os,failed\nlinux,maybe\nmacos,0\n')
    page.locator('[data-run=kt]').click()
    page.wait_for_function("!document.querySelector('[data-run=kt]').disabled")
    assert page.locator('#kt-error').is_visible()
    assert '--' not in page.locator('#kt-error').inner_text()
    assert page.locator('#kt-results').inner_text() == ''
    plain_errors(page)

    # Restore preloaded pytest example cleanly.
    page.locator('#kt-example').click()
    page.wait_for_function("!document.querySelector('[data-run=kt]').disabled")
    assert report(page, 'kt') == expected_rep, lang


def main():
    script = (ROOT/'docs/playground/playground.js').read_text(encoding='utf-8')
    assert not any(api in script for api in ('innerHTML', 'outerHTML', 'insertAdjacentHTML', 'document.write')), \
        "playground.js must put text into the DOM with textContent or value"
    artifacts = Path(os.environ["PLAYGROUND_ARTIFACT_DIR"]) if os.environ.get("PLAYGROUND_ARTIFACT_DIR") else None
    if artifacts:
        artifacts.mkdir(parents=True, exist_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(ROOT / "site")))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_port}/clarent/playground/"
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            context = browser.new_context(viewport={"width":1440,"height":1000}, permissions=["clipboard-read", "clipboard-write"])
            page = context.new_page()
            errors, console_errors = [], []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("console", lambda msg: msg.type == "error" and console_errors.append(msg.text))
            requests = []
            page.on("request", lambda request: requests.append((request.method, request.url)))
            page.goto(url)
            page.wait_for_function("ready && !!lastResults.ach", timeout=180000)
            assert page.locator('#runtime').inner_text().startswith('Python ready')
            cases = json.loads((ROOT / "docs/playground/cases.json").read_text(encoding="utf-8"))
            assert page.locator('#case option').count() == len(cases)
            for case in cases:
                page.select_option('#case', case['id'])
                page.wait_for_function("!document.querySelector('[data-run=ach]').disabled")
                expected = json.loads(json.dumps(ach.to_dict(ach.score(ach_model.parse(case['analysis'])))))
                assert report(page, 'ach') == expected, case['id']
            assert page.locator('.matrix td.inconsistent').count() > 0
            assert page.locator('#ach-results').inner_text().find('Sensitivity analysis') >= 0
            if artifacts:
                page.screenshot(path=str(artifacts/'playground-desktop.png'), full_page=True)
            print(f"PASS: all {len(cases)} real ACH cases match native Python")

            share_link_checks(browser, page, url, cases)

            page.locator('#copy-cli').click()
            command = page.locator('#cli-output').input_value()
            assert 'clarent --lang en ach score analysis.json --format json' in command
            assert page.evaluate('navigator.clipboard.readText()') == command
            exported = json.loads(command.split("\n", 1)[1].split('\nCLARENT_JSON\n')[0])
            with tempfile.TemporaryDirectory() as folder:
                path = Path(folder) / 'analysis.json'
                path.write_text(json.dumps(exported), encoding='utf-8')
                result = subprocess.run([sys.executable,'-m','clarent','--lang','en','ach','score',str(path),'--format','json'],
                                        env={**os.environ,'PYTHONPATH':str(ROOT/'src')},capture_output=True,text=True,check=True)
                assert json.loads(result.stdout) == report(page,'ach')
            assert not page.evaluate("document.getElementById('ach-json').open")
            open_json(page)
            page.fill('#ach-input','{"hypotheses":')
            page.locator('[data-run=ach]').click()
            assert page.locator('#ach-error').is_visible()
            assert page.locator('#ach-results').inner_text() == ''
            page.select_option('#case',cases[0]['id'])
            page.wait_for_function("!document.querySelector('[data-run=ach]').disabled")
            print("PASS: CLI JSON round-trip and invalid JSON recovery")

            page.set_viewport_size({'width':1280,'height':900})
            table_editor_checks(page, 'en')
            assert any('Traceback' in text for text in console_errors), "the full engine error stays in the console"
            table_layout(page)
            if artifacts:
                page.screenshot(path=str(artifacts/'playground-ach-table.png'), full_page=True)
            print("PASS: ACH table editor builds a 4 x 6 matrix from blank, syncs with JSON, undoes, exports CSV/Markdown (English)")

            page.locator('[data-method=triz]').click()
            page.select_option('#improving','9'); page.select_option('#worsening','36')
            run(page,'triz')
            expected = triz.lookup_dict(triz.lookup(triz_model.load(),'9','36'))
            assert report(page,'triz') == expected
            assert page.locator('#triz-results .example').count() > 0
            page.select_option('#worsening','9'); run(page,'triz')
            assert 'Pick different parameters' in page.locator('#triz-results').inner_text()
            print("PASS: TRIZ native lookup parity, software examples, diagonal cell")

            page.locator('[data-method=redteam]').click()
            run(page,'redteam')
            example_dir=ROOT/'methods/redteam/examples/pr'
            data=json.loads((example_dir/'findings.json').read_text(encoding='utf-8'))
            findings=redteam_model.parse(data,example_dir)
            expected=json.loads(json.dumps(redteam.to_dict(redteam.analyze(findings),findings.title)))
            assert report(page,'redteam') == expected
            assert report(page,'redteam')['attacks']
            data['attacks'][0]['quote']='This quote is not in the supplied target files.'
            page.fill('#redteam-input',json.dumps(data)); run(page,'redteam')
            assert any(r['id']=='X1' and r['code']=='quote_not_found' for r in report(page,'redteam')['rejected'])
            page.fill('#target-input','{}'); page.locator('[data-run=redteam]').click()
            page.wait_for_function("!document.querySelector('[data-run=redteam]').disabled")
            assert page.locator('#redteam-error').inner_text() == 'Supply target files as a JSON object: {"path": "file contents"}.'
            plain_errors(page)
            page.locator('#redteam-example').click(); run(page,'redteam')
            page.fill('#target-input','{"../escape.txt":"not allowed"}');page.locator('[data-run=redteam]').click()
            page.wait_for_function("!document.querySelector('[data-run=redteam]').disabled")
            assert page.locator('#redteam-error').inner_text() == 'Target filenames must be relative paths and contents must be text.'
            plain_errors(page)
            print("PASS: redteam parity, quote rejection, missing targets, path traversal")

            kt_checks(page, 'en')
            print("PASS: kt and kt to-ach native CLI parity, undo, custom JSON table, bad table (English)")

            page.select_option('#language','es')
            page.wait_for_function("!document.querySelector('[data-run=redteam]').disabled")
            assert page.locator('html').get_attribute('lang') == 'es'
            assert page.locator('#redteam-title').inner_text() == '¿Qué hallazgos se sostienen?'
            page.locator('[data-method=triz]').click()
            page.select_option('#worsening','36'); run(page,'triz')
            assert page.locator('#triz-results .example').first.inner_text().startswith('Ejemplo de software')
            page.locator('#theme').click()
            assert page.locator('html').get_attribute('data-theme') == 'dark'
            page.set_viewport_size({'width':390,'height':844})
            for method in ('ach','triz','redteam','kt'):
                page.locator(f'[data-method={method}]').click()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),method
            kt_checks(page, 'es')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), 'kt-es-390'
            print("PASS: kt and kt to-ach native CLI parity, undo, custom JSON table, bad table (Spanish, 390 px)")
            if artifacts:
                page.locator('[data-method=triz]').click()
                page.screenshot(path=str(artifacts/'playground-mobile-es-dark.png'), full_page=True)
            table_editor_checks(page, 'es')
            table_layout(page)
            if artifacts:
                page.screenshot(path=str(artifacts/'playground-ach-table-mobile-es-dark.png'), full_page=True)
            for width in (768, 1280):
                page.set_viewport_size({'width':width,'height':900})
                table_layout(page)
            page.set_viewport_size({'width':390,'height':844})
            print("PASS: ACH table editor at 390 px (cards), 768 and 1280 px (table), Spanish, dark mode")
            assert not errors,errors
            check_requests(requests, context)
            assert "Traceback" not in page.locator("body").inner_text()
            browser.close()
            print("PASS: Spanish, dark mode, mobile layout, no outbound analysis requests")

            # A fresh context must expose a retry rather than wait forever when CDN loading fails.
            browser=p.chromium.launch()
            blocked=browser.new_page()
            blocked.route('https://cdn.jsdelivr.net/**',lambda route: route.abort())
            blocked.goto(url)
            blocked.locator('#retry').wait_for(state='visible',timeout=15000)
            assert blocked.locator('[data-run=ach]').is_disabled()
            blocked.unroute('https://cdn.jsdelivr.net/**')
            blocked.locator('#retry').click()
            blocked.wait_for_function('ready && !!lastResults.ach',timeout=180000)
            browser.close()
            print("PASS: runtime download failure and successful retry")
    finally:
        server.shutdown()


if __name__ == '__main__':
    main()
