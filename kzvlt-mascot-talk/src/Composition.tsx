import React from "react";
import {
  AbsoluteFill,
  interpolate,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { Mascot } from "./Mascot";
import {
  BODY,
  CtaScene,
  HitScene,
  IntroScene,
  PackScene,
  PURPLE,
  RED,
  StepsScene,
  YELLOW,
} from "./Scenes";
import words from "./words.json";

type Word = { text: string; start: number; end: number };

const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const stars = Array.from({ length: 26 }, (_, i) => {
    const x = (i * 397) % width;
    const speed = 0.6 + ((i * 7) % 5) * 0.25;
    const y = (((i * 811) % height) - frame * speed + height * 4) % height;
    const s = 10 + ((i * 13) % 4) * 7;
    const c = i % 3 === 0 ? RED : i % 3 === 1 ? PURPLE : "#fff";
    return { x, y, s, c, r: frame * (i % 2 ? 1.5 : -1.5) };
  });
  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(circle at 50% 62%, #3b0d6b 0%, #1a0533 45%, #07020f 100%)",
      }}
    >
      {/* moving neon grid floor */}
      <AbsoluteFill
        style={{
          top: 1150,
          backgroundImage:
            "linear-gradient(rgba(155,77,255,0.35) 2px, transparent 2px), linear-gradient(90deg, rgba(155,77,255,0.35) 2px, transparent 2px)",
          backgroundSize: "90px 90px",
          backgroundPosition: `0px ${frame * 2}px`,
          transform: "perspective(600px) rotateX(60deg)",
          transformOrigin: "50% 0%",
          opacity: 0.6,
        }}
      />
      {/* rotating red rings behind the mascot */}
      <svg
        width={width}
        height={height}
        style={{ position: "absolute", inset: 0 }}
      >
        {[0, 1].map((k) => (
          <circle
            key={k}
            cx={width / 2}
            cy={1180}
            r={430 + k * 70}
            fill="none"
            stroke={k ? PURPLE : RED}
            strokeWidth={k ? 6 : 12}
            strokeDasharray={k ? "40 30" : "520 160"}
            opacity={0.5}
            transform={`rotate(${frame * (k ? -0.6 : 0.9)} ${width / 2} 1180)`}
          />
        ))}
        {stars.map((st, i) => (
          <path
            key={i}
            d={`M 0 ${-st.s} Q 0 0 ${st.s} 0 Q 0 0 0 ${st.s} Q 0 0 ${-st.s} 0 Q 0 0 0 ${-st.s} Z`}
            fill={st.c}
            opacity={0.7}
            transform={`translate(${st.x} ${st.y}) rotate(${st.r})`}
          />
        ))}
      </svg>
    </AbsoluteFill>
  );
};

// Word-by-word captions, grouped into short pages.
const pages: Word[][] = (() => {
  const out: Word[][] = [];
  let cur: Word[] = [];
  (words as Word[]).forEach((w, i, all) => {
    const prev = all[i - 1];
    if (cur.length && (cur.length >= 3 || w.start - prev.end > 0.28)) {
      out.push(cur);
      cur = [];
    }
    cur.push(w);
  });
  if (cur.length) out.push(cur);
  return out;
})();

const display = (t: string) =>
  t === "kzvlt" ? "KZVLT" : t === "dot" ? "DOT" : t === "com" ? "COM" : t.toUpperCase();

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const idx = pages.findIndex(
    (p, i) =>
      t >= p[0].start - 0.05 &&
      t < (pages[i + 1]?.[0].start ?? p[p.length - 1].end + 0.6) - 0.05,
  );
  if (idx < 0) return null;
  const page = pages[idx];
  const since = t - page[0].start;
  const pop = interpolate(since, [-0.05, 0.08], [0.85, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill
      style={{
        top: 860,
        height: 120,
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <div
        style={{
          display: "flex",
          gap: 22,
          transform: `scale(${pop})`,
          fontFamily: BODY,
          fontWeight: 900,
          fontSize: 76,
          letterSpacing: -1,
        }}
      >
        {page.map((w, i) => {
          const on = t >= w.start - 0.03;
          return (
            <span
              key={i}
              style={{
                color: on ? (t < w.end + 0.1 ? YELLOW : "#fff") : "rgba(255,255,255,0.45)",
                WebkitTextStroke: "12px #120018",
                paintOrder: "stroke fill",
              }}
            >
              {display(w.text)}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const KzvltMascotTalk: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#07020f" }}>
      <Background />
      <Sequence name="Intro" durationInFrames={144}>
        <IntroScene len={144} />
      </Sequence>
      <Sequence name="Pack" from={144} durationInFrames={168}>
        <PackScene len={168} />
      </Sequence>
      <Sequence name="Sekali rip" from={312} durationInFrames={60}>
        <HitScene len={60} />
      </Sequence>
      <Sequence name="Pay Rip Claim" from={372} durationInFrames={276}>
        <StepsScene len={276} />
      </Sequence>
      <Sequence name="CTA" from={648}>
        <CtaScene len={177} />
      </Sequence>
      <Sequence name="Mascot">
        <Mascot scale={0.7} top={975} />
      </Sequence>
      <Sequence name="Captions">
        <Captions />
      </Sequence>
      <Audio src={staticFile("voiceover.mp3")} />
    </AbsoluteFill>
  );
};
