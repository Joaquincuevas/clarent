import React from "react";
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Card, Headline, Initials, Logo, Scene, Terminal, Timeline } from "./components";
import { C, MONO, fg, sub } from "./theme";
import { BRAND, CLOSE, COMMUNITY, EXAMPLE, HOW, METHODS, PROBLEM, ROADMAP, WHAT } from "./data";

const pad = { padding: "100px 130px" } as const;

const initialsOf = (id: string) =>
  id.includes("-") ? id.split("-").map((p) => p[0]).join("").toUpperCase() : id.slice(0, 2).toUpperCase();

export const ProblemScene: React.FC = () => (
  <Scene tone="dark" watermark>
    <AbsoluteFill style={{ ...pad, justifyContent: "center" }}>
      <Headline tone="dark" line1={PROBLEM.line1} line2={PROBLEM.line2} sub={PROBLEM.sub} size={104} />
    </AbsoluteFill>
  </Scene>
);

export const WhatScene: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 2, fps, config: { damping: 16, stiffness: 120 } });
  return (
    <Scene tone="light" watermark>
      <AbsoluteFill style={{ ...pad, justifyContent: "center" }}>
        <div style={{ transform: `scale(${0.85 + 0.15 * s})`, transformOrigin: "left center", opacity: s, marginBottom: 56 }}>
          <Logo tone="light" size={110} />
        </div>
        <Headline tone="light" line1={WHAT.line1} line2={WHAT.line2} sub={WHAT.sub} size={96} delay={8} />
      </AbsoluteFill>
    </Scene>
  );
};

export const HowScene: React.FC = () => (
  <Scene tone="dark">
    <AbsoluteFill style={{ padding: "110px 0 0 130px" }}>
      <Headline tone="dark" line1={HOW.line1} line2={HOW.line2} sub={HOW.sub} size={84} width={640} />
      <div style={{ display: "flex", flexDirection: "column", gap: 18, marginTop: 48, width: 600 }}>
        {HOW.steps.map((s, i) => (
          <Card key={s.tag} tone="dark" delay={18 + i * 8} style={{ padding: "20px 24px", display: "flex", gap: 20, alignItems: "center" }}>
            <Initials text={s.tag} size={52} tone="dark" />
            <div>
              <div style={{ color: C.white, fontSize: 28, fontWeight: 700 }}>{s.title}</div>
              <div style={{ color: C.muted, fontSize: 22, marginTop: 2 }}>{s.body}</div>
            </div>
          </Card>
        ))}
      </div>
    </AbsoluteFill>
    <AbsoluteFill style={{ left: 820, top: 190 }}>
      <Terminal lines={HOW.terminal} start={6} width={1020} fontSize={23} charsPerFrame={1.8} />
    </AbsoluteFill>
  </Scene>
);

export const MethodsScene: React.FC = () => (
  <Scene tone="light">
    <AbsoluteFill style={{ padding: "80px 110px" }}>
      <Headline tone="light" line1={METHODS.line1} line2={METHODS.line2} size={76} delay={2} />
      <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 22, marginTop: 44 }}>
        {METHODS.items.map((m, i) => (
          <Card key={m.id} tone="light" delay={10 + i * 3} style={{ padding: "22px 24px", height: 172, boxSizing: "border-box" }}>
            <div style={{ display: "flex", gap: 16, alignItems: "center" }}>
              <Initials text={initialsOf(m.id)} size={50} />
              <div style={{ minWidth: 0 }}>
                <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                  <div style={{ fontFamily: MONO, fontSize: 25, fontWeight: 700, color: C.navy }}>{m.id}</div>
                  {m.experimental && (
                    <div style={{ fontSize: 14, fontWeight: 700, color: C.accent, background: C.accentSoft, padding: "3px 9px", borderRadius: 999, textTransform: "uppercase", letterSpacing: 0.8 }}>
                      experimental
                    </div>
                  )}
                </div>
                <div style={{ fontSize: 18, color: C.mutedDark, marginTop: 2, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{m.name}</div>
              </div>
            </div>
            <div style={{ fontSize: 21, lineHeight: 1.3, color: C.navy, marginTop: 16, fontWeight: 500 }}>{m.line}</div>
          </Card>
        ))}
      </div>
    </AbsoluteFill>
  </Scene>
);

export const ExampleScene: React.FC = () => (
  <Scene tone="dark" watermark>
    <AbsoluteFill style={{ padding: "120px 0 0 120px", width: 1000 }}>
      <Headline tone="dark" line1={EXAMPLE.line1} line2={EXAMPLE.line2} size={60} width={840} />
      <Card tone="dark" delay={14} style={{ marginTop: 56, padding: "26px 28px", width: 740 }}>
        <div style={{ color: C.accent, fontSize: 18, fontWeight: 700, letterSpacing: 1.5, textTransform: "uppercase" }}>Input</div>
        <div style={{ color: C.white, fontSize: 27, fontWeight: 600, marginTop: 10, lineHeight: 1.3 }}>{EXAMPLE.questionLabel}</div>
        <div style={{ fontFamily: MONO, color: "#9FB3CF", fontSize: 19, marginTop: 16, whiteSpace: "nowrap" }}>
          <span style={{ color: C.green }}>$ </span>
          {EXAMPLE.question}
        </div>
      </Card>
    </AbsoluteFill>
    <AbsoluteFill style={{ left: 980, top: 150, width: 830 }}>
      <Card tone="dark" delay={24} style={{ padding: "30px 34px", transform: "none" }}>
        <div style={{ color: C.accent, fontSize: 18, fontWeight: 700, letterSpacing: 1.5, textTransform: "uppercase" }}>
          Output · inventive principles
        </div>
        {EXAMPLE.principles.map((p, i) => (
          <Row key={p.n} delay={32 + i * 7} n={p.n} name={p.name} ex={p.ex} />
        ))}
        <div style={{ marginTop: 22, color: C.green, fontSize: 21, display: "flex", gap: 10, alignItems: "center" }}>
          <span>✓</span>
          <span>{EXAMPLE.note}</span>
        </div>
      </Card>
    </AbsoluteFill>
  </Scene>
);

const Row: React.FC<{ delay: number; n: number; name: string; ex: string }> = ({ delay, n, name, ex }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - delay, fps, config: { damping: 200 } });
  return (
    <div
      style={{
        display: "flex",
        gap: 22,
        alignItems: "center",
        padding: "18px 0",
        borderBottom: `1px solid ${C.navyLine}`,
        opacity: s,
        transform: `translateX(${(1 - s) * 30}px)`,
      }}
    >
      <Initials text={String(n)} size={56} tone="dark" />
      <div>
        <div style={{ color: C.white, fontSize: 29, fontWeight: 700 }}>{name}</div>
        <div style={{ color: C.muted, fontSize: 22, marginTop: 4 }}>{ex}</div>
      </div>
    </div>
  );
};

