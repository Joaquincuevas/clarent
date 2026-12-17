import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Card, Logo, Scene } from "../components";
import { C, FONT, MONO, Tone, fg, sub } from "../theme";
import {
  ACH,
  ACH_TERMINAL,
  CAPTIONS,
  CLOSE_TEXT,
  KT,
  KT_TERMINAL,
  NEXT_TERMINAL,
  PROBLEM_ALERT,
  STEP_LABELS,
  TLine,
} from "./data";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.2, 0.8, 0.2, 1);
const RED = "#FF5C5C";
const GREEN = "#2BB673";

const useSpring = (delay: number, cfg = { damping: 200 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: f - delay, fps, config: cfg });
};

// Big caption, one sentence per scene, readable on a phone with the sound off.
const Caption: React.FC<{ text: string; tone: Tone }> = ({ text, tone }) => {
  const s = useSpring(4);
  return (
    <div style={{ position: "absolute", left: 60, right: 60, bottom: 70, display: "flex", justifyContent: "center" }}>
      <div
        style={{
          background: tone === "dark" ? "rgba(255,255,255,0.96)" : C.navy,
          color: tone === "dark" ? C.navy : C.white,
          fontSize: 50,
          fontWeight: 800,
          lineHeight: 1.18,
          letterSpacing: -0.8,
          padding: "26px 38px",
          borderRadius: 28,
          textAlign: "center",
          boxShadow: "0 20px 50px rgba(0,0,0,0.25)",
          opacity: s,
          transform: `translateY(${(1 - s) * 30}px)`,
        }}
      >
        {text}
      </div>
    </div>
  );
};

const StepTag: React.FC<{ text: string; tone: Tone }> = ({ text, tone }) => {
  const s = useSpring(0);
  return (
    <div style={{ position: "absolute", top: 64, left: 60, right: 60, display: "flex", alignItems: "center", justifyContent: "space-between", opacity: s }}>
      <div style={{ fontSize: 30, fontWeight: 800, color: C.accent, letterSpacing: 0.5 }}>{text}</div>
      <div style={{ fontSize: 28, fontWeight: 800, color: fg(tone), opacity: 0.35 }}>Clarent</div>
    </div>
  );
};

// Fast terminal: commands typed at `cps` chars/frame, output pasted at once, the key line highlighted and zoomed.
const FastTerminal: React.FC<{
  lines: TLine[];
  start?: number;
  cps?: number;
  width?: number;
  fontSize?: number;
  zoomAt?: number;
  tilt?: boolean;
}> = ({ lines, start = 4, cps = 3.2, width = 960, fontSize = 26, zoomAt, tilt = true }) => {
  const f = useCurrentFrame();
  const enter = useSpring(start, { damping: 22, stiffness: 110, mass: 0.8 } as never);
  let t = start + 8;
  let outBlock = -1;
  const shown = lines.map((l, i) => {
    let begin = t;
    if (l.kind === "cmd") {
      t += Math.ceil(l.text.length / cps) + 4;
      outBlock = -1;
    } else {
      if (outBlock < 0) {
        outBlock = t + 6; // short beat before the result appears
        t = outBlock;
      }
      begin = outBlock + (i % 2);
      t = begin + 2;
    }
    const el = f - begin;
    if (el < 0) return null;
    if (l.kind === "cmd") {
      const n = Math.min(l.text.length, Math.floor(el * cps));
      return { ...l, text: l.text.slice(0, n), typing: n < l.text.length, age: el };
    }
    return { ...l, typing: false, age: el };
  });
  const z = zoomAt === undefined ? 0 : interpolate(f, [zoomAt, zoomAt + 14], [0, 1], { ...clamp, easing: ease });
  const hlIndex = lines.findIndex((l) => l.kind === "hl");
  const lastVisible = shown.reduce((a, s, i) => (s ? i : a), -1);
  return (
    <div
      style={{
        width,
        transform: `${tilt ? `perspective(2000px) rotateX(${8 * (1 - enter) + 4}deg) rotateY(${-6 * (1 - enter) - 3}deg)` : ""} translateY(${(1 - enter) * 90}px) scale(${1 + 0.06 * z})`,
        transformOrigin: "50% 80%",
        opacity: enter,
        borderRadius: 26,
        background: "#0A1426",
        boxShadow: "0 40px 90px rgba(0,0,0,0.40), 0 0 0 1px rgba(255,255,255,0.08)",
        overflow: "hidden",
        fontFamily: MONO,
      }}
    >
      <div style={{ height: 50, display: "flex", alignItems: "center", gap: 10, padding: "0 22px", background: "#111F38" }}>
        {["#FF5F57", "#FEBC2E", "#28C840"].map((c) => (
          <div key={c} style={{ width: 15, height: 15, borderRadius: 8, background: c }} />
        ))}
        <div style={{ marginLeft: 14, color: C.muted, fontSize: 20, fontFamily: FONT }}>incidente · checkout-api</div>
      </div>
      <div style={{ padding: "22px 26px 26px", fontSize, lineHeight: 1.45 }}>
        {shown.map((s, i) =>
          s ? (
            <div
              key={i}
              style={{
                whiteSpace: "pre-wrap",
                wordBreak: "break-word",
                color: s.kind === "cmd" ? C.white : s.kind === "hl" ? "#FFD2AE" : "#9FB3CF",
                fontWeight: s.kind === "hl" ? 700 : 400,
                padding: s.kind === "hl" ? "6px 12px" : "1px 0",
                margin: s.kind === "hl" ? "6px -12px" : 0,
                borderRadius: 10,
                background: i === hlIndex ? `rgba(242,107,29,${0.28 * z + 0.08})` : "transparent",
                borderLeft: i === hlIndex ? `5px solid rgba(242,107,29,${0.4 + 0.6 * z})` : "none",
                opacity: s.kind === "cmd" ? 1 : Math.min(1, s.age / 4),
              }}
            >
              {s.kind === "cmd" && <span style={{ color: GREEN }}>$ </span>}
              {s.text}
              {i === lastVisible && s.kind === "cmd" && (
                <span style={{ background: C.white, marginLeft: 2 }}>&nbsp;</span>
              )}
            </div>
          ) : null,
        )}
      </div>
    </div>
  );
};

