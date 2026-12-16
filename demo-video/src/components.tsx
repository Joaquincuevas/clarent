import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig, Easing } from "remotion";
import { C, FONT, MONO, Tone, bg, fg, sub } from "./theme";
import { BRAND } from "./data";

// Fade + slide in at the start, fade + slide out at the end of the scene.
export const Scene: React.FC<{ tone: Tone; watermark?: boolean; children: React.ReactNode }> = ({
  tone,
  watermark,
  children,
}) => {
  const f = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const ease = Easing.bezier(0.2, 0.8, 0.2, 1);
  const inP = interpolate(f, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const outP = interpolate(f, [durationInFrames - 8, durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: ease,
  });
  return (
    <AbsoluteFill style={{ background: bg(tone), fontFamily: FONT, overflow: "hidden" }}>
      {tone === "dark" ? (
        <AbsoluteFill
          style={{ background: `radial-gradient(1200px 700px at 80% 10%, ${C.navy2} 0%, ${C.navy} 70%)` }}
        />
      ) : (
        <AbsoluteFill style={{ background: `radial-gradient(1200px 700px at 20% 0%, #FFFFFF 0%, ${C.sky} 70%)` }} />
      )}
      {watermark && <Watermark tone={tone} />}
      <AbsoluteFill
        style={{
          opacity: inP * (1 - outP),
          transform: `translateX(${(1 - inP) * 60 - outP * 60}px)`,
        }}
      >
        {children}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Watermark: React.FC<{ tone: Tone }> = ({ tone }) => {
  const f = useCurrentFrame();
  return (
    <div
      style={{
        position: "absolute",
        right: -40,
        bottom: -120,
        fontSize: 460,
        fontWeight: 800,
        letterSpacing: -20,
        color: tone === "dark" ? "rgba(255,255,255,0.045)" : "rgba(11,27,51,0.05)",
        transform: `translateX(${-f * 0.6}px)`,
        whiteSpace: "nowrap",
        lineHeight: 1,
      }}
    >
      {BRAND.name}
    </div>
  );
};

const useRise = (delay: number) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - delay, fps, config: { damping: 200, mass: 0.8 } });
  return { opacity: s, transform: `translateY(${(1 - s) * 30}px)` };
};

export const Headline: React.FC<{
  tone: Tone;
  line1: string;
  line2: string;
  sub?: string;
  size?: number;
  align?: "left" | "center";
  delay?: number;
  width?: number;
}> = ({ tone, line1, line2, sub: subText, size = 96, align = "left", delay = 4, width = 1500 }) => {
  const a = useRise(delay);
  const b = useRise(delay + 5);
  const c = useRise(delay + 11);
  return (
    <div style={{ textAlign: align, maxWidth: width }}>
      <div style={{ fontSize: size, fontWeight: 800, letterSpacing: -2.5, lineHeight: 1.04, color: fg(tone), ...a }}>
        {line1}
      </div>
      <div style={{ fontSize: size, fontWeight: 800, letterSpacing: -2.5, lineHeight: 1.04, color: C.accent, whiteSpace: "nowrap", ...b }}>
        {line2}
      </div>
      {subText && (
        <div
          style={{
            marginTop: 28,
            fontSize: 34,
            lineHeight: 1.35,
            fontWeight: 450,
            color: sub(tone),
            maxWidth: Math.min(width, 1300),
            marginLeft: align === "center" ? "auto" : 0,
            marginRight: align === "center" ? "auto" : 0,
            ...c,
          }}
        >
          {subText}
        </div>
      )}
    </div>
  );
};

export const Initials: React.FC<{ text: string; size?: number; tone?: Tone }> = ({ text, size = 56, tone = "light" }) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: size * 0.28,
      background: tone === "light" ? C.accentSoft : "rgba(242,107,29,0.22)",
      color: C.accent,
      fontWeight: 800,
      fontSize: size * (text.length > 2 ? 0.3 : 0.4),
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      flexShrink: 0,
      fontFamily: FONT,
      letterSpacing: -0.5,
    }}
  >
    {text}
  </div>
);

