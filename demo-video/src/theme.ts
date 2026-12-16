export const C = {
  navy: "#0B1B33",
  navy2: "#132A4D",
  navyLine: "rgba(255,255,255,0.10)",
  sky: "#E7F3FC",
  sky2: "#FFFFFF",
  accent: "#F26B1D",
  accentSoft: "rgba(242,107,29,0.14)",
  white: "#FFFFFF",
  muted: "#8FA3BF",
  mutedDark: "#4A5E7A",
  green: "#3DD68C",
};

export type Tone = "dark" | "light";

export const FONT = "Inter, 'Inter Display', system-ui, sans-serif";
export const MONO = "'DejaVu Sans Mono', ui-monospace, monospace";

export const fg = (t: Tone) => (t === "dark" ? C.white : C.navy);
export const sub = (t: Tone) => (t === "dark" ? C.muted : C.mutedDark);
export const bg = (t: Tone) => (t === "dark" ? C.navy : C.sky);