// ---------------- Scene 1: problem ----------------
export const StoryProblem: React.FC = () => {
  const pulse = 0.5 + 0.5 * Math.sin(useCurrentFrame() / 5);
  const hyps = ACH.ranking.filter((h) => !h.status.includes("comodín")).sort((a, b) => a.id.localeCompare(b.id));
  return (
    <Scene tone="dark" watermark>
      <AbsoluteFill style={{ padding: "190px 60px 0", alignItems: "center" }}>
        <Card tone="dark" delay={0} style={{ width: 960, padding: "30px 34px", display: "flex", alignItems: "center", gap: 26 }}>
          <div style={{ width: 26, height: 26, borderRadius: 13, background: RED, boxShadow: `0 0 ${10 + 24 * pulse}px ${RED}` }} />
          <div style={{ fontFamily: MONO, color: C.white, fontSize: 38, fontWeight: 700 }}>{PROBLEM_ALERT.service}</div>
          <div style={{ marginLeft: "auto", fontSize: 64, fontWeight: 800, color: RED, fontFamily: MONO }}>{PROBLEM_ALERT.status}</div>
        </Card>
        <div style={{ width: 960, marginTop: 40, display: "flex", flexDirection: "column", gap: 20 }}>
          {hyps.map((h, i) => (
            <Card key={h.id} tone="dark" delay={8 + i * 5} style={{ padding: "26px 30px", display: "flex", gap: 24, alignItems: "center" }}>
              <div style={{ fontSize: 38, fontWeight: 800, color: C.accent, width: 70 }}>{h.id}</div>
              <div style={{ fontSize: 38, fontWeight: 700, color: C.white, lineHeight: 1.2 }}>{h.text}</div>
              <div style={{ marginLeft: "auto", fontSize: 52, fontWeight: 800, color: C.muted }}>?</div>
            </Card>
          ))}
        </div>
      </AbsoluteFill>
      <Caption text={CAPTIONS.problem} tone="dark" />
    </Scene>
  );
};

// ---------------- Scene 2: ACH ----------------
const cellColor = (v: string) =>
  v.startsWith("C") ? { bg: "rgba(43,182,115,0.16)", fg: GREEN } : v.startsWith("I") ? { bg: "rgba(255,92,92,0.16)", fg: RED } : { bg: "rgba(11,27,51,0.05)", fg: C.mutedDark };

