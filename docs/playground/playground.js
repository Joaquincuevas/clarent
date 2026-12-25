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
      "A small workbench for hard engineering questions. Bring your evidence, explore a trade-off, challenge a design, or isolate a failure.",
    loading: "Loading Python in your browser…",
    ready: "Python ready · all computation stays in this tab",
    failed: "Python could not load. Check your connection and retry.",
    retry: "Retry",
    methods: "Methods",
    achTab: "Compare hypotheses",
    trizTab: "Explore trade-offs",
    redteamTab: "Challenge a design",
    ktTab: "Isolate a failure",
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
    blank: "Start a blank matrix",
    tableEditor: "Matrix editor",
    analysisTitle: "Title",
    analysisQuestion: "Question",
    titlePlaceholder: "ACH analysis",
    questionPlaceholder: "What are you trying to explain?",
    tableHint:
      "Rows are evidence, columns are hypotheses. CC / C = consistent · N = neutral · I / II = inconsistent · ? = not rated yet.",
    addEvidence: "+ Add evidence",
    addHypothesis: "+ Add hypothesis",
    tableLocked:
      "The table shows the last JSON it could display. Fix the JSON to keep editing the table.",
    editJson: "Edit as JSON",
    exportCsv: "Download CSV",
    exportMd: "Download Markdown",
    corner: "Evidence ↓ · Hypotheses →",
    undo: "Undo",
    undoRemove: "Undo: bring back {id}",
    undoBlank: "Undo: bring back the previous matrix",
    statementOf: "Statement, {h}",
    statementPlaceholder: "A possible explanation",
    catchAllLabel: "Catch-all",
    catchAllOf: "Catch-all (something else), {h}",
    remove: "Remove",
    removeOf: "Remove {id}",
    textLabel: "Text",
    textPlaceholder: "What was seen, or what could be tested",
    refLabel: "Source (ref)",
    refPlaceholder: "Log line, file:line, URL…",
    typeLabel: "Type",
    credLabel: "Credibility",
    relLabel: "Relevance",
    fieldOf: "{field}, {e}",
    ratingOf: "Rating of {e} for {h}",
    observed: "Observation",
    proposed: "Proposed test",
    low: "low",
    medium: "medium",
    high: "high",
    unrated: "?",
    incomplete: "This matrix is not finished yet.",
    missStatement: "Write a statement for {ids}.",
    missText: "Write the text of {ids}.",
    missRatings:
      "{n} cells are not rated yet; the engine counts an empty cell as N (neutral).",
    missRatingOne:
      "1 cell is not rated yet; the engine counts an empty cell as N (neutral).",
    engineSays: "The engine says:",
    exportTitle: "Title",
    exportQuestion: "Question",
    exportHypotheses: "Hypotheses",
    exportMatrix: "Matrix",
    idCol: "ID",
    evidenceCol: "Evidence",
    rankCol: "Rank",
    notScored:
      "Not scored yet: run “Score hypotheses” and download again to include the ranking.",
    copyLink: "Copy link to this matrix",
    linkCopied: "Link copied",
    shareNote:
      "The matrix travels in the URL after # and never reaches a server. Anyone with the link can read it.",
    shareFallback: "Share link · copy or select below",
    shareOutputLabel: "Share link",
    shareLoaded:
      "Loaded from a shared link. Changes stay in this tab until you copy a new link.",
    shareTooLong:
      'This matrix is too large for a link ({n} characters; limit is {max}). Save the JSON (under "Edit as JSON") or download Markdown instead.',
    shareDamaged:
      "This link is damaged and could not be opened. Showing the default example instead.",
    shareOversized:
      "This link is too large to unpack safely. Showing the default example instead.",
    shareVersion:
      "This link uses an unsupported format (v{v}). Showing the default example instead.",
    shareInvalid:
      "This link does not contain a valid ACH matrix. Showing the default example instead.",
    shareDamagedKept: "This link is damaged and could not be opened. Your matrix is unchanged.",
    shareOversizedKept: "This link is too large to unpack safely. Your matrix is unchanged.",
    shareVersionKept: "This link uses an unsupported format (v{v}). Your matrix is unchanged.",
    shareInvalidKept: "This link does not contain a valid ACH matrix. Your matrix is unchanged.",
    shareNoStream: "This browser cannot compress or unpack share links.",
    ktTitle: "Where does it fail, and where does it not?",
    ktDescription:
      "Kepner-Tregoe IS / IS NOT isolates which dimension or change separates failing runs from passing ones.",
    ktExampleLabel: "Real CI failure: pytest-unittest-skip",
    ktSource: "Read PR ↗",
    ktRunsLabel: "Run table (CSV or JSON)",
    ktUploadRuns: "Upload file",
    ktRunsHint:
      "Paste or upload one row per run or job. Columns below fill from the table header.",
    ktOutcome: "Outcome column",
    ktOutcomeHint: "Pass/fail values (1/0, true/false, fail/pass).",
    ktTime: "Time column (optional)",
    ktTimeHint: "ISO timestamp for WHEN and the change window.",
    ktDims: "Dimension columns",
    ktNone: "(none)",
    ktEmptyRuns: "Paste or upload a run table first.",
    ktNoOutcome: "Choose an outcome column from the table header.",
    ktNothingToSend:
      "No value or change stands out, so there is no hypothesis to send yet.",
    ktIsWord: "is",
    ktOr: "or",
    ktAndJoin: ", and ",
    ktChangesSummary: "Changes JSON (optional) · commits or deploys",
    ktChangesLabel: "Changes JSON",
    ktUploadChanges: "Upload JSON",
    ktChangesHint:
      "Optional JSON list of {id, at, text, ref} objects placed against the first failure.",
    ktAnalyze: "Analyze runs →",
    ktToAch: "Send to ACH →",
    ktSpec: "IS / IS NOT specification",
    ktSpecNone: "No single dimension value stands out.",
    ktSpecSummary: "Fails in {f} of {n} rows where {clauses}, and in {fo} of {no} elsewhere.",
    ktMeta:
      "{rows} rows · {f} failures ({rate}) · alpha {alpha} · min n {m}",
    ktSpecTable: "IS / IS NOT table",
    ktIs: "IS (fails)",
    ktIsNot: "IS NOT (could fail, does not)",
    ktWhat: "What",
    ktWhere: "Where",
    ktWhen: "When",
    ktMagnitude: "Magnitude",
    ktWhatIs: "Fails in {f}/{n} rows",
    ktWhatNot: "{k} rows did not fail",
    ktNoneVal: "None",
    ktNotSpecific: "Not specific to: {dims}",
    ktFirstFail: "First failure: {x}",
    ktLastFail: "Last failure: {x}",
    ktLastPass: "Last pass before it: {x}",
    ktTrend: "Trend: {a}/{b} first half → {c}/{d} second half",
    ktOutside: "{f}/{n} ({rate}) outside the specification",
    ktDistinctions: "Distinctions (higher failure rate)",
    ktSpared: "Spared (lower failure rate)",
    ktDistNote:
      "One-sided Fisher exact test per value with Holm correction.",
    ktDim: "Dimension",
    ktValue: "Value",
    ktRr: "Rel. risk",
    ktPHolm: "Holm p",
    ktFirstSeen: "First seen",
    ktChanges: "Window of changes",
    ktWindow:
      "{k} of {n} changes landed between {a} and {b}.",
    ktWindowOpen: "{k} of {n} changes landed at or before {b}.",
    ktAt: "At",
    ktChangeText: "Change",
    ktNewValue: "New value {dim}={value}, first seen {at}",
    ktNoChanges: "No change in the window and no new dimension value.",
    ktRefused: "{n} values had fewer than {m} rows on one side and were skipped.",
    ktLoaded:
      "Loaded from KT. Rate each evidence row against the hypotheses, then score.",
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
      "Un espacio para preguntas difíciles de ingeniería. Trae tu evidencia, explora una contradicción, cuestiona un diseño o aísla un fallo.",
    loading: "Cargando Python en tu navegador…",
    ready: "Python listo · todo se calcula en esta pestaña",
    failed: "No se pudo cargar Python. Revisa tu conexión y reintenta.",
    retry: "Reintentar",
    methods: "Métodos",
    achTab: "Comparar hipótesis",
    trizTab: "Explorar contradicciones",
    redteamTab: "Cuestionar un diseño",
    ktTab: "Aislar un fallo",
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
    blank: "Empezar una matriz en blanco",
    tableEditor: "Editor de la matriz",
    analysisTitle: "Título",
    analysisQuestion: "Pregunta",
    titlePlaceholder: "Análisis ACH",
    questionPlaceholder: "¿Qué intentas explicar?",
    tableHint:
      "Las filas son evidencia y las columnas, hipótesis. CC / C = consistente · N = neutral · I / II = inconsistente · ? = sin valorar.",
    addEvidence: "+ Añadir evidencia",
    addHypothesis: "+ Añadir hipótesis",
    tableLocked:
      "La tabla muestra el último JSON que pudo representar. Corrige el JSON para seguir editando la tabla.",
    editJson: "Editar como JSON",
    exportCsv: "Descargar CSV",
    exportMd: "Descargar Markdown",
    corner: "Evidencia ↓ · Hipótesis →",
    undo: "Deshacer",
    undoRemove: "Deshacer: recuperar {id}",
    undoBlank: "Deshacer: recuperar la matriz anterior",
    statementOf: "Enunciado, {h}",
    statementPlaceholder: "Una explicación posible",
    catchAllLabel: "Otra causa",
    catchAllOf: "Otra causa (catch-all), {h}",
    remove: "Quitar",
    removeOf: "Quitar {id}",
    textLabel: "Texto",
    textPlaceholder: "Qué se observó o qué se podría probar",
    refLabel: "Fuente (ref)",
    refPlaceholder: "Línea de log, archivo:línea, URL…",
    typeLabel: "Tipo",
    credLabel: "Credibilidad",
    relLabel: "Relevancia",
    fieldOf: "{field}, {e}",
    ratingOf: "Valoración de {e} para {h}",
    observed: "Observación",
    proposed: "Prueba propuesta",
    low: "baja",
    medium: "media",
    high: "alta",
    unrated: "?",
    incomplete: "Esta matriz aún no está terminada.",
    missStatement: "Escribe un enunciado para {ids}.",
    missText: "Escribe el texto de {ids}.",
    missRatings:
      "Hay {n} celdas sin valorar; el motor cuenta una celda vacía como N (neutral).",
    missRatingOne:
      "Hay 1 celda sin valorar; el motor cuenta una celda vacía como N (neutral).",
    engineSays: "El motor dice:",
    exportTitle: "Título",
    exportQuestion: "Pregunta",
    exportHypotheses: "Hipótesis",
    exportMatrix: "Matriz",
    idCol: "ID",
    evidenceCol: "Evidencia",
    rankCol: "Puesto",
    notScored:
      "Aún sin puntuar: ejecuta «Puntuar hipótesis» y descarga de nuevo para incluir el orden.",
    copyLink: "Copiar enlace a esta matriz",
    linkCopied: "Enlace copiado",
    shareNote:
      "La matriz viaja en la URL después de # y nunca llega a un servidor. Quien tenga el enlace puede leerla.",
    shareFallback: "Enlace para compartir · copia o selecciona abajo",
    shareOutputLabel: "Enlace para compartir",
    shareLoaded:
      "Cargada desde un enlace compartido. Los cambios quedan en esta pestaña hasta que copies un enlace nuevo.",
    shareTooLong:
      "Esta matriz es demasiado grande para un enlace ({n} caracteres; el límite es {max}). Guarda el JSON (en «Editar como JSON») o descarga el Markdown en su lugar.",
    shareDamaged:
      "Este enlace está dañado y no se pudo abrir. Se muestra el ejemplo por defecto.",
    shareOversized:
      "Este enlace es demasiado grande para desempaquetar con seguridad. Se muestra el ejemplo por defecto.",
    shareVersion:
      "Este enlace usa un formato no compatible (v{v}). Se muestra el ejemplo por defecto.",
    shareInvalid:
      "Este enlace no contiene una matriz ACH válida. Se muestra el ejemplo por defecto.",
    shareDamagedKept: "Este enlace está dañado y no se pudo abrir. Tu matriz no cambió.",
    shareOversizedKept:
      "Este enlace es demasiado grande para desempaquetar con seguridad. Tu matriz no cambió.",
    shareVersionKept: "Este enlace usa un formato no compatible (v{v}). Tu matriz no cambió.",
    shareInvalidKept: "Este enlace no contiene una matriz ACH válida. Tu matriz no cambió.",
    shareNoStream:
      "Este navegador no puede comprimir ni desempaquetar enlaces compartidos.",
    ktTitle: "¿Dónde falla y dónde no?",
    ktDescription:
      "Kepner-Tregoe ES / NO ES aísla qué dimensión o cambio separa las corridas que fallan de las que pasan.",
    ktExampleLabel: "Fallo real de CI: pytest-unittest-skip",
    ktSource: "Ver PR ↗",
    ktRunsLabel: "Tabla de corridas (CSV o JSON)",
    ktUploadRuns: "Subir archivo",
    ktRunsHint:
      "Pega o sube una fila por corrida o trabajo. Las columnas se llenan desde el encabezado.",
    ktOutcome: "Columna de resultado",
    ktOutcomeHint: "Valores de fallo/éxito (1/0, true/false, fail/pass).",
    ktTime: "Columna de tiempo (opcional)",
    ktTimeHint: "Fecha ISO para CUÁNDO y la ventana de cambios.",
    ktDims: "Columnas de dimensión",
    ktNone: "(ninguna)",
    ktEmptyRuns: "Pega o sube una tabla de corridas primero.",
    ktNoOutcome: "Elige una columna de resultado del encabezado.",
    ktNothingToSend:
      "Ningún valor ni cambio destaca, así que todavía no hay hipótesis que enviar.",
    ktIsWord: "es",
    ktOr: "o",
    ktAndJoin: ", y ",
    ktChangesSummary: "Cambios JSON (opcional) · commits o despliegues",
    ktChangesLabel: "Cambios JSON",
    ktUploadChanges: "Subir JSON",
    ktChangesHint:
      "Lista JSON opcional de objetos {id, at, text, ref} frente al primer fallo.",
    ktAnalyze: "Analizar corridas →",
    ktToAch: "Enviar a ACH →",
    ktSpec: "Especificación ES / NO ES",
    ktSpecNone: "Ningún valor destaca por sí solo.",
    ktSpecSummary: "Falla en {f} de {n} filas donde {clauses}, y en {fo} de {no} en el resto.",
    ktMeta:
      "{rows} filas · {f} fallos ({rate}) · alfa {alpha} · n mín. {m}",
    ktSpecTable: "Tabla ES / NO ES",
    ktIs: "ES (falla)",
    ktIsNot: "NO ES (podría fallar, no falla)",
    ktWhat: "Qué",
    ktWhere: "Dónde",
    ktWhen: "Cuándo",
    ktMagnitude: "Magnitud",
    ktWhatIs: "Falla en {f}/{n} filas",
    ktWhatNot: "{k} filas no fallaron",
    ktNoneVal: "Ninguno",
    ktNotSpecific: "No es específico de: {dims}",
    ktFirstFail: "Primer fallo: {x}",
    ktLastFail: "Último fallo: {x}",
    ktLastPass: "Último paso previo: {x}",
    ktTrend: "Tendencia: {a}/{b} primera mitad → {c}/{d} segunda mitad",
    ktOutside: "{f}/{n} ({rate}) fuera de la especificación",
    ktDistinctions: "Distinciones (mayor tasa de fallo)",
    ktSpared: "Sin fallo relativo (menor tasa)",
    ktDistNote:
      "Prueba exacta de Fisher unilateral por valor con corrección de Holm.",
    ktDim: "Dimensión",
    ktValue: "Valor",
    ktRr: "Riesgo rel.",
    ktPHolm: "p Holm",
    ktFirstSeen: "Primera vez",
    ktChanges: "Ventana de cambios",
    ktWindow: "{k} de {n} cambios entraron entre {a} y {b}.",
    ktWindowOpen: "{k} de {n} cambios entraron en o antes de {b}.",
    ktAt: "Hora",
    ktChangeText: "Cambio",
    ktNewValue: "Valor nuevo {dim}={value}, visto por primera vez en {at}",
    ktNoChanges: "Sin cambios en la ventana ni valores nuevos.",
    ktRefused: "{n} valores tenían menos de {m} filas en un lado y se omitieron.",
    ktLoaded:
      "Cargada desde KT. Valora cada fila de evidencia frente a las hipótesis y luego puntúa.",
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
// achModel is the last JSON the table could show; the textarea stays the request source.
let achUndo = null;
let achModel = null,
  achJsonValid = true,
  achSource = "case",
  linkBanner = null;
