// Every string shown in the video lives here. Sources in the repo are noted next to each block,
// so the video can be kept in sync when the README, ROADMAP or methods change.

export const FPS = 30;

// Optional background music: drop a file in demo-video/public/ and set its name here (e.g. "music.mp3").
export const MUSIC_FILE: string | null = null;
export const MUSIC_VOLUME = 0.35;

// Scene lengths in seconds (total 48 s).
export const DURATIONS = {
  problem: 4,
  what: 5,
  how: 8,
  methods: 8,
  example: 7,
  roadmap: 6,
  community: 5,
  close: 5,
} as const;

export const BRAND = {
  name: "Clarent",
  initials: "C",
  repo: "github.com/Joaquincuevas/clarent",
};

// README.md, "What is Clarent?"
export const PROBLEM = {
  line1: "Hard bugs and tech decisions",
  line2: "get solved by gut feeling.",
  sub: "People and AI agents tend to anchor on the first plausible hypothesis.",
};

// README.md tagline + "What is Clarent?"
export const WHAT = {
  line1: "Tools that compute,",
  line2: "not prompts that sound smart.",
  sub: "Classic methods from the CIA, the army, Toyota, NASA and Soviet TRIZ, turned into commands. A deterministic engine, no LLM involved.",
};

// README.md "Install" + docs/integrations/mcp.md + README "Quick start" (real output of `ach score`)
export const HOW = {
  line1: "Install once,",
  line2: "pick a method.",
  sub: "MCP server or Claude Code plugin. The engine returns a structured result.",
  steps: [
    { tag: "1", title: "Install", body: "MCP server or Claude Code plugin" },
    { tag: "2", title: "Pick a method", body: "ach, redteam, triz-matrix…" },
    { tag: "3", title: "Structured result", body: "Ranked, validated, with evidence" },
  ],
  terminal: [
    { kind: "cmd", text: "pip install 'clarent-methods[mcp]'" },
    { kind: "cmd", text: "claude mcp add --scope project clarent -- clarent mcp" },
    { kind: "cmd", text: "clarent ach score flaky-test.json" },
    { kind: "out", text: "Leader(s): H1, H5 (margin over the next: 21)" },
    { kind: "out", text: "This is a ranking of inconsistencies, not a probability." },
    { kind: "cmd", text: "clarent ach next flaky-test.json" },
    { kind: "accent", text: "T1  priority=36.0  for=H5  against=H1" },
    { kind: "accent", text: "T2  priority=9.0  for=H1  against=-" },
  ] as { kind: "cmd" | "out" | "accent"; text: string }[],
};

// methods/*/method.toml (id, name, status, summary) and README command table.
export const METHODS = {
  line1: "Twelve methods,",
  line2: "one command each.",
  items: [
    { id: "ach", name: "Analysis of Competing Hypotheses", line: "Ranks rival causes by contradicting evidence.", experimental: false },
    { id: "redteam", name: "Red Team", line: "Attacks a design doc or PR; rejects unanchored findings.", experimental: false },
    { id: "triz-matrix", name: "TRIZ Contradiction Matrix", line: "Improve X without worsening Y: Altshuller's principles.", experimental: false },
    { id: "spc", name: "Statistical Process Control", line: "Tells a real CI shift from noise.", experimental: false },
    { id: "intent", name: "Commander's Intent", line: "Delegates with purpose, end state and limits.", experimental: false },
    { id: "rcf", name: "Reference Class Forecasting", line: "\"How long?\" from your own PR history.", experimental: false },
    { id: "aar", name: "After Action Review", line: "Reviews a release or incident with computed verdicts.", experimental: false },
    { id: "kt", name: "Kepner-Tregoe", line: "Specifies an intermittent CI failure: IS / IS NOT.", experimental: false },
    { id: "fermi", name: "Fermi estimation", line: "A 90% interval instead of one number.", experimental: true },
    { id: "brier", name: "Brier calibration", line: "Scores a ledger of yes/no predictions.", experimental: true },
    { id: "delphi", name: "Delphi estimation", line: "Aggregates anonymous estimates across rounds.", experimental: true },
    { id: "carver", name: "CARVER prioritization", line: "Ranks assets on six 1-10 criteria.", experimental: true },
  ],
};

// docs/demo/triz-lookup.md (real output) + README Quick start command.
export const EXAMPLE = {
  line1: "Improve speed",
  line2: "without adding complexity.",
  question: "clarent triz-matrix lookup latency \"Device complexity\"",
  questionLabel: "Improve «Speed» without worsening «Device complexity»",
  principles: [
    { n: 10, name: "Preliminary action", ex: "Precompute results; warm caches." },
    { n: 28, name: "Mechanics substitution", ex: "Replace polling with events or webhooks." },
    { n: 4, name: "Asymmetry", ex: "Separate read and write paths (CQRS)." },
    { n: 34, name: "Discarding and recovering", ex: "Cache eviction and TTLs; log rotation." },
  ],
  note: "Cell verified against the Altshuller Foundation 1973 table.",
};

// ROADMAP.md
export const ROADMAP = {
  line1: "Where it's going:",
  line2: "one method at a time.",
  sub: "Every engine stays deterministic and stdlib-only.",
  milestones: [
    { version: "v0.5", title: "New methods", date: "End of January 2027", items: "Pugh matrix, Ishikawa, bow-tie, House of Quality" },
    { version: "v0.6", title: "Reliability methods", date: "End of March 2027", items: "FMEA, HAZOP, Theory of Constraints" },
    { version: "v1.0", title: "Systems and agents", date: "Mid-2027", items: "Fault Tree Analysis, STAMP/STPA, agent evals" },
  ],
};

// README.md all-contributors badge + "Contribute"
export const COMMUNITY = {
  count: 11,
  line1: "11 contributors",
  line2: "and room for you.",
  sub: "A method, a fix, a translation, a docs page or a real example all count.",
  labels: ["first-timers-only", "good first issue"],
  labelNote: "Issues kept for people who have never contributed here.",
};

// README.md badges / pyproject.toml / CONTRIBUTING.md
export const CLOSE = {
  stack: "Python ≥ 3.11 · stdlib only · CLI · MCP server · Claude Code plugin · GitHub Action",
  cta: "Contribute",
};