export const Card: React.FC<{
  tone: Tone;
  delay?: number;
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({ tone, delay = 0, style, children }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - delay, fps, config: { damping: 18, stiffness: 120, mass: 0.7 } });
  return (
    <div
      style={{
        background: tone === "light" ? C.sky2 : C.navy2,
        border: tone === "light" ? "1px solid rgba(11,27,51,0.06)" : `1px solid ${C.navyLine}`,
        borderRadius: 24,
        boxShadow:
          tone === "light" ? "0 18px 40px rgba(11,27,51,0.10)" : "0 18px 50px rgba(0,0,0,0.35)",
        opacity: Math.min(1, s * 1.4),
        transform: `translateY(${(1 - s) * 40}px) scale(${0.96 + 0.04 * s})`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

export const Logo: React.FC<{ tone: Tone; size?: number }> = ({ tone, size = 120 }) => (
  <div style={{ display: "flex", alignItems: "center", gap: size * 0.22 }}>
    <div
      style={{
        width: size,
        height: size,
        borderRadius: size * 0.28,
        background: `linear-gradient(140deg, ${C.accent} 0%, #FF9A4D 100%)`,
        color: C.white,
        fontWeight: 800,
        fontSize: size * 0.6,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        boxShadow: "0 16px 40px rgba(242,107,29,0.35)",
      }}
    >
      {BRAND.initials}
    </div>
    <div style={{ fontSize: size * 0.72, fontWeight: 800, letterSpacing: -2, color: fg(tone) }}>{BRAND.name}</div>
  </div>
);

type Line = { kind: "cmd" | "out" | "accent"; text: string };

// Terminal that types its commands by itself; output lines appear at once.
export const Terminal: React.FC<{
  lines: Line[];
  start?: number;
  charsPerFrame?: number;
  width?: number;
  title?: string;
  tilt?: boolean;
  fontSize?: number;
}> = ({ lines, start = 0, charsPerFrame = 1.6, width = 1000, title = "zsh — clarent", tilt = true, fontSize = 24 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame: f - start, fps, config: { damping: 22, stiffness: 90, mass: 0.9 } });

  // Timeline: each command takes len/charsPerFrame frames, then a 6-frame pause; outputs take 4 frames.
  let t = start + 12;
  const shown = lines.map((l) => {
    const begin = t;
    const dur = l.kind === "cmd" ? Math.ceil(l.text.length / charsPerFrame) + 6 : 4;
    t += dur;
    const elapsed = f - begin;
    if (elapsed < 0) return null;
    if (l.kind === "cmd") {
      const n = Math.min(l.text.length, Math.floor(elapsed * charsPerFrame));
      return { ...l, text: l.text.slice(0, n), typing: n < l.text.length };
    }
    return { ...l, typing: false };
  });
  const lastVisible = shown.reduce((acc, s, i) => (s ? i : acc), -1);
  const caretOn = Math.floor(f / 15) % 2 === 0;

  return (
    <div
      style={{
        width,
        transform: tilt
          ? `perspective(2200px) rotateY(${-16 + 6 * (1 - enter)}deg) rotateX(${7}deg) translateY(${(1 - enter) * 120}px)`
          : `translateY(${(1 - enter) * 80}px)`,
        opacity: enter,
        borderRadius: 22,
        background: "#0A1426",
        boxShadow: "0 40px 90px rgba(0,0,0,0.45), 0 0 0 1px rgba(255,255,255,0.08)",
        overflow: "hidden",
        fontFamily: MONO,
      }}
    >
      <div
        style={{
          height: 48,
          display: "flex",
          alignItems: "center",
          gap: 10,
          padding: "0 20px",
          background: "#111F38",
          borderBottom: "1px solid rgba(255,255,255,0.06)",
        }}
      >
        {["#FF5F57", "#FEBC2E", "#28C840"].map((c) => (
          <div key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c }} />
        ))}
        <div style={{ marginLeft: 16, color: C.muted, fontSize: 18, fontFamily: FONT }}>{title}</div>
      </div>
      <div style={{ padding: "26px 30px", fontSize, lineHeight: 1.6, minHeight: lines.length * fontSize * 1.6 }}>
        {shown.map((s, i) =>
          s ? (
            <div
              key={i}
              style={{
                whiteSpace: "pre",
                color: s.kind === "cmd" ? C.white : s.kind === "accent" ? "#FFB27A" : "#9FB3CF",
              }}
            >
              {s.kind === "cmd" && <span style={{ color: C.green }}>$ </span>}
              {s.text}
              {i === lastVisible && (s.typing || caretOn) && (
                <span style={{ background: C.white, color: C.white, marginLeft: 2 }}>&nbsp;</span>
              )}
            </div>
          ) : null,
        )}
      </div>
    </div>
  );
};

export const Timeline: React.FC<{
  tone: Tone;
  items: { version: string; title: string; date: string; items: string }[];
  start?: number;
}> = ({ tone, items, start = 0 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const grow = interpolate(f, [start, start + 40], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.bezier(0.3, 0.7, 0.2, 1),
  });
  const colW = 520;
  return (
    <div style={{ position: "relative", width: colW * items.length }}>
      <div style={{ position: "absolute", top: 27, left: 28, right: colW - 28, height: 4, background: tone === "light" ? "rgba(11,27,51,0.10)" : C.navyLine, borderRadius: 2 }} />
      <div
        style={{
          position: "absolute",
          top: 27,
          left: 28,
          width: (colW * (items.length - 1)) * grow,
          height: 4,
          background: C.accent,
          borderRadius: 2,
        }}
      />
      <div style={{ display: "flex" }}>
        {items.map((m, i) => {
          const d = start + 6 + i * 12;
          const s = spring({ frame: f - d, fps, config: { damping: 14, stiffness: 140 } });
          return (
            <div key={m.version} style={{ width: colW, paddingRight: 40 }}>
              <div
                style={{
                  width: 58,
                  height: 58,
                  borderRadius: 29,
                  background: C.accent,
                  border: `6px solid ${tone === "light" ? C.sky : C.navy}`,
                  transform: `scale(${s})`,
                  boxSizing: "border-box",
                }}
              />
              <div style={{ opacity: s, transform: `translateY(${(1 - s) * 20}px)` }}>
                <div style={{ marginTop: 26, fontSize: 54, fontWeight: 800, color: fg(tone), letterSpacing: -1.5 }}>
                  {m.version}
                </div>
                <div style={{ fontSize: 32, fontWeight: 700, color: fg(tone), marginTop: 4 }}>{m.title}</div>
                <div style={{ fontSize: 22, fontWeight: 600, color: C.accent, marginTop: 8, textTransform: "uppercase", letterSpacing: 1.5 }}>
                  {m.date}
                </div>
                <div style={{ fontSize: 26, color: sub(tone), marginTop: 14, lineHeight: 1.35 }}>{m.items}</div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
