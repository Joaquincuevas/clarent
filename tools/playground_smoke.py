"""Real Chromium/Pyodide smoke test against the built MkDocs site, mounted at /clarent/.

Install tests/playground-requirements.txt and `playwright install chromium`, build the
site, then run python tools/playground_smoke.py. No mocked Python or CDN responses.
"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
for method in ("ach", "triz-matrix", "redteam"):
    sys.path.insert(0, str(ROOT / "methods" / method))
from clarent_ach import engine as ach, model as ach_model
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


def main():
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
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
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
            page.fill('#ach-input','{"hypotheses":')
            page.locator('[data-run=ach]').click()
            assert page.locator('#ach-error').is_visible()
            assert page.locator('#ach-results').inner_text() == ''
            page.select_option('#case',cases[0]['id'])
            page.wait_for_function("!document.querySelector('[data-run=ach]').disabled")
            print("PASS: CLI JSON round-trip and invalid JSON recovery")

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
            assert page.locator('#redteam-error').is_visible()
            page.locator('#redteam-example').click(); run(page,'redteam')
            page.fill('#target-input','{"../escape.txt":"not allowed"}');page.locator('[data-run=redteam]').click()
            page.wait_for_function("!document.querySelector('[data-run=redteam]').disabled")
            assert page.locator('#redteam-error').is_visible()
            print("PASS: redteam parity, quote rejection, missing targets, path traversal")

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
            for method in ('ach','triz','redteam'):
                page.locator(f'[data-method={method}]').click()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),method
            if artifacts:
                page.locator('[data-method=triz]').click()
                page.screenshot(path=str(artifacts/'playground-mobile-es-dark.png'), full_page=True)
            assert not errors,errors
            assert all(method == 'GET' for method,_ in requests),requests
            assert all(url.startswith(('http://127.0.0.1:','https://cdn.jsdelivr.net/pyodide/')) for _,url in requests),requests
            assert not context.cookies()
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
