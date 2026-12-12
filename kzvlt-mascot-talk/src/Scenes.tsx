import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont } from "@remotion/fonts";

export const DISPLAY = "Lilita One";
export const BODY = "Poppins";
loadFont({ family: DISPLAY, url: staticFile("fonts/LilitaOne-400.woff2"), weight: "400" });
loadFont({ family: BODY, url: staticFile("fonts/Poppins-700.woff2"), weight: "700" });
loadFont({ family: BODY, url: staticFile("fonts/Poppins-900.woff2"), weight: "900" });

export const PURPLE = "#9b4dff";
export const YELLOW = "#ffc400";
export const RED = "#ff2b3d";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const usePop = (delay = 0, damping = 10) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: { damping } });
};

const useExit = (len: number) => {
  const frame = useCurrentFrame();
  return interpolate(frame, [len - 8, len], [1, 0], clamp);
};

// Panel area sits at the top of the frame, above the mascot.
const Panel: React.FC<{ len: number; children: React.ReactNode }> = ({
  len,
  children,
}) => {
  const out = useExit(len);
  return (
    <AbsoluteFill
      style={{
        height: 760,
        top: 110,
        alignItems: "center",
        justifyContent: "center",
        opacity: out,
        transform: `scale(${0.9 + out * 0.1})`,
      }}
    >
      {children}
    </AbsoluteFill>
  );
};

const Stroke = (c = "#120018", w = 10) => ({
  WebkitTextStroke: `${w}px ${c}`,
  paintOrder: "stroke fill" as const,
});

export const Pill: React.FC<{
  children: React.ReactNode;
  bg: string;
  color?: string;
  size?: number;
}> = ({ children, bg, color = "#120018", size = 54 }) => (
  <div
    style={{
      background: bg,
      color,
      fontFamily: BODY,
      fontWeight: 900,
      fontSize: size,
      padding: "14px 36px",
      borderRadius: 999,
      border: "6px solid #120018",
      boxShadow: "0 10px 0 #120018",
      whiteSpace: "nowrap",
    }}
  >
    {children}
  </div>
);

/* 1. Intro: KZVLT wordmark + DROP 01 */
export const IntroScene: React.FC<{ len: number }> = ({ len }) => {
  const frame = useCurrentFrame();
  const logo = usePop(56, 9);
  const badge = usePop(100, 8);
  const hey = usePop(0, 8);
  return (
    <Panel len={len}>
      <div
        style={{
          position: "absolute",
          top: 80,
          fontFamily: DISPLAY,
          fontSize: 150,
          color: YELLOW,
          transform: `scale(${hey}) rotate(${-6 + Math.sin(frame / 6) * 2}deg)`,
          opacity: interpolate(frame, [50, 60], [1, 0], clamp),
          ...Stroke("#120018", 16),
        }}
      >
        YO!
      </div>
      <Img
        src={staticFile("kzvlt-wordmark.png")}
        style={{
          width: 900,
          transform: `scale(${logo}) rotate(${(1 - logo) * -12}deg)`,
          filter: `drop-shadow(0 0 ${30 + Math.sin(frame / 8) * 12}px ${PURPLE})`,
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: 110,
          transform: `scale(${badge}) rotate(-4deg)`,
        }}
      >
        <Pill bg={YELLOW} size={70}>
          DROP 01
        </Pill>
      </div>
    </Panel>
  );
};

/* 2. The pack: 1 EX/RR + 1 guaranteed hit */
export const PackScene: React.FC<{ len: number }> = ({ len }) => {
  const frame = useCurrentFrame();
  const inP = usePop(0, 12);
  const chip1 = usePop(71, 9);
  const chip2 = usePop(126, 9);
  const tilt = Math.sin(frame / 18) * 6;
  return (
    <Panel len={len}>
      <div
        style={{
          position: "absolute",
          left: 90,
          top: 40,
          transform: `perspective(1200px) rotateY(${tilt + (1 - inP) * 80}deg) translateY(${(1 - inP) * 200}px)`,
        }}
      >
        <Img
          src={staticFile("kzvlt-drop-01-pack.png")}
          style={{
            height: 660,
            borderRadius: 26,
            boxShadow: `0 0 70px ${PURPLE}, 0 0 0 6px #120018`,
          }}
        />
      </div>
      <div
        style={{
          position: "absolute",
          right: 50,
          top: 110,
          display: "flex",
          flexDirection: "column",
          alignItems: "flex-end",
          gap: 34,
        }}
      >
        <div
          style={{
            fontFamily: DISPLAY,
            fontSize: 74,
            color: "#fff",
            lineHeight: 1,
            textAlign: "right",
            opacity: inP,
            ...Stroke("#120018", 12),
          }}
        >
          2-CARD
          <br />
          ORIPA
        </div>
        <div style={{ transform: `scale(${chip1})` }}>
          <Pill bg="#fff" size={52}>
            1 EX / RR
          </Pill>
        </div>
        <div
          style={{
            fontFamily: DISPLAY,
            fontSize: 90,
            color: YELLOW,
            transform: `scale(${chip2})`,
            ...Stroke("#120018", 12),
          }}
        >
          +
        </div>
        <div style={{ transform: `scale(${chip2}) rotate(-3deg)` }}>
          <Pill bg={YELLOW} size={48}>
            1 GUARANTEED HIT
          </Pill>
        </div>
      </div>
    </Panel>
  );
};

