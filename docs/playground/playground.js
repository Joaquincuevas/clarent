"use strict";
const $ = (id) => document.getElementById(id);
const messages = {
  en: {
    skip: "Skip to workspace",
    language: "Language",
    dark: "Dark mode",
    light: "Light mode",
    docs: "Docs ↗",
    eyebrow: "REAL ENGINES. RIGHT HERE.",
    headline: "Less guessing.\nBetter decisions.",
    intro:
      "A small workbench for hard engineering questions. Bring your evidence, explore a trade-off, or challenge a design.",
    loading: "Loading Python in your browser…",
    ready: "Python ready · all computation stays in this tab",
    failed: "Python could not load. Check your connection and retry.",
    retry: "Retry",
    methods: "Methods",
    achTab: "Compare hypotheses",
    trizTab: "Explore trade-offs",
    redteamTab: "Challenge a design",
    achTitle: "What survives the evidence?",
    achDescription:
      "ACH ranks hypotheses by inconsistency, not by how convincing they sound.",
    deterministic: "Deterministic Python",
    realBug: "Try a real bug",
    loadingCases: "Loading cases…",
    source: "Read issue ↗",
    analysisJson: "Analysis JSON",
    copyCli: "Copy as CLI command",
    copied: "Copied",
    editHint:
      "Edit hypotheses, evidence, and ratings below. C / CC = consistent · I / II = inconsistent · N = neutral.",
    achHelp:
      'Observed evidence needs a reference. Proposed tests use status: "proposed" and are not scored as observations.',
    score: "Score hypotheses →",
    local: "Runs locally. Your input stays in this tab.",
    cliFallback: "CLI command · copy or select below",
    trizTitle: "Improve one thing. Don’t break another.",
    trizDescription:
      "Look up the classical contradiction matrix, with concrete software examples.",
    improving: "What do you want to improve?",
    worsening: "What gets worse?",
    lookup: "Find principles →",
    redteamTitle: "Which findings stand up?",
    redteamDescription:
      "Rank anchored attacks and see exactly why unsupported findings are rejected.",
    evidenceFirst: "Evidence first",
    loadExample: "Load example",
    targetTitle: "Target files · required to verify quotes",
    targetLabel: "Target files JSON",
    targetHelp:
      "Paste a JSON object mapping each relative filename to its full text, including files used by evidence references. Files exist only in the browser’s virtual filesystem; findings.json alone cannot verify a quote.",
    rank: "Rank findings →",
    sameCode: "Same code. No server in the middle.",
    privacy:
      "The repository’s Python engines run in Pyodide, in a Web Worker. Python downloads once from jsDelivr; your analyses are never uploaded. No accounts, cookies, or tracking.",
    footer: "Tools that compute, not prompts that sound smart.",
    viewSource: "View engine source ↗",
    leader: "Leading hypothesis",
    tie: "Leading hypotheses",
    none: "No discrimination",
    notProbability:
      "Inconsistency ranking, not a probability. Lower is better.",
    fragile: "Fragile conclusion: the leader changes when evidence is removed.",
    stable: "No single evidence removal changes the leader.",
    matrix: "Inconsistency matrix",
    evidence: "Observed evidence",
    hypothesis: "Hypothesis",
    inconsistency: "Inconsistency",
    state: "State",
    alive: "alive",
    refuted: "refuted",
    contested: "contested",
    catchAll: "catch-all",
    ranking: "Hypothesis ranking",
    sensitivity: "Sensitivity analysis",
    removed: "Evidence removed",
    leadersWithout: "Leaders without it",
    changes: "Changes leader?",
    yes: "Yes",
    no: "No",
    next: "Recommended next test",
    noTest:
      "No discriminating proposed test. Add a proposed evidence item with different predictions for the contenders.",
    priority: "Priority",
    warnings: "Engine warnings",
    principles: "Inventive principles",
    softwareExample: "Software example",
    sameParameter: "Pick different parameters to explore a contradiction.",
    emptyCell:
      "This matrix cell has no principles. That is an empty result, not an error.",
    cellStatus: "Cell status",
    verified: "verified",
    consensus: "consensus",
    alternative: "Alternative 1973 reading",
    sources: "Sources agreeing",
    reverse: "Reverse cell principles",
    attackRanking: "Finding ranking",
    finding: "Finding",
    risk: "Risk",
    severity: "Severity",
    rejections: "Rejections",
    noRejections: "No findings were rejected.",
    noAttacks: "No attacks passed validation. Review the rejections below.",
    reason: "Reason",
    kind: "Kind",
    attack: "attack",
    assumption: "assumption",
    verification: "Verify next",
    check: "Check",
    anchor: "Anchor",
    stale: "Input changed. Run again to update these results.",
    running: "Computing…",
    badJson: "Invalid JSON",
    assetsError: "Example data could not load. Reload to try again.",
    quoteNote:
      "Risk prioritizes anchored findings; it does not establish whether an attack is correct.",
    languageNote: "Original case text stays in its source language.",
  },
  es: {
    skip: "Ir al espacio de trabajo",
    language: "Idioma",
    dark: "Modo oscuro",
    light: "Modo claro",
    docs: "Documentación ↗",
    eyebrow: "MOTORES REALES. AQUÍ MISMO.",
    headline: "Menos conjeturas.\nMejores decisiones.",
    intro:
      "Un espacio para preguntas difíciles de ingeniería. Trae tu evidencia, explora una contradicción o cuestiona un diseño.",
    loading: "Cargando Python en tu navegador…",
    ready: "Python listo · todo se calcula en esta pestaña",
    failed: "No se pudo cargar Python. Revisa tu conexión y reintenta.",
    retry: "Reintentar",
    methods: "Métodos",
    achTab: "Comparar hipótesis",
    trizTab: "Explorar contradicciones",
    redteamTab: "Cuestionar un diseño",
    achTitle: "¿Qué resiste la evidencia?",
    achDescription:
      "ACH ordena las hipótesis por inconsistencia, no por lo convincentes que suenan.",
    deterministic: "Python determinista",
    realBug: "Prueba un bug real",
    loadingCases: "Cargando casos…",
    source: "Ver issue ↗",
    analysisJson: "Análisis JSON",
    copyCli: "Copiar como comando CLI",
    copied: "Copiado",
    editHint:
      "Edita las hipótesis, la evidencia y las valoraciones. C / CC = consistente · I / II = inconsistente · N = neutral.",
    achHelp:
      'La evidencia observada necesita una referencia. Las pruebas propuestas usan status: "proposed" y no se puntúan como observaciones.',
    score: "Puntuar hipótesis →",
    local: "Se ejecuta localmente. Tus datos no salen de esta pestaña.",
    cliFallback: "Comando CLI · copia o selecciona el texto",
    trizTitle: "Mejora algo. Sin empeorar lo demás.",
    trizDescription:
      "Consulta la matriz clásica de contradicciones, con ejemplos concretos de software.",
    improving: "¿Qué quieres mejorar?",
    worsening: "¿Qué empeora?",
    lookup: "Buscar principios →",
    redteamTitle: "¿Qué hallazgos se sostienen?",
    redteamDescription:
      "Prioriza ataques anclados y descubre por qué se rechazan los hallazgos sin respaldo.",
    evidenceFirst: "Primero la evidencia",
    loadExample: "Cargar ejemplo",
    targetTitle: "Archivos objetivo · necesarios para verificar citas",
    targetLabel: "JSON de archivos objetivo",
    targetHelp:
      "Pega un objeto JSON que asocie cada ruta relativa con su texto completo, incluidos los archivos de las referencias de evidencia. Solo existen en el sistema virtual del navegador; findings.json no basta para verificar una cita.",
    rank: "Priorizar hallazgos →",
    sameCode: "El mismo código. Sin servidor intermediario.",
    privacy:
      "Los motores Python del repositorio se ejecutan en Pyodide, en un Web Worker. Python se descarga desde jsDelivr; tus análisis nunca se suben. Sin cuentas, cookies ni seguimiento.",
    footer: "Herramientas que calculan, no prompts que suenan bien.",
    viewSource: "Ver código de los motores ↗",
    leader: "Hipótesis líder",
    tie: "Hipótesis líderes",
    none: "Sin discriminación",
    notProbability:
      "Orden por inconsistencia, no una probabilidad. Menos es mejor.",
    fragile: "Conclusión frágil: el líder cambia al retirar evidencia.",
    stable: "Retirar un solo elemento de evidencia no cambia el líder.",
    matrix: "Matriz de inconsistencia",
    evidence: "Evidencia observada",
    hypothesis: "Hipótesis",
    inconsistency: "Inconsistencia",
    state: "Estado",
    alive: "viva",
    refuted: "refutada",
    contested: "cuestionada",
    catchAll: "otra causa",
    ranking: "Orden de hipótesis",
    sensitivity: "Análisis de sensibilidad",
    removed: "Evidencia retirada",
    leadersWithout: "Líderes sin ella",
    changes: "¿Cambia el líder?",
    yes: "Sí",
    no: "No",
    next: "Siguiente prueba recomendada",
    noTest:
      "No hay una prueba propuesta que discrimine. Añade evidencia propuesta con predicciones distintas entre las hipótesis en disputa.",
    priority: "Prioridad",
    warnings: "Advertencias del motor",
    principles: "Principios inventivos",
    softwareExample: "Ejemplo de software",
    sameParameter:
      "Elige parámetros distintos para explorar una contradicción.",
    emptyCell:
      "Esta celda no tiene principios. Es un resultado vacío, no un error.",
    cellStatus: "Estado de la celda",
    verified: "verificada",
    consensus: "consenso",
    alternative: "Lectura alternativa de 1973",
    sources: "Fuentes que coinciden",
    reverse: "Principios de la celda inversa",
    attackRanking: "Orden de hallazgos",
    finding: "Hallazgo",
    risk: "Riesgo",
    severity: "Severidad",
    rejections: "Rechazos",
    noRejections: "No se rechazó ningún hallazgo.",
    noAttacks: "Ningún ataque pasó la validación. Revisa los rechazos.",
    reason: "Motivo",
    kind: "Tipo",
    attack: "ataque",
    assumption: "supuesto",
    verification: "Verificar a continuación",
    check: "Comprobación",
    anchor: "Anclaje",
    stale:
      "Los datos cambiaron. Ejecuta de nuevo para actualizar los resultados.",
    running: "Calculando…",
    badJson: "JSON inválido",
    assetsError: "No se pudieron cargar los ejemplos. Recarga para reintentar.",
    quoteNote:
      "El riesgo prioriza los hallazgos anclados; no establece si un ataque es correcto.",
    languageNote:
      "El texto original de cada caso conserva su idioma de origen.",
  },
};
let lang =
  new URLSearchParams(location.search).get("lang") === "es" ? "es" : "en";