let engineVersion = "",
  lastResults = {},
  pending = new Map(),
  inputVersion = { ach: 0, triz: 0, redteam: 0, kt: 0 };
const jobs = { ach: 0, triz: 0, redteam: 0, kt: 0 };
let ktExample = null,
  ktRunName = "runs.csv";
const t = (key) => messages[lang][key] || key;
const pretty = (value) => JSON.stringify(value, null, 2);
const fmt = (key, vars) =>
  t(key).replace(/\{(\w+)\}/g, (_, name) => String(vars[name] ?? ""));
// Builds DOM nodes; strings become text nodes, never parsed as markup.
function make(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (value === undefined || value === null || value === false) continue;
    if (key === "text") node.textContent = value;
    else if (key === "value" || key === "checked" || key === "disabled")
      node[key] = value;
    else node.setAttribute(key, value === true ? "" : value);
  }
  for (const child of children.flat())
    if (child !== null && child !== undefined && child !== false)
      node.append(child instanceof Node ? child : String(child));
  return node;
}
const cell = (value) => make("td", { text: value });
const table = (heads, rows, cls) =>
  make(
    "div",
    { class: "table-scroll" },
    make(
      "table",
      { class: cls },
      make("thead", {}, make("tr", {}, heads.map((h) => make("th", { scope: "col", text: h })))),
      make("tbody", {}, rows),
    ),
  );
const row = (cells, cls) =>
  make("tr", { class: cls }, cells.map((c) => (c instanceof Node ? c : cell(c))));
const heading = (key) => make("h3", { text: t(key) });
const note = (text) => make("p", { class: "result-note", text });
const warningList = (warnings) =>
  warnings.length
    ? make(
        "details",
        {},
        make("summary", { text: `${t("warnings")} (${warnings.length})` }),
        warnings.map((w) => make("p", { class: "warning", text: w })),
      )
    : null;