/* 3. Sekali rip, confirm hit! */
export const HitScene: React.FC<{ len: number }> = ({ len }) => {
  const frame = useCurrentFrame();
  const a = usePop(6, 7);
  const b = usePop(32, 7);
  const shake = frame >= 32 && frame < 46 ? Math.sin(frame * 3) * 14 : 0;
  return (
    <Panel len={len}>
      <div
        style={{
          transform: `translateX(${shake}px)`,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 10,
        }}
      >
        <div
          style={{
            fontFamily: DISPLAY,
            fontSize: 140,
            color: "#fff",
            transform: `scale(${interpolate(a, [0, 1], [3, 1])}) rotate(-5deg)`,
            opacity: a,
            ...Stroke("#120018", 18),
          }}
        >
          SEKALI RIP,
        </div>
        <div
          style={{
            fontFamily: DISPLAY,
            fontSize: 150,
            color: YELLOW,
            transform: `scale(${interpolate(b, [0, 1], [3, 1])}) rotate(-5deg)`,
            opacity: b,
            textShadow: `0 0 60px ${RED}`,
            ...Stroke("#120018", 18),
          }}
        >
          CONFIRM HIT!
        </div>
      </div>
    </Panel>
  );
};

/* 4. Pay. Rip. Claim. */
const Step: React.FC<{
  n: string;
  title: string;
  sub: string;
  at: number;
  color: string;
}> = ({ n, title, sub, at, color }) => {
  const frame = useCurrentFrame();
  const p = usePop(at, 9);
  const active = frame >= at;
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 28,
        width: 900,
        padding: "14px 30px",
        borderRadius: 34,
        background: active ? "rgba(30,6,50,0.92)" : "rgba(30,6,50,0.4)",
        border: `6px solid ${active ? color : "#3a1d55"}`,
        boxShadow: active ? `0 0 40px ${color}` : "none",
        transform: `translateX(${(1 - p) * -1100}px)`,
      }}
    >
      <div
        style={{
          width: 96,
          height: 96,
          borderRadius: 999,
          background: color,
          border: "6px solid #120018",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily: DISPLAY,
          fontSize: 60,
          color: "#120018",
          flexShrink: 0,
        }}
      >
        {n}
      </div>
      <div>
        <div
          style={{
            fontFamily: DISPLAY,
            fontSize: 70,
            color: "#fff",
            lineHeight: 1,
          }}
        >
          {title}
        </div>
        <div
          style={{
            fontFamily: BODY,
            fontWeight: 700,
            fontSize: 32,
            color: "#d9c6ff",
            marginTop: 6,
          }}
        >
          {sub}
        </div>
      </div>
    </div>
  );
};

export const StepsScene: React.FC<{ len: number }> = ({ len }) => {
  const head = usePop(0, 10);
  return (
    <Panel len={len}>
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 20,
        }}
      >
        <div
          style={{
            fontFamily: DISPLAY,
            fontSize: 84,
            color: YELLOW,
            transform: `scale(${head}) rotate(-3deg)`,
            ...Stroke("#120018", 12),
          }}
        >
          IT&apos;S EASY
        </div>
        <Step
          n="1"
          title="PAY"
          sub="Bank transfer, instant unlock"
          at={36}
          color={YELLOW}
        />
        <Step
          n="2"
          title="RIP"
          sub="Swipe your digital pack open"
          at={136}
          color={RED}
        />
        <Step
          n="3"
          title="CLAIM"
          sub="Take home both real cards"
          at={203}
          color={PURPLE}
        />
      </div>
    </Panel>
  );
};

/* 5. CTA */
export const CtaScene: React.FC<{ len: number }> = ({ len }) => {
  const frame = useCurrentFrame();
  const a = usePop(0, 9);
  const b = usePop(66, 8);
  const pulse = 1 + Math.max(0, Math.sin(frame / 5)) * 0.05;
  return (
    <Panel len={len + 30}>
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 40,
        }}
      >
        <div style={{ transform: `scale(${a}) rotate(-4deg)` }}>
          <Pill bg={RED} color="#fff" size={64}>
            LIMITED PACKS!
          </Pill>
        </div>
        <Img
          src={staticFile("kzvlt-drop-01-pack.png")}
          style={{
            height: 330,
            borderRadius: 16,
            transform: `scale(${a}) rotate(${Math.sin(frame / 10) * 5}deg)`,
            boxShadow: `0 0 50px ${PURPLE}, 0 0 0 5px #120018`,
          }}
        />
        <div
          style={{
            transform: `scale(${b * pulse})`,
            background: YELLOW,
            border: "8px solid #120018",
            borderRadius: 40,
            padding: "18px 56px",
            boxShadow: `0 12px 0 #120018, 0 0 60px ${YELLOW}`,
            fontFamily: DISPLAY,
            fontSize: 110,
            color: "#120018",
          }}
        >
          kzvlt.com
        </div>
      </div>
    </Panel>
  );
};