export const StoryAch: React.FC = () => {
  const f = useCurrentFrame();
  const verdictAt = 230;
  const zoomAt = 300;
  const v = interpolate(f, [verdictAt, verdictAt + 14], [0, 1], { ...clamp, easing: ease });
  const z = interpolate(f, [zoomAt, zoomAt + 18], [0, 1], { ...clamp, easing: ease });
  const status = Object.fromEntries(ACH.ranking.map((r) => [r.id, r]));
  const colW = 118;
  return (
    <Scene tone="light">
      <StepTag text={STEP_LABELS.ach} tone="light" />
      <AbsoluteFill style={{ top: 130, alignItems: "center" }}>
        <FastTerminal lines={ACH_TERMINAL} start={4} zoomAt={verdictAt} />
      </AbsoluteFill>
      <AbsoluteFill style={{ top: 500, alignItems: "center" }}>
        <div style={{ transform: `scale(${1 + 0.07 * z})`, transformOrigin: "22% 30%" }}>
          <Card tone="light" delay={70} style={{ width: 960, padding: "26px 30px 22px" }}>
            <div style={{ display: "flex", alignItems: "flex-end", paddingBottom: 12, borderBottom: "1px solid rgba(11,27,51,0.08)" }}>
              <div style={{ flex: 1, fontSize: 22, fontWeight: 800, color: C.mutedDark, letterSpacing: 1.2, textTransform: "uppercase" }}>
                Matriz ACH
              </div>
              {ACH.hypothesisIds.map((h) => {
                const s = status[h];
                const refuted = s.status === "refutada";
                const alive = s.status === "viva";
                return (
                  <div key={h} style={{ width: colW, textAlign: "center" }}>
                    <div style={{ fontSize: 34, fontWeight: 800, color: alive && v > 0 ? GREEN : refuted ? `rgba(11,27,51,${1 - 0.6 * v})` : C.navy, textDecoration: refuted && v > 0.5 ? "line-through" : "none" }}>
                      {h}
                    </div>
                    <div style={{ fontSize: 17, fontWeight: 700, height: 22, color: alive ? GREEN : refuted ? RED : C.mutedDark, opacity: v }}>{s.status}</div>
                  </div>
                );
              })}
            </div>
            {ACH.matrix.map((row, i) => (
              <MatrixRow key={row.id} delay={86 + i * 14} row={row} colW={colW} ids={ACH.hypothesisIds} dim={v} status={status} />
            ))}
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "8px 24px", marginTop: 16, opacity: interpolate(f, [150, 166], [0, 1], clamp) }}>
              {ACH.ranking
                .slice()
                .sort((a, b) => a.id.localeCompare(b.id))
                .map((h) => (
                  <div key={h.id} style={{ fontSize: 19, color: C.mutedDark, lineHeight: 1.25 }}>
                    <b style={{ color: C.navy }}>{h.id}</b> {h.text}
                  </div>
                ))}
            </div>
          </Card>
        </div>
      </AbsoluteFill>
      <Caption text={CAPTIONS.ach} tone="light" />
    </Scene>
  );
};

const MatrixRow: React.FC<{
  delay: number;
  row: { id: string; text: string; cells: string[] };
  colW: number;
  ids: string[];
  dim: number;
  status: Record<string, { status: string }>;
}> = ({ delay, row, colW, ids, dim, status }) => {
  const s = useSpring(delay);
  return (
    <div style={{ display: "flex", alignItems: "center", padding: "12px 0", borderBottom: "1px solid rgba(11,27,51,0.06)", opacity: s, transform: `translateX(${(1 - s) * 30}px)` }}>
      <div style={{ flex: 1, fontSize: 21, lineHeight: 1.25, color: C.navy, paddingRight: 16 }}>
        <b>{row.id}</b> {row.text}
      </div>
      {row.cells.map((c, j) => {
        const col = cellColor(c);
        const refuted = status[ids[j]].status === "refutada";
        return (
          <div key={j} style={{ width: colW, display: "flex", justifyContent: "center", opacity: refuted ? 1 - 0.55 * dim : 1 }}>
            <div style={{ minWidth: 64, padding: "8px 0", borderRadius: 12, textAlign: "center", fontFamily: MONO, fontWeight: 800, fontSize: 25, background: col.bg, color: col.fg }}>{c}</div>
          </div>
        );
      })}
    </div>
  );
};

// ---------------- Scene 3: KT ----------------
export const StoryKt: React.FC = () => {
  const f = useCurrentFrame();
  const hlAt = 70;
  const changeAt = 260;
  const c = interpolate(f, [changeAt, changeAt + 14], [0, 1], { ...clamp, easing: ease });
  return (
    <Scene tone="dark">
      <StepTag text={STEP_LABELS.kt} tone="dark" />
      <AbsoluteFill style={{ top: 130, alignItems: "center" }}>
        <FastTerminal lines={KT_TERMINAL} start={4} zoomAt={hlAt} fontSize={24} />
      </AbsoluteFill>
      <AbsoluteFill style={{ top: 480, alignItems: "center" }}>
        <div style={{ width: 960, display: "flex", gap: 20 }}>
          <IsCol title="ES" items={KT.where.is} color={RED} delay={120} />
          <IsCol title="ES NO (podría, pero no)" items={KT.where.isNot} foot={KT.where.notSpecific} color={GREEN} delay={132} />
        </div>
        <div style={{ transform: `scale(${1 + 0.05 * c})` }}>
          <Card tone="dark" delay={190} style={{ width: 960, marginTop: 20, padding: "22px 28px", boxSizing: "border-box", border: `2px solid rgba(242,107,29,${0.15 + 0.85 * c})` }}>
            <div style={{ fontSize: 21, color: C.muted, lineHeight: 1.3 }}>{KT.changesLine}</div>
            <div style={{ fontFamily: MONO, fontSize: 24, color: "#FFD2AE", fontWeight: 700, marginTop: 12, lineHeight: 1.35 }}>{KT.change}</div>
          </Card>
        </div>
      </AbsoluteFill>
      <Caption text={CAPTIONS.kt} tone="dark" />
    </Scene>
  );
};

