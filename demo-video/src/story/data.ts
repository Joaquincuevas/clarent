// Story video (LinkedIn, 1080x1350). Captions and lengths live here; every terminal line and every value in the
// cards comes from outputs.json, the unedited stdout of the real CLI (story/run_story.py).
import outputs from "./outputs.json";

export const STORY_FPS = 30;

// Seconds per scene (62 s in total).
export const STORY_DURATIONS = { problem: 5, ach: 18, kt: 18, result: 12, close: 9 } as const;

// One sentence per scene, readable with the sound off.
export const CAPTIONS = {
  problem: "El servicio se cayó y hay 3 hipótesis. ¿Cuál descarto primero?",
  ach: "ACH cruza cada hipótesis con la evidencia: solo una queda en pie.",
  kt: "Kepner-Tregoe acota dónde falla y qué cambió justo antes.",
  result: "De 3 hipótesis a una prueba concreta, con evidencia.",
  close: "Métodos clásicos que calculan, no prompts.",
};

export const STEP_LABELS = {
  ach: "Paso 1 · ACH (Heuer, CIA)",
  kt: "Paso 2 · Kepner-Tregoe IS / IS NOT",
  result: "Paso 3 · Próxima prueba",
};

export const PROBLEM_ALERT = { service: "checkout-api", status: "503" };
export const CLOSE_TEXT = {
  install: "pip install clarent-methods",
  repo: "github.com/Joaquincuevas/clarent",
  note: `Ejemplo SINTÉTICO · salida real de clarent ${outputs.version}`,
};

// ---------- helpers over the real output ----------
const clean = (s: string) => s.replace(/\*\*/g, "").replace(/`/g, "").replace(/_\(.*?\)_/g, "").trim();

const lines = (stdout: string) => stdout.split("\n");
const lineStarting = (stdout: string, prefix: string) => {
  const l = lines(stdout).find((x) => x.startsWith(prefix));
  if (!l) throw new Error(`line '${prefix}' not found in CLI output`);
  return l;
};

// Rows of the markdown table whose header line starts with `header`.
const table = (stdout: string, header: string): string[][] => {
  const ls = lines(stdout);
  const i = ls.findIndex((x) => x.startsWith(header));
  if (i < 0) throw new Error(`table '${header}' not found in CLI output`);
  const rows: string[][] = [];
  for (let j = i + 2; j < ls.length && ls[j].startsWith("|"); j++) {
    rows.push(ls[j].split("|").slice(1, -1).map((c) => c.trim()));
  }
  return rows;
};

export const ENV_CMD = outputs.env;

const ach = outputs.achScore.stdout;
export const ACH = {
  cmd: outputs.achScore.cmd,
  leader: clean(lineStarting(ach, "- Líder")).replace(/^- /, ""),
  notProbability: clean(lineStarting(ach, "- Esto es")).replace(/^- /, ""),
  // ranking: [#, hypothesis, inconsistency, status, contradicted by]
  ranking: table(ach, "| # | Hipótesis").map((r) => {
    const m = clean(r[1]).match(/^(H\d+)\s+(.*)$/)!;
    return { id: m[1], text: m[2], inconsistency: r[2], status: r[3], contradictedBy: r[4] };
  }),
  // matrix: [evidence, weight, H1..Hn]
  matrix: table(ach, "| Evidencia | peso").map((r) => {
    const m = clean(r[0]).match(/^(E\d+)\s+(.*)$/)!;
    return { id: m[1], text: m[2], weight: r[1], cells: r.slice(2) };
  }),
  hypothesisIds: lineStarting(ach, "| Evidencia | peso").split("|").slice(3, -1).map((c) => c.trim()),
};

const kt = outputs.kt.stdout;
const ktRow = (dim: string) => table(kt, "| | ES").find((r) => r[0] === dim)!;
export const KT = {
  cmd: outputs.kt.cmd,
  summary: clean(lineStarting(kt, "444 filas") || ""),
  spec: clean(lineStarting(kt, "**Especificación.**")),
  where: {
    is: clean(ktRow("DÓNDE")[1]).split("; "),
    isNot: clean(ktRow("DÓNDE")[2]).split("<br>")[0].split("; "),
    notSpecific: clean(ktRow("DÓNDE")[2]).split("<br>")[1] ?? "",
  },
  changesLine: clean(lineStarting(kt, "Cambios entre")),
  change: clean(lineStarting(kt, "- `v2.14`")).replace(/^- /, ""),
};

const next = outputs.achNext.stdout;
export const NEXT = {
  cmd: outputs.achNext.cmd,
  lines: lines(next).filter((l) => l.trim().length > 0),
};

// Terminal lines for each scene: commands are typed, outputs are pasted from outputs.json.
export type TLine = { kind: "cmd" | "out" | "hl"; text: string };
export const ACH_TERMINAL: TLine[] = [
  { kind: "cmd", text: ENV_CMD },
  { kind: "cmd", text: ACH.cmd },
  { kind: "hl", text: ACH.leader },
  { kind: "out", text: ACH.notProbability },
];
export const KT_TERMINAL: TLine[] = [
  { kind: "cmd", text: KT.cmd.replace(" --outcome", " \\\n    --outcome") },
  { kind: "out", text: KT.summary.split(". ")[0] + "." },
  { kind: "hl", text: KT.spec },
];
export const NEXT_TERMINAL: TLine[] = [
  { kind: "cmd", text: NEXT.cmd },
  { kind: "out", text: NEXT.lines[0] },
  { kind: "hl", text: NEXT.lines[1].trim() },
];