export const RoadmapScene: React.FC = () => (
  <Scene tone="light">
    <AbsoluteFill style={{ padding: "110px 130px" }}>
      <Headline tone="light" line1={ROADMAP.line1} line2={ROADMAP.line2} sub={ROADMAP.sub} size={84} />
      <div style={{ marginTop: 80 }}>
        <Timeline tone="light" items={ROADMAP.milestones} start={16} />
      </div>
    </AbsoluteFill>
  </Scene>
);

export const CommunityScene: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 4, fps, config: { damping: 14, stiffness: 100 } });
  const count = Math.round(COMMUNITY.count * Math.min(1, s));
  return (
    <Scene tone="dark" watermark>
      <AbsoluteFill style={{ ...pad, flexDirection: "row", alignItems: "center", gap: 90 }}>
        <div
          style={{
            fontSize: 420,
            fontWeight: 800,
            color: C.accent,
            letterSpacing: -20,
            lineHeight: 1,
            transform: `scale(${0.8 + 0.2 * s})`,
            opacity: s,
            width: 520,
            textAlign: "center",
          }}
        >
          {count}
        </div>
        <div>
          <Headline tone="dark" line1={COMMUNITY.line1} line2={COMMUNITY.line2} sub={COMMUNITY.sub} size={84} width={1000} delay={8} />
          <div style={{ display: "flex", gap: 18, marginTop: 44 }}>
            {COMMUNITY.labels.map((l, i) => (
              <Card key={l} tone="dark" delay={26 + i * 6} style={{ padding: "14px 26px", borderRadius: 999, display: "flex", alignItems: "center", gap: 12 }}>
                <div style={{ width: 16, height: 16, borderRadius: 8, background: i === 0 ? C.green : "#7057FF" }} />
                <div style={{ color: C.white, fontSize: 28, fontWeight: 700, fontFamily: MONO }}>{l}</div>
              </Card>
            ))}
          </div>
          <div style={{ color: C.muted, fontSize: 24, marginTop: 18, opacity: Math.min(1, Math.max(0, (f - 40) / 12)) }}>
            {COMMUNITY.labelNote}
          </div>
        </div>
      </AbsoluteFill>
    </Scene>
  );
};

export const CloseScene: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - 2, fps, config: { damping: 15, stiffness: 110 } });
  const b = spring({ frame: f - 20, fps, config: { damping: 12, stiffness: 140 } });
  return (
    <Scene tone="light" watermark>
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", textAlign: "center" }}>
        <div style={{ transform: `scale(${0.8 + 0.2 * s})`, opacity: s }}>
          <Logo tone="light" size={130} />
        </div>
        <div style={{ marginTop: 34, fontSize: 30, color: sub("light"), opacity: s }}>{CLOSE.stack}</div>
        <div
          style={{
            marginTop: 70,
            fontSize: 92,
            fontWeight: 800,
            letterSpacing: -2.5,
            color: fg("light"),
            opacity: b,
            transform: `translateY(${(1 - b) * 30}px)`,
          }}
        >
          {BRAND.repo}
        </div>
        <div
          style={{
            marginTop: 50,
            padding: "22px 64px",
            borderRadius: 999,
            background: C.accent,
            color: C.white,
            fontSize: 44,
            fontWeight: 800,
            boxShadow: "0 18px 40px rgba(242,107,29,0.35)",
            transform: `scale(${b})`,
          }}
        >
          {CLOSE.cta} →
        </div>
      </AbsoluteFill>
    </Scene>
  );
};