const IsCol: React.FC<{ title: string; items: string[]; foot?: string; color: string; delay: number }> = ({ title, items, foot, color, delay }) => (
  <Card tone="dark" delay={delay} style={{ flex: 1, padding: "20px 24px" }}>
    <div style={{ fontSize: 21, fontWeight: 800, color, letterSpacing: 1.2, textTransform: "uppercase" }}>Dónde · {title}</div>
    {items.map((it) => (
      <div key={it} style={{ fontFamily: MONO, fontSize: 23, color: C.white, marginTop: 10 }}>{it}</div>
    ))}
    {foot && <div style={{ fontSize: 20, color: C.muted, marginTop: 12 }}>{foot}</div>}
  </Card>
);

// ---------------- Scene 4: result ----------------
export const StoryResult: React.FC = () => {
  const alive = ACH.ranking.filter((r) => r.status === "viva").map((r) => r.id);
  const refuted = ACH.ranking.filter((r) => r.status === "refutada").map((r) => r.id);
  const rows = [
    { k: "ACH", v: `${alive.join(", ")} en pie · ${refuted.join(", ")} refutadas` },
    { k: "KT", v: KT.spec.replace(/^Especificación\.\s*/, "") },
    { k: "Próxima prueba", v: NEXT_TERMINAL[2].text },
  ];
  return (
    <Scene tone="light" watermark>
      <StepTag text={STEP_LABELS.result} tone="light" />
      <AbsoluteFill style={{ top: 130, alignItems: "center" }}>
        <FastTerminal lines={NEXT_TERMINAL} start={4} zoomAt={44} />
      </AbsoluteFill>
      <AbsoluteFill style={{ top: 470, alignItems: "center" }}>
        <div style={{ width: 960, display: "flex", flexDirection: "column", gap: 18 }}>
          {rows.map((r, i) => (
            <Card key={r.k} tone="light" delay={80 + i * 12} style={{ padding: "22px 28px", display: "flex", gap: 22, alignItems: "baseline" }}>
              <div style={{ width: 200, flexShrink: 0, fontSize: 24, fontWeight: 800, color: i === 2 ? C.accent : C.mutedDark, textTransform: "uppercase", letterSpacing: 0.8 }}>{r.k}</div>
              <div style={{ fontSize: 30, fontWeight: 700, color: C.navy, lineHeight: 1.25 }}>{r.v}</div>
            </Card>
          ))}
        </div>
      </AbsoluteFill>
      <Caption text={CAPTIONS.result} tone="light" />
    </Scene>
  );
};

// ---------------- Scene 5: close ----------------
export const StoryClose: React.FC = () => {
  const a = useSpring(2, { damping: 15, stiffness: 110 } as never);
  const b = useSpring(16, { damping: 14, stiffness: 120 } as never);
  const c = useSpring(28, { damping: 14, stiffness: 120 } as never);
  return (
    <Scene tone="dark" watermark>
      <AbsoluteFill style={{ alignItems: "center", paddingTop: 230 }}>
        <div style={{ transform: `scale(${0.85 + 0.15 * a})`, opacity: a }}>
          <Logo tone="dark" size={130} />
        </div>
        <div style={{ marginTop: 80, fontFamily: MONO, fontSize: 46, fontWeight: 700, color: C.white, background: "#0A1426", padding: "26px 40px", borderRadius: 22, boxShadow: "0 0 0 1px rgba(255,255,255,0.1)", opacity: b, transform: `translateY(${(1 - b) * 30}px)` }}>
          <span style={{ color: GREEN }}>$ </span>
          {CLOSE_TEXT.install}
        </div>
        <div style={{ marginTop: 46, fontSize: 52, fontWeight: 800, color: C.accent, letterSpacing: -1, opacity: c, transform: `translateY(${(1 - c) * 30}px)` }}>
          {CLOSE_TEXT.repo}
        </div>
        <div style={{ marginTop: 24, fontSize: 24, color: sub("dark"), opacity: c }}>{CLOSE_TEXT.note}</div>
      </AbsoluteFill>
      <Caption text={CAPTIONS.close} tone="dark" />
    </Scene>
  );
};