let theme = matchMedia("(prefers-color-scheme: dark)").matches
  ? "dark"
  : "light";
let ready = false,
  runtimeState = "loading",
  currentMethod = "ach",
  worker,
  sequence = 0,
  cases = [],
  catalog = [];
let engineVersion = "",
  lastResults = {},
  pending = new Map(),
  inputVersion = { ach: 0, triz: 0, redteam: 0 };
const jobs = { ach: 0, triz: 0, redteam: 0 };
const t = (key) => messages[lang][key] || key;
const esc = (value) =>
  String(value ?? "").replace(
    /[&<>"']/g,
    (ch) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        ch
      ],
  );
const pretty = (value) => JSON.stringify(value, null, 2);
const cell = (value) => `<td>${esc(value)}</td>`;
const table = (heads, rows, cls = "") =>
  `<div class="table-scroll"><table class="${cls}"><thead><tr>${heads.map((h) => `<th scope="col">${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table></div>`;
const heading = (key) => `<h3>${t(key)}</h3>`;
const note = (text) => `<p class="result-note">${esc(text)}</p>`;
const warningList = (warnings) =>
  warnings.length
    ? `<details><summary>${t("warnings")} (${warnings.length})</summary>${warnings.map((w) => `<p class="warning">${esc(w)}</p>`).join("")}</details>`
    : "";

function translate() {
  document.documentElement.lang = lang;
  document.documentElement.dataset.theme = theme;
  $("language").value = lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-aria]").forEach((el) => {
    el.setAttribute("aria-label", t(el.dataset.i18nAria));
  });
  $("theme").textContent = t(theme === "dark" ? "light" : "dark");
  $("runtime").textContent = t(runtimeState);
  if (engineVersion) $("version").textContent = `v${engineVersion}`;
  if (cases.length) populateCases();
}

function rpc(request) {
  return new Promise((resolve, reject) => {
    const id = ++sequence;
    const timer = setTimeout(() => {
      pending.delete(id);
      reject(Error(t("failed")));
    }, 120000);
    pending.set(id, { resolve, reject, timer });
    worker.postMessage({ id, request: { ...request, lang } });
  });
}
function failRuntime() {
  ready = false;
  runtimeState = "failed";
  $("runtime").textContent = t("failed");
  $("retry").hidden = false;
  document.querySelectorAll(".run").forEach((b) => (b.disabled = true));
}
async function startRuntime() {
  if (worker) worker.terminate();
  for (const p of pending.values()) {
    clearTimeout(p.timer);
    p.reject(Error(t("failed")));
  }
  pending.clear();
  runtimeState = "loading";
  $("runtime").textContent = t("loading");
  $("retry").hidden = true;
  worker = new Worker("worker.js");
  worker.onmessage = ({ data }) => {
    const p = pending.get(data.id);
    if (!p) return;
    clearTimeout(p.timer);
    pending.delete(data.id);
    if (data.error) p.reject(Error(data.error));
    else p.resolve(data.result);
  };
  worker.onerror = () => {
    for (const p of pending.values()) {
      clearTimeout(p.timer);
      p.reject(Error(t("failed")));
    }
    pending.clear();
    failRuntime();
  };
  try {
    const manifest = await rpc({ method: "init" });
    engineVersion = manifest.version;
    ready = true;
    runtimeState = "ready";
    translate();
    document.querySelectorAll(".run").forEach((b) => (b.disabled = false));
    await loadCatalog();
    if ($("ach-input").value) await run("ach");
  } catch {
    failRuntime();
  }
}

function populateCases() {
  const selected = $("case").value;
  $("case").innerHTML = cases
    .map(
      (c) =>
        `<option value="${esc(c.id)}">${esc((lang === "es" ? "Prueba un bug real: " : "Try a real bug: ") + c.id)}</option>`,
    )
    .join("");
  if (cases.some((c) => c.id === selected)) $("case").value = selected;
  $("case").disabled = false;
}
function selectCase() {
  const c = cases.find((item) => item.id === $("case").value);
  if (!c) return;
  $("ach-input").value = pretty(c.analysis);
  $("case-source").href = c.issue;
  markChanged("ach");
  $("ach-results").replaceChildren();
  delete lastResults.ach;
  if (ready) run("ach");
}
async function loadCatalog() {
  const improving = $("improving").value || "9",
    worsening = $("worsening").value || "36";
  catalog = await rpc({ method: "catalog" });
  const options = catalog
    .map((p) => `<option value="${p.id}">${p.id}. ${esc(p.name)}</option>`)
    .join("");
  for (const id of ["improving", "worsening"]) {
    $(id).innerHTML = options;
    $(id).disabled = false;
  }
  $("improving").value = improving;
  $("worsening").value = worsening;
  parameterHints();
}
function parameterHints() {
  for (const id of ["improving", "worsening"])
    $(id + "-hint").textContent =
      catalog.find((p) => String(p.id) === $(id).value)?.software || "";
}
function markChanged(method) {
  inputVersion[method]++;
  const out = $(method + "-results");
  if (out.childNodes.length) {
    out.classList.add("stale");
    let stale = out.querySelector("[data-stale]");
    if (!stale) {
      stale = document.createElement("p");
      stale.dataset.stale = "true";
      stale.className = "warning";
      out.prepend(stale);
    }
    stale.textContent = t("stale");
  }
  if (method === "ach") $("cli-details").hidden = true;
}
function parseEditor(id) {
  try {
    return JSON.parse($(id).value);
  } catch (error) {
    throw Error(`${t("badJson")}: ${error.message}`);
  }
}
function currentRequest(method) {
  if (method === "ach") return { method, data: parseEditor("ach-input") };
  if (method === "triz")
    return {
      method,
      improving: $("improving").value,
      worsening: $("worsening").value,
    };
  return {
    method,
    data: parseEditor("redteam-input"),
    files: parseEditor("target-input"),
  };
}
async function run(method) {
  const button = document.querySelector(`[data-run="${method}"]`),
    error = $(method + "-error"),
    version = inputVersion[method],
    requestLang = lang;
  const job = ++jobs[method];
  error.hidden = true;
  button.disabled = true;
  button.textContent = t("running");
  try {
    const request = currentRequest(method);
    const result = await rpc(request);
    if (
      version !== inputVersion[method] ||
      requestLang !== lang ||
      job !== jobs[method]
    )
      return;
    lastResults[method] = { result, request, lang };
    render(method, result, request);
  } catch (e) {
    if (
      version === inputVersion[method] &&
      job === jobs[method] &&
      requestLang === lang
    ) {
      $(method + "-results").replaceChildren();
      error.textContent = e.message;
      error.hidden = false;
    }
  } finally {
    if (job === jobs[method]) {
      button.disabled = !ready;
      button.textContent = t(button.dataset.i18n);
    }
  }
}
function render(method, result, request) {
  $(method + "-results").classList.remove("stale");
  const renderer = { ach: renderAch, triz: renderTriz, redteam: renderRedteam }[
    method
  ];
  $(method + "-results").innerHTML = renderer(result, request);
}
function renderAch(r, { data }) {
  const hText = (id) => data.hypotheses.find((h) => h.id === id)?.text || id;
  const lead =
    r.verdict === "no-discrimination"
      ? t("none")
      : t(r.leaders.length > 1 ? "tie" : "leader");
  let html = `<div class="summary-card"><span class="overline">${lead}</span><strong>${esc(r.leaders.map((id) => `${id} · ${hText(id)}`).join(" / "))}</strong>${note(t("notProbability"))}</div>`;
  html += note(t(r.fragile ? "fragile" : "stable")) + heading("matrix");
  html += `<div class="legend"><span class="consistent">C / CC · ${lang === "es" ? "consistente" : "consistent"}</span><span class="inconsistent">I / II · ${lang === "es" ? "inconsistente" : "inconsistent"}</span><span class="neutral">N · neutral</span></div>`;
  const observed = data.evidence.filter(
    (e) =>
      String(e.status || "").toLowerCase() === "observed" ||
      (!e.status && e.ref),
  );
  html += table(
    [t("evidence"), ...data.hypotheses.map((h) => h.id)],
    observed.map(
      (e) =>
        `<tr>${cell(e.id + " · " + e.text)}${data.hypotheses
          .map((h) => {
            const rating = (e.ratings?.[h.id] || "N").toUpperCase();
            return `<td class="${["I", "II"].includes(rating) ? "inconsistent" : ["C", "CC"].includes(rating) ? "consistent" : "neutral"}">${esc(rating)}</td>`;
          })
          .join("")}</tr>`,
    ),
    "matrix",
  );
  html +=
    heading("ranking") +
    table(
      [t("hypothesis"), t("inconsistency"), t("state")],
      r.scores.map(
        (s) =>
          `<tr>${cell(s.id + " · " + s.text)}${cell(s.inconsistency)}${cell(t(s.catch_all ? "catchAll" : s.refuted ? "refuted" : s.contested ? "contested" : "alive"))}</tr>`,
      ),
    );
  html +=
    heading("sensitivity") +
    table(
      [t("removed"), t("leadersWithout"), t("changes")],
      r.sensitivity.map(
        (s) =>
          `<tr class="${s.changes_leader ? "changed" : ""}">${cell(s.evidence_id)}${cell(s.leaders_without.join(", "))}${cell(t(s.changes_leader ? "yes" : "no"))}</tr>`,
      ),
    );
  html += heading("next");
  const next = r.next_tests[0];
  if (next)
    html += `<div class="summary-card"><strong>${esc(next.id + " · " + next.text)}</strong>${note(t("priority") + ": " + next.priority)}</div>`;
  else html += note(t("noTest"));
  return html + warningList(r.warnings);
}
function principleCards(principles) {
  return `<div class="principles">${principles.map((p) => `<article class="principle"><span class="pill">${String(p.id).padStart(2, "0")}</span><h3>${esc(p.name)}</h3><p>${esc(p.description)}</p><p class="example"><strong>${t("softwareExample")}</strong><br>${esc(p.software_example)}</p></article>`).join("")}</div>`;
}
function renderTriz(r) {
  if (r.kind === "same-parameter")
    return `<p class="warning">${t("sameParameter")}</p>`;
  let html = heading("principles");
  if (r.status)
    html += note(
      `${t("cellStatus")}: ${t(r.status)} · ${t("sources")}: ${r.sources_agreeing}`,
    );
  html += r.principles.length
    ? principleCards(r.principles)
    : note(t("emptyCell"));
  if (r.alternative_1973 !== null)
    html += `<details><summary>${t("alternative")}</summary>${principleCards(r.alternative_1973)}</details>`;
  if (r.reverse_cell.length)
    html += note(`${t("reverse")}: ${r.reverse_cell.join(", ")}`);
  return html;
}
function renderRedteam(r) {
  let html = heading("attackRanking") + note(t("quoteNote"));
  html += r.attacks.length
    ? table(
        ["#", t("finding"), t("risk"), t("severity")],
        r.attacks.map(
          (a) =>
            `<tr>${cell(a.rank)}<td><strong>${esc(a.id + " · " + a.class_id)}</strong><br>${esc(a.text)}<br><small>${t("anchor")}: ${esc(a.where)}<br>${t("check")}: ${esc(a.check)}</small></td>${cell(a.risk)}${cell(a.severity)}</tr>`,
        ),
      )
    : note(t("noAttacks"));
  html += heading("rejections");
  html += r.rejected.length
    ? table(
        ["ID", t("kind"), t("reason")],
        r.rejected.map(
          (a) =>
            `<tr>${cell(a.id)}${cell(t(a.kind))}${cell(a.code + " · " + a.detail)}</tr>`,
        ),
      )
    : note(t("noRejections"));
  if (r.verify_next.length)
    html +=
      heading("verification") +
      `<ul>${r.verify_next.map((v) => `<li>${esc(v.assumption + " · " + v.text)}<br>${esc(v.check)}</li>`).join("")}</ul>`;
  return html + warningList(r.warnings);
}

$("language").addEventListener("change", async () => {
  lang = $("language").value;
  translate();
  const url = new URL(location.href);
  url.searchParams.set("lang", lang);
  history.replaceState(null, "", url);
  for (const method of ["ach", "triz", "redteam"]) {
    markChanged(method);
    $(method + "-error").hidden = true;
  }
  if (ready) {
    try {
      await loadCatalog();
      await run(currentMethod);
    } catch {
      failRuntime();
    }
  }
});
$("theme").addEventListener("click", () => {
  theme = theme === "dark" ? "light" : "dark";
  translate();
});
$("retry").addEventListener("click", startRuntime);
document.querySelectorAll("[data-method]").forEach((button) =>
  button.addEventListener("click", () => {
    currentMethod = button.dataset.method;
    document.querySelectorAll("[data-method]").forEach((b) => {
      b.classList.toggle("active", b === button);
      b.setAttribute("aria-pressed", String(b === button));
    });
    document
      .querySelectorAll(".method-panel")
      .forEach((p) => (p.hidden = p.id !== currentMethod));
    if (
      ready &&
      lastResults[currentMethod] &&
      lastResults[currentMethod].lang !== lang
    )
      run(currentMethod);
  }),
);
document
  .querySelectorAll(".run")
  .forEach((b) => b.addEventListener("click", () => run(b.dataset.run)));
for (const [id, method] of [
  ["ach-input", "ach"],
  ["redteam-input", "redteam"],
  ["target-input", "redteam"],
])
  $(id).addEventListener("input", () => markChanged(method));
for (const id of ["improving", "worsening"])
  $(id).addEventListener("change", () => {
    parameterHints();
    markChanged("triz");
  });
$("case").addEventListener("change", selectCase);
$("copy-cli").addEventListener("click", async () => {
  try {
    const data = parseEditor("ach-input");
    let delimiter = "CLARENT_JSON";
    while (pretty(data).split("\n").includes(delimiter)) delimiter += "_";
    const command = `cat > analysis.json <<'${delimiter}'\n${pretty(data)}\n${delimiter}\nclarent --lang ${lang} ach score analysis.json --format json\n`;
    $("cli-output").value = command;
    $("cli-details").hidden = false;
    $("cli-details").open = true;
    try {
      await navigator.clipboard.writeText(command);
      $("copy-cli").textContent = t("copied");
    } catch {
      $("cli-output").focus();
      $("cli-output").select();
    }
  } catch (e) {
    $("ach-error").textContent = e.message;
    $("ach-error").hidden = false;
  }
});
let example;
function loadExample() {
  if (example) {
    $("redteam-input").value = pretty(example.findings);
    $("target-input").value = pretty(example.files);
    markChanged("redteam");
  }
}
$("redteam-example").addEventListener("click", loadExample);
async function getJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw Error(path);
  return response.json();
}
translate();
Promise.all([getJson("cases.json"), getJson("redteam-example.json")])
  .then(([data, ex]) => {
    cases = data;
    example = ex;
    populateCases();
    selectCase();
    loadExample();
  })
  .catch(() => {
    $("ach-error").textContent = t("assetsError");
    $("ach-error").hidden = false;
  });
startRuntime();