const fragment = (...nodes) => {
  const out = document.createDocumentFragment();
  for (const node of nodes.flat()) if (node) out.append(node);
  return out;
};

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
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  $("theme").textContent = t(theme === "dark" ? "light" : "dark");
  $("runtime").textContent = t(runtimeState);
  if (engineVersion) $("version").textContent = `v${engineVersion}`;
  if (cases.length) populateCases();
  if (achUndo) $("ach-undo").textContent = fmt(achUndo.key, achUndo.vars);
  if (linkBanner) $("ach-link-banner").textContent = fmt(linkBanner.key, linkBanner.vars);
  const noneOpt = $("kt-time")?.querySelector('option[value=""]');
  if (noneOpt) noneOpt.textContent = t("ktNone");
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
  $("kt-to-ach").disabled = true;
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
    $("kt-to-ach").disabled = false;
    await loadCatalog();
    await linkReady;
    if ($("ach-input").value && (achSource === "case" || achSource === "link"))
      await run("ach");
    if (currentMethod === "kt" && $("kt-runs").value) await run("kt");
  } catch {
    failRuntime();
  }
}

function populateCases() {
  const selected = $("case").value;
  $("case").replaceChildren(
    ...cases.map((c) =>
      make("option", {
        value: c.id,
        text: (lang === "es" ? "Prueba un bug real: " : "Try a real bug: ") + c.id,
      }),
    ),
  );
  if (cases.some((c) => c.id === selected)) $("case").value = selected;
  if (achSource !== "case") $("case").selectedIndex = -1;
  $("case").disabled = false;
}
function selectCase(keepBanner = false) {
  const c = cases.find((item) => item.id === $("case").value);
  if (!c) return;
  clearUndo();
  if (!keepBanner) clearLinkBanner();
  achSource = "case";
  setAchData(structuredClone(c.analysis));
  $("case-source").href = c.issue;
  $("case-source").hidden = false;
  markChanged("ach");
  $("ach-results").replaceChildren();
  delete lastResults.ach;
  if (ready) run("ach");
}
async function loadCatalog() {
  const improving = $("improving").value || "9",
    worsening = $("worsening").value || "36";
  catalog = await rpc({ method: "catalog" });
  for (const id of ["improving", "worsening"]) {
    $(id).replaceChildren(
      ...catalog.map((p) => make("option", { value: String(p.id), text: `${p.id}. ${p.name}` })),
    );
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
  if (method === "ach") {
    $("cli-details").hidden = true;
    $("share-details").hidden = true;
    $("ach-share").textContent = t("copyLink");
  }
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
  if (method === "kt") {
    const rawRuns = $("kt-runs").value;
    const cleanRuns = rawRuns.replace(/^\uFEFF/, "").trimStart();
    if (!cleanRuns) throw Error(t("ktEmptyRuns"));
    const looksJson =
      cleanRuns[0] === "[" ||
      cleanRuns[0] === "{" ||
      ktRunName.toLowerCase().endsWith(".json");
    if (looksJson) {
      try {
        JSON.parse(cleanRuns);
      } catch (err) {
        throw Error(`${t("badJson")}: ${err.message}`);
      }
    }
    const rawChanges = $("kt-changes").value;
    if (rawChanges.trim()) {
      try {
        JSON.parse(rawChanges);
      } catch (err) {
        throw Error(`${t("badJson")}: ${err.message}`);
      }
    }
    const outcome = $("kt-outcome").value;
    if (!outcome) throw Error(t("ktNoOutcome"));
    const timeCol = $("kt-time").value;
    const dims = [...$("kt-dims-list").querySelectorAll("input:checked")]
      .map((el) => el.value)
      .filter((c) => c !== outcome && c !== timeCol);
    return {
      method,
      name: ktRunName,
      runs: looksJson ? rawRuns : normalizeKtRuns(rawRuns),
      outcome,
      time_col: timeCol,
      dims: dims.length ? dims : null,
      changes: rawChanges,
    };
  }
  return {
    method,
    data: parseEditor("redteam-input"),
    files: parseEditor("target-input"),
  };
}
// Pyodide reports a Python exception as a whole traceback. Show only the engine's own
// message (the text after the last frame and the exception type); the console keeps the rest.
function plainError(error) {
  const text = String(error?.message ?? error).trimEnd();
  if (!text.startsWith("Traceback (most recent call last)")) return text;
  const lines = text.split("\n");
  let i = lines.findLastIndex((line) => /^\s+File "/.test(line)) + 1;
  while (i < lines.length - 1 && /^\s/.test(lines[i])) i++;
  return lines
    .slice(i)
    .join("\n")
    .replace(/^(?:[A-Za-z_]\w*\.)*[A-Za-z_]\w*: /, "");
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
    lastResults[method] = { result, request, lang, version };
    render(method, result, request);
  } catch (e) {
    if (
      version === inputVersion[method] &&
      job === jobs[method] &&
      requestLang === lang
    ) {
      console.error(e);
      $(method + "-results").replaceChildren();
      const missing = method === "ach" ? missingSummary() : "";
      const rawMessage = plainError(e);
      const message = method === "kt" ? ktBrowserText(rawMessage) : rawMessage;
      error.textContent = missing ? `${missing}\n\n${t("engineSays")} ${message}` : message;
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
  const out = $(method + "-results");
  out.classList.remove("stale");
  const renderer = {
    ach: renderAch,
    triz: renderTriz,
    redteam: renderRedteam,
    kt: renderKt,
  }[method];
  out.replaceChildren(renderer(result, request));
  if (method === "ach") {
    const missing = missingSummary();
    if (missing)
      out.prepend(make("p", { class: "warning", "data-missing": "true", text: missing }));
  }
}
const ratingClass = (rating) =>
  ["I", "II"].includes(rating)
    ? "inconsistent"
    : ["C", "CC"].includes(rating)
      ? "consistent"
      : "neutral";
const stateKey = (s) =>
  s.catch_all ? "catchAll" : s.refuted ? "refuted" : s.contested ? "contested" : "alive";
function renderAch(r, { data }) {
  const hyps = Array.isArray(data.hypotheses) ? data.hypotheses : [];
  const hText = (id) => hyps.find((x) => String(x.id) === id)?.text || id;
  const lead =
    r.verdict === "no-discrimination"
      ? t("none")
      : t(r.leaders.length > 1 ? "tie" : "leader");
  const out = document.createDocumentFragment();
  out.append(
    make(
      "div",
      { class: "summary-card" },
      make("span", { class: "overline", text: lead }),
      make("strong", { text: r.leaders.map((id) => `${id} · ${hText(id)}`).join(" / ") }),
      note(t("notProbability")),
    ),
    note(t(r.fragile ? "fragile" : "stable")),
    heading("matrix"),
    make(
      "div",
      { class: "legend" },
      make("span", { class: "consistent", text: `C / CC · ${lang === "es" ? "consistente" : "consistent"}` }),
      make("span", { class: "inconsistent", text: `I / II · ${lang === "es" ? "inconsistente" : "inconsistent"}` }),
      make("span", { class: "neutral", text: "N · neutral" }),
    ),
  );
  const observed = (Array.isArray(data.evidence) ? data.evidence : []).filter(
    (e) =>
      String(e.status || "").toLowerCase() === "observed" ||
      (!e.status && e.ref),
  );
  out.append(
    table(
      [t("evidence"), ...hyps.map((x) => String(x.id))],
      observed.map((e) =>
        row([
          `${e.id} · ${e.text}`,
          ...hyps.map((x) => {
            const rating = String(e.ratings?.[x.id] || "N").toUpperCase();
            return make("td", { class: ratingClass(rating), text: rating });
          }),
        ]),
      ),
      "matrix",
    ),
    heading("ranking"),
    table(
      [t("hypothesis"), t("inconsistency"), t("state")],
      r.scores.map((s) =>
        row([`${s.id} · ${s.text}`, String(s.inconsistency), t(stateKey(s))]),
      ),
    ),
    heading("sensitivity"),
    table(
      [t("removed"), t("leadersWithout"), t("changes")],
      r.sensitivity.map((s) =>
        row(
          [s.evidence_id, s.leaders_without.join(", "), t(s.changes_leader ? "yes" : "no")],
          s.changes_leader ? "changed" : null,
        ),
      ),
    ),
    heading("next"),
  );
  const next = r.next_tests[0];
  out.append(
    next
      ? make(
          "div",
          { class: "summary-card" },
          make("strong", { text: `${next.id} · ${next.text}` }),
          note(`${t("priority")}: ${next.priority}`),
        )
      : note(t("noTest")),
  );
  if (r.warnings.length)
    out.append(
      make(
        "details",
        {},
        make("summary", { text: `${t("warnings")} (${r.warnings.length})` }),
        r.warnings.map((w) => make("p", { class: "warning", text: w })),
      ),
    );
  return out;
}
function principleCards(principles) {
  return make(
    "div",
    { class: "principles" },
    principles.map((p) =>
      make(
        "article",
        { class: "principle" },
        make("span", { class: "pill", text: String(p.id).padStart(2, "0") }),
        make("h3", { text: p.name }),
        make("p", { text: p.description }),
        make(
          "p",
          { class: "example" },
          make("strong", { text: t("softwareExample") }),
          make("br"),
          p.software_example,
        ),
      ),
    ),
  );
}
function renderTriz(r) {
  if (r.kind === "same-parameter")
    return make("p", { class: "warning", text: t("sameParameter") });
  return fragment(
    heading("principles"),
    r.status &&
      note(`${t("cellStatus")}: ${t(r.status)} · ${t("sources")}: ${r.sources_agreeing}`),
    r.principles.length ? principleCards(r.principles) : note(t("emptyCell")),
    r.alternative_1973 !== null &&
      make(
        "details",
        {},
        make("summary", { text: t("alternative") }),
        principleCards(r.alternative_1973),
      ),
    r.reverse_cell.length && note(`${t("reverse")}: ${r.reverse_cell.join(", ")}`),
  );
}
function renderRedteam(r) {
  return fragment(
    heading("attackRanking"),
    note(t("quoteNote")),
    r.attacks.length
      ? table(
          ["#", t("finding"), t("risk"), t("severity")],
          r.attacks.map((a) =>
            make(
              "tr",
              {},
              cell(a.rank),
              make(
                "td",
                {},
                make("strong", { text: a.id + " · " + a.class_id }),
                make("br"),
                a.text,
                make("br"),
                make(
                  "small",
                  {},
                  `${t("anchor")}: ${a.where}`,
                  make("br"),
                  `${t("check")}: ${a.check}`,
                ),
              ),
              cell(a.risk),
              cell(a.severity),
            ),
          ),
        )
      : note(t("noAttacks")),
    heading("rejections"),
    r.rejected.length
      ? table(
          ["ID", t("kind"), t("reason")],
          r.rejected.map((a) =>
            make("tr", {}, cell(a.id), cell(t(a.kind)), cell(a.code + " · " + a.detail)),
          ),
        )
      : note(t("noRejections")),
    r.verify_next.length && heading("verification"),
    r.verify_next.length &&
      make(
        "ul",
        {},
        r.verify_next.map((v) =>
          make("li", {}, v.assumption + " · " + v.text, make("br"), v.check),
        ),
      ),
    warningList(r.warnings),
  );
}
const ktPct = (f, n) => (n ? `${((100 * f) / n).toFixed(1)}%` : "-");
const ktFmtP = (p) =>
  p === null || p === undefined ? "-" : p < 1e-4 ? "<0.0001" : p.toPrecision(4).replace(/\.?0+(e|$)/, "$1");
const ktFmtRr = (rr) =>
  rr === null || rr === undefined ? "-" : rr === "inf" ? "∞" : Number(rr).toFixed(2);
const ktJoinList = (items, conj) =>
  items.length <= 1
    ? items[0] || ""
    : items.length === 2
      ? `${items[0]} ${conj} ${items[1]}`
      : `${items.slice(0, -1).join(", ")} ${conj} ${items[items.length - 1]}`;
const ktClauses = (joint) =>
  joint.clauses
    .map((c) => `${c.dim} ${t("ktIsWord")} ${ktJoinList(c.values, t("ktOr"))}`)
    .join(t("ktAndJoin"));
function ktBrowserText(msg) {
  return String(msg)
    .replace(/\s*\(--min-n \d+\)/g, "")
    .replace(/;\s*(?:choose one with|elige una con) --outcome/gi, "")
    .replace(/no --time column/gi, "no time column")
    .replace(/no hay columna --time/gi, "no hay columna de tiempo")
    .replace(/Name it in --dims to force it\./g, "Select it under Dimension columns to include it.")
    .replace(/Nómbrala en --dims para forzarla\./g, "Márcala en Columnas de dimensión para incluirla.");
}
const ktRefCell = (ref) =>
  !ref
    ? "-"
    : ref.startsWith("https://")
      ? make("td", {}, make("a", { href: ref, target: "_blank", rel: "noopener noreferrer", text: ref }))
      : ref;
const ktVals = (cs) =>
  cs.map((c) => `${c.dim}=${c.value} (${c.is.failed}/${c.is.n})`).join("; ");
const ktLines = (lines) => {
  const td = make("td");
  if (!lines.length) {
    td.textContent = "-";
    return td;
  }
  lines.forEach((line, i) => {
    if (i) td.append(make("br"));
    td.append(line);
  });
  return td;
};
function ktCompTable(cs) {
  return table(
    [t("ktDim"), t("ktValue"), t("ktIs"), t("ktIsNot"), t("ktRr"), "p", t("ktPHolm"), t("ktFirstSeen")],
    cs.map((c) =>
      row([
        c.dim,
        c.value,
        make("td", { class: "kt-num", text: `${c.is.failed}/${c.is.n} (${ktPct(c.is.failed, c.is.n)})` }),
        make("td", { class: "kt-num", text: `${c.is_not.failed}/${c.is_not.n} (${ktPct(c.is_not.failed, c.is_not.n)})` }),
        make("td", { class: "kt-num", text: ktFmtRr(c.relative_risk) }),
        make("td", { class: "kt-num", text: ktFmtP(c.p) }),
        make("td", { class: "kt-num", text: ktFmtP(c.p_holm) }),
        c.first_seen || "-",
      ]),
    ),
  );
}
function renderKt(r) {
  const summaryText = r.joint
    ? fmt("ktSpecSummary", {
        f: r.joint.is.failed,
        n: r.joint.is.n,
        clauses: ktClauses(r.joint),
        fo: r.joint.is_not.failed,
        no: r.joint.is_not.n,
      })
    : t("ktSpecNone");
  const specRows = [
    row([
      make("td", {}, make("strong", { text: t("ktWhat") })),
      fmt("ktWhatIs", { outcome: r.outcome, f: r.failures, n: r.rows }),
      fmt("ktWhatNot", { k: r.rows - r.failures }),
    ]),
  ];
  for (const side of ["where", "when"]) {
    const dist = r.distinctions.filter((c) => c.side === side);
    const spared = r.spared.filter((c) => c.side === side);
    const plain = r.plain_dimensions[side] || [];
    const hasSide = (r.dimensions[side] || []).length > 0;
    let isLines = dist.length ? [ktVals(dist)] : hasSide ? [t("ktNoneVal")] : [];
    let notLines = [
      ...(spared.length ? [ktVals(spared)] : []),
      ...(plain.length ? [fmt("ktNotSpecific", { dims: plain.join(", ") })] : []),
    ];
    if (side === "when") {
      if (r.when.first_failure) {
        isLines = [
          fmt("ktFirstFail", { x: r.when.first_failure }),
          fmt("ktLastFail", { x: r.when.last_failure }),
          ...(dist.length ? isLines : []),
        ];
      }
      if (r.when.last_pass_before_first_failure)
        notLines = [fmt("ktLastPass", { x: r.when.last_pass_before_first_failure }), ...notLines];
    }
    specRows.push(
      row([
        make("td", {}, make("strong", { text: t(side === "where" ? "ktWhere" : "ktWhen") })),
        ktLines(isLines),
        ktLines(notLines),
      ]),
    );
  }
  const magIs = [`${r.failures} (${ktPct(r.failures, r.rows)})`];
  if (r.when.trend)
    magIs.push(
      fmt("ktTrend", {
        a: r.when.trend.first_half.failed,
        b: r.when.trend.first_half.n,
        c: r.when.trend.second_half.failed,
        d: r.when.trend.second_half.n,
      }),
    );
  const magNot = r.joint
    ? fmt("ktOutside", {
        f: r.joint.is_not.failed,
        n: r.joint.is_not.n,
        rate: ktPct(r.joint.is_not.failed, r.joint.is_not.n),
      })
    : "-";
  specRows.push(row([make("td", {}, make("strong", { text: t("ktMagnitude") })), ktLines(magIs), magNot]));

  const changesNodes = [];
  if (r.changes.given > 0 && r.when.first_failure) {
    const key = r.when.last_pass_before_first_failure ? "ktWindow" : "ktWindowOpen";
    changesNodes.push(
      note(
        fmt(key, {
          a: r.when.last_pass_before_first_failure,
          b: r.when.first_failure,
          k: r.changes.in_window.length,
          n: r.changes.given,
        }),
      ),
    );
    if (r.changes.in_window.length) {
      changesNodes.push(
        table(
          [t("idCol"), t("ktAt"), t("ktChangeText"), t("refLabel")],
          r.changes.in_window.map((c) => row([c.id, c.at, c.text, ktRefCell(c.ref)])),
        ),
      );
    }
  }
  if (r.changes.new_values.length) {
    changesNodes.push(
      make(
        "ul",
        {},
        r.changes.new_values.map((c) =>
          make("li", { text: fmt("ktNewValue", { dim: c.dim, value: c.value, at: c.first_seen }) }),
        ),
      ),
    );
  }
  if (!r.changes.in_window.length && !r.changes.new_values.length)
    changesNodes.push(note(t("ktNoChanges")));

  return fragment(
    make(
      "div",
      { class: "summary-card" },
      make("span", { class: "overline", text: t("ktSpec") }),
      make("strong", { text: summaryText }),
      note(
        fmt("ktMeta", {
          rows: r.rows,
          f: r.failures,
          outcome: r.outcome,
          rate: ktPct(r.failures, r.rows),
          alpha: r.alpha,
          m: r.min_n,
        }),
      ),
    ),
    heading("ktSpecTable"),
    table(["", t("ktIs"), t("ktIsNot")], specRows),
    r.distinctions.length ? heading("ktDistinctions") : null,
    r.distinctions.length ? ktCompTable(r.distinctions) : null,
    r.distinctions.length ? note(t("ktDistNote")) : null,
    r.spared.length ? heading("ktSpared") : null,
    r.spared.length ? ktCompTable(r.spared) : null,
    heading("ktChanges"),
    ...changesNodes,
    r.refused > 0 ? note(fmt("ktRefused", { n: r.refused, m: r.min_n })) : null,
    warningList((r.warnings || []).map(ktBrowserText)),
  );
}

/* ACH table editor. It edits the same JSON the engine receives and never scores
   or validates: running the matrix is the only check. */
const RATINGS = ["CC", "C", "N", "I", "II"],
  LEVELS = ["low", "medium", "high"],
  STATUSES = ["observed", "proposed"];
const isObject = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
const list = (v) => (Array.isArray(v) ? v : []);
const isBlank = (v) => String(v ?? "").trim() === "";
const itemLabel = (item, index, prefix) =>
  isBlank(item.id) ? `${prefix}#${index + 1}` : String(item.id);
// Defaults shown for absent fields mirror model.parse(); they are not written back unless edited.
const shownStatus = (e) =>
  e.status !== undefined
    ? String(e.status).toLowerCase()
    : isBlank(e.ref)
      ? "proposed"
      : "observed";
const shownLevel = (v) => (v === undefined ? "medium" : String(v).toLowerCase());
const ratingFor = (e, hyp) =>
  isObject(e.ratings) && !isBlank(hyp.id) && e.ratings[String(hyp.id)] !== undefined
    ? String(e.ratings[String(hyp.id)]).toUpperCase()
    : "";
function tableable(data) {
  if (!isObject(data)) return false;
  for (const key of ["hypotheses", "evidence"])
    if (data[key] !== undefined && !(Array.isArray(data[key]) && data[key].every(isObject)))
      return false;
  return list(data.evidence).every((e) => e.ratings === undefined || isObject(e.ratings));
}
function nextId(prefix, items) {
  const used = new Set(items.map((item) => String(item.id)));
  let n = 0;
  for (const id of used) {
    const match = id.match(new RegExp(`^${prefix}(\\d+)$`));
    if (match) n = Math.max(n, Number(match[1]));
  }
  while (used.has(prefix + ++n));
  return prefix + n;
}
const newEvidence = (id) => ({
  id,
  text: "",
  ref: "",
  status: "observed",
  credibility: "medium",
  relevance: "medium",
  ratings: {},
});
const blankMatrix = () => ({
  title: "",
  question: "",
  hypotheses: [1, 2, 3, 4].map((n) => ({ id: `H${n}`, text: "" })),
  evidence: [1, 2, 3].map((n) => newEvidence(`E${n}`)),
});
function choices(values, current, label) {
  const options = values.map((v) => make("option", { value: v, text: label(v) }));
  if (current !== "" && !values.includes(current))
    options.push(make("option", { value: current, text: current }));
  return options;
}
function selectBox(props, values, current, label) {
  const box = make("select", props, choices(values, current, label));
  box.value = current;
  return box;
}
function field(labelKey, id, control) {
  return make("div", { class: "field" }, make("label", { for: id, text: t(labelKey) }), control);
}
const hypLabel = (hyp, i) =>
  isBlank(hyp.text) ? itemLabel(hyp, i, "H") : `${itemLabel(hyp, i, "H")} · ${hyp.text}`;
function renderTable() {
  const data = achModel || {},
    hyps = list(data.hypotheses),
    evs = list(data.evidence);
  $("ach-analysis-title").value = data.title === undefined ? "" : String(data.title);
  $("ach-question").value = data.question === undefined ? "" : String(data.question);
  const box = $("ach-table");
  const head = make(
    "tr",
    {},
    make(
      "th",
      { scope: "col", class: "corner" },
      make("span", { class: "wide-only", text: t("corner") }),
      make("span", { class: "narrow-only", text: t("exportHypotheses") }),
    ),
    hyps.map((hyp, i) => {
      const name = itemLabel(hyp, i, "H");
      return make(
        "th",
        { scope: "col", class: "hyp-head" },
        make(
          "div",
          { class: "head-line" },
          make("span", { class: "item-id", text: name }),
          make("button", {
            type: "button",
            class: "remove",
            id: `ach-h-del-${i}`,
            "data-action": "remove-hypothesis",
            "data-col": i,
            "aria-label": fmt("removeOf", { id: name }),
            text: t("remove"),
          }),
        ),
        make("textarea", {
          id: `ach-h-text-${i}`,
          class: "cell-text",
          rows: 3,
          "data-kind": "h-text",
          "data-col": i,
          "aria-label": fmt("statementOf", { h: name }),
          placeholder: t("statementPlaceholder"),
          value: hyp.text === undefined ? "" : String(hyp.text),
        }),
        make(
          "label",
          { class: "check" },
          make("input", {
            type: "checkbox",
            id: `ach-h-ca-${i}`,
            "data-kind": "h-catch-all",
            "data-col": i,
            "aria-label": fmt("catchAllOf", { h: name }),
            checked: Boolean(hyp.catch_all),
          }),
          make("span", { text: t("catchAllLabel") }),
        ),
      );
    }),
  );
  const rows = evs.map((e, j) => {
    const name = itemLabel(e, j, "E");
    const aria = (key) => fmt("fieldOf", { field: t(key), e: name });
    return make(
      "tr",
      {},
      make(
        "th",
        { scope: "row", class: "ev-head" },
        make(
          "div",
          { class: "head-line" },
          make("span", { class: "item-id", text: name }),
          make("button", {
            type: "button",
            class: "remove",
            id: `ach-e-del-${j}`,
            "data-action": "remove-evidence",
            "data-row": j,
            "aria-label": fmt("removeOf", { id: name }),
            text: t("remove"),
          }),
        ),
        field(
          "textLabel",
          `ach-e-text-${j}`,
          make("textarea", {
            id: `ach-e-text-${j}`,
            class: "cell-text",
            rows: 2,
            "data-kind": "e-text",
            "data-row": j,
            "aria-label": aria("textLabel"),
            placeholder: t("textPlaceholder"),
            value: e.text === undefined ? "" : String(e.text),
          }),
        ),
        field(
          "refLabel",
          `ach-e-ref-${j}`,
          make("input", {
            type: "text",
            id: `ach-e-ref-${j}`,
            "data-kind": "e-ref",
            "data-row": j,
            "aria-label": aria("refLabel"),
            placeholder: t("refPlaceholder"),
            autocomplete: "off",
            value: e.ref === undefined ? "" : String(e.ref),
          }),
        ),
        make(
          "div",
          { class: "field-row" },
          field(
            "typeLabel",
            `ach-e-status-${j}`,
            selectBox(
              { id: `ach-e-status-${j}`, "data-kind": "e-status", "data-row": j, "aria-label": aria("typeLabel") },
              STATUSES,
              shownStatus(e),
              (v) => t(v),
            ),
          ),
          field(
            "credLabel",
            `ach-e-cred-${j}`,
            selectBox(
              { id: `ach-e-cred-${j}`, "data-kind": "e-credibility", "data-row": j, "aria-label": aria("credLabel") },
              LEVELS,
              shownLevel(e.credibility),
              (v) => t(v),
            ),
          ),
          field(
            "relLabel",
            `ach-e-rel-${j}`,
            selectBox(
              { id: `ach-e-rel-${j}`, "data-kind": "e-relevance", "data-row": j, "aria-label": aria("relLabel") },
              LEVELS,
              shownLevel(e.relevance),
              (v) => t(v),
            ),
          ),
        ),
      ),
      hyps.map((hyp, i) => {
        const rating = ratingFor(e, hyp);
        return make(
          "td",
          { class: `rating-cell ${rating ? ratingClass(rating) : ""}` },
          make("label", {
            class: "rating-label narrow-only",
            for: `ach-r-${j}-${i}`,
            "data-col": i,
            text: hypLabel(hyp, i),
          }),
          selectBox(
            {
              id: `ach-r-${j}-${i}`,
              "data-kind": "rating",
              "data-row": j,
              "data-col": i,
              "aria-label": fmt("ratingOf", { e: name, h: itemLabel(hyp, i, "H") }),
              disabled: isBlank(hyp.id),
            },
            ["", ...RATINGS],
            rating,
            (v) => v || t("unrated"),
          ),
        );
      }),
    );
  });
  box.replaceChildren(
    box.querySelector("caption"),
    make("thead", {}, head),
    make("tbody", {}, rows),
  );
}
function setAchLocked(locked) {
  achJsonValid = !locked;
  $("ach-editor").disabled = locked;
  $("ach-table-locked").hidden = !locked;
  $("ach-csv").disabled = locked;
  $("ach-md").disabled = locked;
  $("ach-share").disabled = locked;
}
function setAchData(data) {
  achModel = data;
  $("ach-input").value = pretty(data);
  setAchLocked(false);
  renderTable();
}
function writeAchJson() {
  $("ach-input").value = pretty(achModel);
  $("ach-error").hidden = true;
  markChanged("ach");
}
function onAchJsonInput() {
  clearUndo();
  applyAchJson();
}
function applyAchJson() {
  markChanged("ach");
  let data;
  try {
    data = JSON.parse($("ach-input").value);
  } catch (error) {
    setAchLocked(true);
    $("ach-error").textContent = `${t("badJson")}: ${error.message}`;
    $("ach-error").hidden = false;
    return;
  }
  $("ach-error").hidden = true;
  if (!tableable(data)) {
    setAchLocked(true);
    return;
  }
  achModel = data;
  setAchLocked(false);
  renderTable();
}
function onAchTableEdit(event) {
  const target = event.target,
    kind = target.dataset.kind;
  const discrete = target.tagName === "SELECT" || target.type === "checkbox";
  if (!kind || !achModel || discrete !== (event.type === "change")) return;
  const hyp = list(achModel.hypotheses)[Number(target.dataset.col)],
    e = list(achModel.evidence)[Number(target.dataset.row)];
  clearUndo();
  if (kind === "h-text") {
    hyp.text = target.value;
    const label = hypLabel(hyp, Number(target.dataset.col));
    for (const el of $("ach-table").querySelectorAll(`.rating-label[data-col="${target.dataset.col}"]`))
      el.textContent = label;
  }
  else if (kind === "h-catch-all") hyp.catch_all = target.checked;
  else if (kind === "e-text") e.text = target.value;
  else if (kind === "e-ref") {
    e.ref = target.value;
    const status = $(`ach-e-status-${target.dataset.row}`);
    if (e.status === undefined && status) status.value = shownStatus(e);
  } else if (kind === "e-status") e.status = target.value;
  else if (kind === "e-credibility") e.credibility = target.value;
  else if (kind === "e-relevance") e.relevance = target.value;
  else if (kind === "rating") {
    if (!isObject(e.ratings)) e.ratings = {};
    if (target.value) e.ratings[String(hyp.id)] = target.value;
    else delete e.ratings[String(hyp.id)];
    target.parentElement.className = `rating-cell ${target.value ? ratingClass(target.value) : ""}`;
  }
  writeAchJson();
}
function onAchMetaInput(key, input) {
  if (!achModel) return;
  clearUndo();
  if (input.value === "") delete achModel[key];
  else achModel[key] = input.value;
  writeAchJson();
}
function changeStructure(change, focusId) {
  if (!achModel) return;
  change(achModel);
  writeAchJson();
  renderTable();
  const focus = $(focusId(achModel));
  if (focus) focus.focus();
}
function addHypothesis() {
  clearUndo();
  changeStructure(
    (data) => {
      data.hypotheses = list(data.hypotheses);
      data.hypotheses.push({ id: nextId("H", data.hypotheses), text: "" });
    },
    (data) => `ach-h-text-${data.hypotheses.length - 1}`,
  );
}
function addEvidence() {
  clearUndo();
  changeStructure(
    (data) => {
      data.evidence = list(data.evidence);
      data.evidence.push(newEvidence(nextId("E", data.evidence)));
    },
    (data) => `ach-e-text-${data.evidence.length - 1}`,
  );
}
/* One level of undo for the actions that delete work in one tap. It keeps the exact JSON text. */
function snapshotAch() {
  return {
    text: $("ach-input").value,
    source: achSource,
    caseIndex: $("case").selectedIndex,
    caseHref: $("case-source").getAttribute("href"),
    caseHidden: $("case-source").hidden,
  };
}
function offerUndo(snapshot, key, vars, focusId) {
  achUndo = { ...snapshot, key, vars, focusId };
  $("ach-undo").textContent = fmt(key, vars);
  $("ach-undo").hidden = false;
}
function clearUndo() {
  achUndo = null;
  $("ach-undo").hidden = true;
}
function undoAch() {
  const snap = achUndo;
  if (!snap) return;
  clearUndo();
  if (linkBanner?.key === "ktLoaded") clearLinkBanner();
  achSource = snap.source;
  $("case").selectedIndex = snap.caseIndex;
  if (snap.caseHref !== null) $("case-source").setAttribute("href", snap.caseHref);
  $("case-source").hidden = snap.caseHidden;
  $("ach-input").value = snap.text;
  applyAchJson();
  $(snap.focusId)?.focus();
}
function removeHypothesis(i) {
  const before = snapshotAch(),
    name = itemLabel(achModel.hypotheses[i], i, "H");
  changeStructure(
    (data) => {
      const [removed] = data.hypotheses.splice(i, 1);
      if (isBlank(removed.id)) return;
      for (const e of list(data.evidence))
        if (isObject(e.ratings)) delete e.ratings[String(removed.id)];
    },
    (data) =>
      data.hypotheses.length
        ? `ach-h-del-${Math.min(i, data.hypotheses.length - 1)}`
        : "ach-add-hypothesis",
  );
  offerUndo(before, "undoRemove", { id: name }, `ach-h-del-${i}`);
}
function removeEvidence(j) {
  const before = snapshotAch(),
    name = itemLabel(achModel.evidence[j], j, "E");
  changeStructure(
    (data) => data.evidence.splice(j, 1),
    (data) =>
      data.evidence.length
        ? `ach-e-del-${Math.min(j, data.evidence.length - 1)}`
        : "ach-add-evidence",
  );
  offerUndo(before, "undoRemove", { id: name }, `ach-e-del-${j}`);
}
function startBlank() {
  const before = snapshotAch();
  clearLinkBanner();
  achSource = "blank";
  setAchData(blankMatrix());
  $("case").selectedIndex = -1;
  $("case-source").hidden = true;
  $("ach-error").hidden = true;
  $("ach-results").replaceChildren();
  delete lastResults.ach;
  markChanged("ach");
  offerUndo(before, "undoBlank", {}, "ach-blank");
  $("ach-h-text-0").focus();
}
// Plain-language list of the empty cells the user can see. The engine still decides what is valid.
function missingSummary() {
  if (!achJsonValid || !achModel) return "";
  const hyps = list(achModel.hypotheses),
    evs = list(achModel.evidence),
    parts = [];
  const noStatement = hyps.filter((x) => isBlank(x.text)).map((x, i) => itemLabel(x, hyps.indexOf(x), "H"));
  const noText = evs.filter((e) => isBlank(e.text)).map((e) => itemLabel(e, evs.indexOf(e), "E"));
  let unrated = 0;
  for (const e of evs)
    for (const hyp of hyps) if (!isBlank(hyp.id) && !ratingFor(e, hyp)) unrated++;
  if (noStatement.length) parts.push(fmt("missStatement", { ids: noStatement.join(", ") }));
  if (noText.length) parts.push(fmt("missText", { ids: noText.join(", ") }));
  if (unrated) parts.push(unrated === 1 ? t("missRatingOne") : fmt("missRatings", { n: unrated }));
  return parts.length ? [t("incomplete"), ...parts].join(" ") : "";
}

/* Exports are built from the table data and, when it is current, the engine's ranking. */
function exportData() {
  const data = achModel || {},
    hyps = list(data.hypotheses),
    evs = list(data.evidence);
  const scored =
    lastResults.ach && lastResults.ach.version === inputVersion.ach
      ? lastResults.ach.result
      : null;
  const ranking = {
    title: t("ranking"),
    note: scored ? t("notProbability") : t("notScored"),
    head: scored ? [t("rankCol"), t("idCol"), t("hypothesis"), t("inconsistency"), t("state")] : [],
    rows: scored
      ? scored.scores.map((s) => [s.rank, s.id, s.text, s.inconsistency, t(stateKey(s))])
      : [],
  };
  return {
    title: data.title === undefined ? "" : String(data.title),
    question: data.question === undefined ? "" : String(data.question),
    sections: [
      {
        title: t("exportHypotheses"),
        head: [t("idCol"), t("hypothesis"), t("catchAllLabel")],
        rows: hyps.map((x, i) => [itemLabel(x, i, "H"), x.text ?? "", x.catch_all ? t("yes") : ""]),
      },
      {
        title: t("exportMatrix"),
        head: [
          t("idCol"),
          t("evidenceCol"),
          t("refLabel"),
          t("typeLabel"),
          t("credLabel"),
          t("relLabel"),
          ...hyps.map((x, i) => itemLabel(x, i, "H")),
        ],
        rows: evs.map((e, j) => [
          itemLabel(e, j, "E"),
          e.text ?? "",
          e.ref ?? "",
          shownStatus(e),
          shownLevel(e.credibility),
          shownLevel(e.relevance),
          ...hyps.map((x) => ratingFor(e, x)),
        ]),
      },
      ranking,
    ],
  };
}
// Quote every field; a leading = + - @ (or tab/CR) gets a ' so spreadsheets show it as text.
function csvCell(value) {
  let text = String(value ?? "");
  if (/^[=+\-@\t\r]/.test(text)) text = "'" + text;
  return `"${text.replace(/"/g, '""')}"`;
}
function toCsv(x) {
  const lines = [
    [t("exportTitle"), x.title],
    [t("exportQuestion"), x.question],
  ];
  for (const section of x.sections) {
    lines.push([], [section.title]);
    if (section.note) lines.push([section.note]);
    if (section.head.length) lines.push(section.head, ...section.rows);
  }
  return "\uFEFF" + lines.map((row) => row.map(csvCell).join(",")).join("\r\n") + "\r\n";
}
const mdCell = (value) =>
  String(value ?? "")
    .replace(/[\\|<>&`*_[\]]/g, (ch) => "\\" + ch)
    .replace(/\r\n|\r|\n/g, "<br>");
function toMarkdown(x) {
  const out = [`# ${mdCell(x.title || t("titlePlaceholder"))}`, ""];
  if (x.question) out.push(`**${mdCell(t("exportQuestion"))}:** ${mdCell(x.question)}`, "");
  const mdRow = (cells) => `| ${cells.map(mdCell).join(" | ")} |`;
  for (const section of x.sections) {
    out.push(`## ${mdCell(section.title)}`, "");
    if (section.note) out.push(mdCell(section.note), "");
    if (section.head.length)
      out.push(
        mdRow(section.head),
        `|${section.head.map(() => " --- ").join("|")}|`,
        ...section.rows.map(mdRow),
        "",
      );
  }
  return out.join("\n");
}
function download(name, type, text) {
  const url = URL.createObjectURL(new Blob([text], { type }));
  const link = make("a", { href: url, download: name, hidden: true });
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

$("ach-table").addEventListener("input", onAchTableEdit);
$("ach-table").addEventListener("change", onAchTableEdit);
$("ach-table").addEventListener("click", (event) => {
  const button = event.target.closest("[data-action]");
  if (!button) return;
  if (button.dataset.action === "remove-hypothesis") removeHypothesis(Number(button.dataset.col));
  else removeEvidence(Number(button.dataset.row));
});
$("ach-analysis-title").addEventListener("input", (event) => onAchMetaInput("title", event.target));
$("ach-question").addEventListener("input", (event) => onAchMetaInput("question", event.target));
$("ach-add-hypothesis").addEventListener("click", addHypothesis);
$("ach-add-evidence").addEventListener("click", addEvidence);
$("ach-blank").addEventListener("click", startBlank);
$("ach-undo").addEventListener("click", undoAch);
$("ach-input").addEventListener("input", onAchJsonInput);
$("ach-csv").addEventListener("click", () =>
  download("ach-matrix.csv", "text/csv;charset=utf-8", toCsv(exportData())),
);
$("ach-md").addEventListener("click", () =>
  download("ach-matrix.md", "text/markdown;charset=utf-8", toMarkdown(exportData())),
);

$("language").addEventListener("change", async () => {
  lang = $("language").value;
  translate();
  if (achModel) renderTable();
  const url = new URL(location.href);
  url.searchParams.set("lang", lang);
  history.replaceState(null, "", url);
  for (const method of ["ach", "triz", "redteam", "kt"]) {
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
/* Share links carry the matrix in the URL fragment (#ach=v1.<base64url(deflate-raw(json))>).
   Nothing leaves the browser. 8,000 chars stays within common browser and chat-app URL limits;
   256 KiB unpacked caps decompression to prevent memory exhaustion on hostile links. */
const SHARE_PREFIX = "#ach=",
  SHARE_VERSION = "1",
  MAX_SHARE_URL_LENGTH = 8000,
  MAX_SHARE_FRAGMENT_LENGTH = 32768,
  MAX_UNPACKED_BYTES = 256 * 1024;
function showLinkBanner(key, vars = {}, isError = false) {
  linkBanner = { key, vars, isError };
  const el = $("ach-link-banner");
  el.textContent = fmt(key, vars);
  el.classList.toggle("is-error", isError);
  el.setAttribute("role", isError ? "alert" : "status");
  el.hidden = false;
}
function clearLinkBanner() {
  linkBanner = null;
  $("ach-link-banner").hidden = true;
}
function toBase64Url(bytes) {
  let binary = "";
  for (let i = 0; i < bytes.length; i += 0x8000)
    binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}
function fromBase64Url(text) {
  if (!/^[A-Za-z0-9\-_]+$/.test(text)) throw { code: "shareDamaged" };
  const padded =
    text.replace(/-/g, "+").replace(/_/g, "/") +
    "=".repeat((4 - (text.length % 4)) % 4);
  let binary;
  try {
    binary = atob(padded);
  } catch {
    throw { code: "shareDamaged" };
  }
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
  return bytes;
}
async function compressBytes(bytes) {
  if (typeof CompressionStream === "undefined") throw { code: "shareNoStream" };
  const stream = new CompressionStream("deflate-raw");
  const writer = stream.writable.getWriter();
  const readPromise = new Response(stream.readable).arrayBuffer();
  await writer.write(bytes);
  await writer.close();
  return new Uint8Array(await readPromise);
}
async function decompressBytes(bytes) {
  if (typeof DecompressionStream === "undefined") throw { code: "shareNoStream" };
  const stream = new DecompressionStream("deflate-raw");
  const writer = stream.writable.getWriter();
  const reader = stream.readable.getReader();
  const writeDone = (async () => {
    try {
      await writer.write(bytes);
      await writer.close();
    } catch {
      // Reader cancellation or corrupt-stream errors surface on the read side.
    }
  })();
  const chunks = [];
  let total = 0;
  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      total += value.byteLength;
      if (total > MAX_UNPACKED_BYTES) {
        reader.cancel().catch(() => {});
        writer.abort().catch(() => {});
        throw { code: "shareOversized" };
      }
      chunks.push(value);
    }
  } catch (err) {
    if (err && err.code) throw err;
    throw { code: "shareDamaged" };
  } finally {
    await writeDone;
  }
  const out = new Uint8Array(total);
  let offset = 0;
  for (const chunk of chunks) {
    out.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return out;
}
async function encodeSharePayload(data) {
  const bytes = new TextEncoder().encode(JSON.stringify(data));
  const compressed = await compressBytes(bytes);
  return `v${SHARE_VERSION}.${toBase64Url(compressed)}`;
}
async function decodeShareFragment(hash) {
  const raw = hash.slice(SHARE_PREFIX.length);
  const match = raw.match(/^v(\d+)\.([A-Za-z0-9\-_]+)$/);
  if (!match) throw { code: "shareDamaged" };
  const [, version, encoded] = match;
  if (version !== SHARE_VERSION)
    throw { code: "shareVersion", vars: { v: version } };
  if (encoded.length > MAX_SHARE_FRAGMENT_LENGTH)
    throw { code: "shareOversized" };
  const compressed = fromBase64Url(encoded);
  const unpacked = await decompressBytes(compressed);
  let text, data;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(unpacked);
    data = JSON.parse(text);
  } catch {
    throw { code: "shareDamaged" };
  }
  if (!tableable(data)) throw { code: "shareInvalid" };
  return data;
}
const KEPT = {
  shareDamaged: "shareDamagedKept",
  shareOversized: "shareOversizedKept",
  shareVersion: "shareVersionKept",
  shareInvalid: "shareInvalidKept",
};
async function loadShareLink(hash, replaces = false) {
  try {
    const data = await decodeShareFragment(hash);
    const before = replaces && snapshotAch();
    achSource = "link";
    switchMethod("ach");
    $("ach-input").value = pretty(data);
    applyAchJson();
    $("case").selectedIndex = -1;
    $("case-source").hidden = true;
    showLinkBanner("shareLoaded");
    if (before) offerUndo(before, "undoBlank", {}, "ach-share");
    if (ready) await run("ach");
    return true;
  } catch (err) {
    const key = err?.code || "shareDamaged";
    // At start-up the default example is shown next; in an open tab the current matrix stays.
    showLinkBanner(replaces && KEPT[key] ? KEPT[key] : key, err?.vars || {}, true);
    return false;
  }
}
function switchMethod(method) {
  if (!["ach", "triz", "redteam", "kt"].includes(method)) return;
  currentMethod = method;
  document.querySelectorAll("[data-method]").forEach((b) => {
    const active = b.dataset.method === method;
    b.classList.toggle("active", active);
    b.setAttribute("aria-pressed", String(active));
  });
  document
    .querySelectorAll(".method-panel")
    .forEach((p) => (p.hidden = p.id !== currentMethod));
  if (ready && currentMethod === "kt" && !lastResults.kt && $("kt-runs").value)
    run("kt");
  else if (
    ready &&
    lastResults[currentMethod] &&
    lastResults[currentMethod].lang !== lang
  )
    run(currentMethod);
}
document.querySelectorAll("[data-method]").forEach((button) =>
  button.addEventListener("click", () => switchMethod(button.dataset.method)),
);
document
  .querySelectorAll(".run")
  .forEach((b) => b.addEventListener("click", () => run(b.dataset.run)));
for (const [id, method] of [
  ["redteam-input", "redteam"],
  ["target-input", "redteam"],
])
  $(id).addEventListener("input", () => markChanged(method));
for (const id of ["improving", "worsening"])
  $(id).addEventListener("change", () => {
    parameterHints();
    markChanged("triz");
  });
$("case").addEventListener("change", () => selectCase());
$("ach-share").addEventListener("click", async () => {
  try {
    const data = parseEditor("ach-input");
    const payload = await encodeSharePayload(data);
    const url = new URL(location.href);
    url.searchParams.delete("start");
    url.searchParams.delete("method");
    url.hash = `ach=${payload}`;
    const href = url.href;
    if (href.length > MAX_SHARE_URL_LENGTH) {
      $("share-details").hidden = true;
      $("ach-error").textContent = fmt("shareTooLong", {
        n: href.length,
        max: MAX_SHARE_URL_LENGTH,
      });
      $("ach-error").hidden = false;
      return;
    }
    $("ach-error").hidden = true;
    $("share-output").value = href;
    try {
      await navigator.clipboard.writeText(href);
      $("ach-share").textContent = t("linkCopied");
      $("share-details").hidden = true;
    } catch {
      $("share-details").hidden = false;
      $("share-details").open = true;
      $("share-output").focus();
      $("share-output").select();
    }
  } catch (e) {
    $("ach-error").textContent = e?.code ? fmt(e.code, e.vars || {}) : e.message;
    $("ach-error").hidden = false;
  }
});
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
function ktDetectDelimiter(text) {
  const firstLine = text.split(/\r?\n/, 1)[0] || "";
  const counts = { ",": 0, ";": 0, "\t": 0 };
  let inQuotes = false;
  for (let i = 0; i < firstLine.length; i++) {
    const ch = firstLine[i];
    if (inQuotes) {
      if (ch === '"' && firstLine[i + 1] === '"') i++;
      else if (ch === '"') inQuotes = false;
    } else if (ch === '"') inQuotes = true;
    else if (ch in counts) counts[ch]++;
  }
  if (counts[","] > 0 && counts[","] >= counts[";"] && counts[","] >= counts["\t"]) return ",";
  if (counts["\t"] > 0 && counts["\t"] >= counts[";"]) return "\t";
  if (counts[";"] > 0) return ";";
  return ",";
}
function ktParseDelimited(text, delim) {
  const rows = [];
  let row = [],
    cur = "",
    inQuotes = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inQuotes) {
      if (ch === '"' && text[i + 1] === '"') {
        cur += '"';
        i++;
      } else if (ch === '"') inQuotes = false;
      else cur += ch;
    } else if (ch === '"' && !cur) inQuotes = true;
    else if (ch === delim) {
      row.push(cur);
      cur = "";
    } else if (ch === "\r" || ch === "\n") {
      if (ch === "\r" && text[i + 1] === "\n") i++;
      row.push(cur);
      if (row.some((cell) => cell !== "")) rows.push(row);
      row = [];
      cur = "";
    } else cur += ch;
  }
  row.push(cur);
  if (row.some((cell) => cell !== "")) rows.push(row);
  return rows;
}
function ktToCsv(rows) {
  return rows
    .map((r) =>
      r
        .map((cell) =>
          /[",\r\n]/.test(cell) ? `"${cell.replace(/"/g, '""')}"` : cell,
        )
        .join(","),
    )
    .join("\n");
}
function normalizeKtRuns(text) {
  const clean = text.replace(/^\uFEFF/, "");
  const trimmed = clean.trimStart();
  if (!trimmed || trimmed[0] === "[" || trimmed[0] === "{") return clean;
  const delim = ktDetectDelimiter(trimmed);
  if (delim === ",") return clean;
  return ktToCsv(ktParseDelimited(clean, delim));
}
function parseKtColumns(text) {
  const clean = text.replace(/^\uFEFF/, "").trimStart();
  if (!clean) return [];
  if (clean[0] === "[" || clean[0] === "{") {
    try {
      let data = JSON.parse(clean);
      if (isObject(data) && Array.isArray(data.runs)) data = data.runs;
      if (!Array.isArray(data)) return [];
      const cols = [];
      for (const row of data) {
        if (!isObject(row)) continue;
        for (const k of Object.keys(row)) if (k && !cols.includes(k)) cols.push(k);
      }
      return cols;
    } catch {
      return [];
    }
  }
  const delim = ktDetectDelimiter(clean);
  const header = ktParseDelimited(clean.split(/\r?\n/, 1)[0] || "", delim)[0] || [];
  const seen = new Set();
  return header
    .map((c) => c.trim())
    .filter((c) => c && !seen.has(c) && seen.add(c));
}
function renderKtDimCheckboxes(cols, outcome, time, presetDims = null, prevChecked = null) {
  const list = $("kt-dims-list");
  const eligible = cols.filter((c) => c !== outcome && c !== time);
  const keepPrev = !presetDims && prevChecked !== null;
  list.replaceChildren(
    ...eligible.map((c) => {
      const box = make("input", { type: "checkbox", value: c });
      box.checked = presetDims
        ? presetDims.has(c)
        : keepPrev
          ? prevChecked.has(c)
          : true;
      box.addEventListener("change", () => markChanged("kt"));
      return make("label", { class: "kt-dim-chip" }, box, make("span", { text: c }));
    }),
  );
}
function populateKtColumns(preset = null) {
  const cols = parseKtColumns($("kt-runs").value);
  const prevOutcome = $("kt-outcome").value;
  const prevTime = $("kt-time").value;
  const prevBoxes = [...$("kt-dims-list").querySelectorAll("input")];
  const prevDims = new Set(prevBoxes.filter((el) => el.checked).map((el) => el.value));
  const hadDims = prevBoxes.length > 0;
  const outcomeGuess =
    cols.find((c) => /^(failed|failure|outcome|status|result|error|fallo)$/i.test(c)) ||
    cols[cols.length - 1] ||
    "";
  const outcome =
    preset?.outcome && cols.includes(preset.outcome)
      ? preset.outcome
      : cols.includes(prevOutcome)
        ? prevOutcome
        : outcomeGuess;
  const timeGuess =
    cols.find(
      (c) =>
        c !== outcome &&
        /^(started|timestamp|time|date|created_at|at|fecha|hora)$/i.test(c),
    ) || "";
  const time =
    preset !== null
      ? preset.time_col && cols.includes(preset.time_col)
        ? preset.time_col
        : ""
      : prevTime && cols.includes(prevTime)
        ? prevTime
        : timeGuess;
  const presetDims = preset?.dims
    ? new Set(preset.dims.split(",").map((s) => s.trim()).filter(Boolean))
    : null;
  const keepPrevDims =
    !presetDims &&
    hadDims &&
    [...prevDims].some((d) => cols.includes(d));
  $("kt-outcome").replaceChildren(...cols.map((c) => make("option", { value: c, text: c })));
  if (outcome) $("kt-outcome").value = outcome;
  $("kt-time").replaceChildren(
    make("option", { value: "", text: t("ktNone") }),
    ...cols.map((c) => make("option", { value: c, text: c })),
  );
  $("kt-time").value = time;
  renderKtDimCheckboxes(cols, outcome, time, presetDims, keepPrevDims ? prevDims : null);
}
function loadKtExample() {
  if (!ktExample) return;
  ktRunName = ktExample.name || "runs.csv";
  $("kt-runs").value = ktExample.runs;
  $("kt-changes").value = ktExample.changes || "";
  if (ktExample.issue) {
    $("kt-source").href = ktExample.issue;
    $("kt-source").hidden = false;
  }
  populateKtColumns(ktExample.options || null);
  $("kt-error").hidden = true;
  markChanged("kt");
}
async function sendKtToAch() {
  const button = $("kt-to-ach"),
    error = $("kt-error");
  error.hidden = true;
  button.disabled = true;
  button.textContent = t("running");
  try {
    const fresh =
      lastResults.kt &&
      lastResults.kt.version === inputVersion.kt &&
      lastResults.kt.lang === lang;
    const request = fresh
      ? { method: "kt_to_ach", report: lastResults.kt.result }
      : { ...currentRequest("kt"), method: "kt_to_ach" };
    const achData = await rpc(request);
    const before = snapshotAch();
    switchMethod("ach");
    achSource = "kt";
    setAchData(achData);
    $("case").selectedIndex = -1;
    $("case-source").hidden = true;
    $("ach-error").hidden = true;
    $("ach-results").replaceChildren();
    delete lastResults.ach;
    markChanged("ach");
    showLinkBanner("ktLoaded");
    offerUndo(before, "undoBlank", {}, "ach-h-text-0");
    $("ach-h-text-0")?.focus();
  } catch (e) {
    console.error(e);
    const msg = plainError(e);
    error.textContent =
      msg.startsWith("nothing to import:") || msg.startsWith("nada que importar:")
        ? t("ktNothingToSend")
        : ktBrowserText(msg);
    error.hidden = false;
  } finally {
    button.disabled = !ready;
    button.textContent = t("ktToAch");
  }
}
$("kt-example").addEventListener("click", () => {
  loadKtExample();
  if (ready) run("kt");
});
$("kt-runs").addEventListener("input", () => {
  const clean = $("kt-runs").value.trimStart();
  ktRunName = clean[0] === "[" || clean[0] === "{" ? "runs.json" : "runs.csv";
  populateKtColumns();
  markChanged("kt");
});
for (const id of ["kt-outcome", "kt-time"])
  $(id).addEventListener("change", () => {
    const cols = parseKtColumns($("kt-runs").value);
    const prev = new Set(
      [...$("kt-dims-list").querySelectorAll("input:checked")].map((el) => el.value),
    );
    const prevNames = new Set(
      [...$("kt-dims-list").querySelectorAll("input")].map((el) => el.value),
    );
    for (const c of cols) if (!prevNames.has(c)) prev.add(c);
    renderKtDimCheckboxes(cols, $("kt-outcome").value, $("kt-time").value, null, prev);
    markChanged("kt");
  });
$("kt-changes").addEventListener("input", () => markChanged("kt"));
$("kt-runs-file").addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  ktRunName = file.name || "runs.csv";
  $("kt-runs").value = await file.text();
  populateKtColumns();
  markChanged("kt");
  event.target.value = "";
});
$("kt-changes-file").addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  $("kt-changes").value = await file.text();
  markChanged("kt");
  event.target.value = "";
});
$("kt-to-ach").addEventListener("click", sendKtToAch);
async function getJson(path) {
  const response = await fetch(path);
  if (!response.ok) throw Error(path);
  return response.json();
}
const startupParams = new URLSearchParams(location.search);
const initialHash = location.hash;
if (initialHash.startsWith(SHARE_PREFIX))
  history.replaceState(null, "", location.pathname + location.search);
translate();
const linkReady = initialHash.startsWith(SHARE_PREFIX)
  ? loadShareLink(initialHash)
  : Promise.resolve(false);
// Pasting a link into a tab that already shows the playground only changes the hash: no page load.
window.addEventListener("hashchange", async () => {
  const hash = location.hash;
  if (!hash.startsWith(SHARE_PREFIX)) return;
  history.replaceState(null, "", location.pathname + location.search);
  await loadShareLink(hash, achModel !== null);
});
Promise.all([
  getJson("cases.json"),
  getJson("redteam-example.json"),
  getJson("kt-example.json"),
  linkReady,
])
  .then(([data, ex, ktEx, loadedFromLink]) => {
    cases = data;
    example = ex;
    ktExample = ktEx;
    populateCases();
    loadExample();
    loadKtExample();
    if (loadedFromLink) return;
    const requestedMethod = startupParams.get("method");
    if (
      startupParams.get("start") === "blank" &&
      (!requestedMethod || requestedMethod === "ach")
    ) {
      achSource = "blank";
      switchMethod("ach");
      setAchData(blankMatrix());
      $("case").selectedIndex = -1;
      $("case-source").hidden = true;
      return;
    }
    selectCase(true);
    if (requestedMethod) switchMethod(requestedMethod);
  })
  .catch(() => {
    $("ach-error").textContent = t("assetsError");
    $("ach-error").hidden = false;
  });
startRuntime();
