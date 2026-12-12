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
import mouthLevels from "./mouth.json";

// Original artwork is 1302 x 1208. All coordinates below are in that space.
const ART_W = 1302;
const ART_H = 1208;

// Smile corners and the bottom of the curve, measured from the artwork.
const L = { x: 452, y: 503 };
const R = { x: 762, y: 512 };
const C = { x: 613, y: 608 }; // quadratic control point of the closed smile

const levelAt = (f: number) => {
  const a = (mouthLevels as number[])[f] ?? 0;
  const b = (mouthLevels as number[])[f - 1] ?? 0;
  return a * 0.7 + b * 0.3;
};

const Mouth: React.FC<{ open: number }> = ({ open }) => {
  // Corners pinch in a little as the mouth opens, the lower lip drops.
  const pinch = open * 34;
  const l = { x: L.x + pinch, y: L.y + open * 10 };
  const r = { x: R.x - pinch, y: R.y + open * 8 };
  const upper = { x: C.x, y: C.y - open * 18 };
  const lower = { x: C.x, y: C.y + open * 190 };
  const outline = `M ${l.x} ${l.y} Q ${upper.x} ${upper.y} ${r.x} ${r.y} Q ${lower.x} ${lower.y} ${l.x} ${l.y} Z`;
  const smile = `M ${l.x} ${l.y} Q ${upper.x} ${upper.y} ${r.x} ${r.y}`;

  if (open < 0.04) {
    return (
      <path
        d={smile}
        fill="none"
        stroke="#141016"
        strokeWidth={18}
        strokeLinecap="round"
      />
    );
  }

  return (
    <g>
      <defs>
        <clipPath id="mouthClip">
          <path d={outline} />
        </clipPath>
      </defs>
      <path d={outline} fill="#2b0614" />
      <g clipPath="url(#mouthClip)">
        {/* tongue */}
        <ellipse
          cx={C.x + 10}
          cy={C.y + open * 130}
          rx={95}
          ry={60}
          fill="#e5243b"
        />
        <ellipse
          cx={C.x + 10}
          cy={C.y + open * 118}
          rx={70}
          ry={22}
          fill="#ff5b6e"
          opacity={0.6}
        />
        {/* little fangs */}
        <path
          d={`M ${l.x + 40} ${l.y + 22} l 22 0 l -10 ${26 + open * 8} Z`}
          fill="#fff"
          stroke="#141016"
          strokeWidth={4}
        />
        <path
          d={`M ${r.x - 64} ${r.y + 26} l 22 0 l -12 ${26 + open * 8} Z`}
          fill="#fff"
          stroke="#141016"
          strokeWidth={4}
        />
      </g>
      <path
        d={outline}
        fill="none"
        stroke="#141016"
        strokeWidth={17}
        strokeLinejoin="round"
        strokeLinecap="round"
      />
    </g>
  );
};

// Frames where the mascot hops for emphasis (word starts, in frames).
const HOPS = [2, 318, 344, 508, 576, 690];

export const Mascot: React.FC<{ scale: number; top: number }> = ({
  scale,
  top,
}) => {
  const frame = useCurrentFrame();
  const { fps, width } = useVideoConfig();

  const level = levelAt(frame);
  const open = Math.min(1, Math.max(0, (level - 0.12) / 0.75)) ** 0.8;

  const enter = spring({ frame, fps, config: { damping: 11, mass: 0.8 } });

  let hop = 0;
  for (const h of HOPS) {
    if (frame >= h) {
      const s = spring({
        frame: frame - h,
        fps,
        config: { damping: 9, stiffness: 180 },
        durationInFrames: 18,
      });
      hop += Math.sin(s * Math.PI) * 38;
    }
  }

  const sway = Math.sin(frame / 22) * 1.6 + Math.sin(frame / 9) * level * 1.4;
  const breathe = 1 + Math.sin(frame / 14) * 0.012 + level * 0.018;
  const squash = 1 - level * 0.012;

  const w = ART_W * scale;
  const h = ART_H * scale;
  const left = (width - w) / 2;

  return (
    <AbsoluteFill>
      {/* body + face, anchored at the feet */}
      <div
        style={{
          position: "absolute",
          left,
          top: top + (1 - enter) * 500,
          width: w,
          height: h,
          transformOrigin: `${w / 2}px ${1000 * scale}px`,
          transform: `translateY(${-hop}px) rotate(${sway}deg) scale(${squash}, ${breathe})`,
        }}
      >
        <svg
          viewBox={`0 0 ${ART_W} ${ART_H}`}
          width={w}
          height={h}
          style={{ position: "absolute", inset: 0, overflow: "visible" }}
        >
          <ellipse
            cx={640}
            cy={1002}
            rx={300 + hop * 0.6}
            ry={24}
            fill="#000"
            opacity={0.55}
          />
        </svg>
        <Img
          src={staticFile("mascot-body.png")}
          style={{ position: "absolute", left: 0, top: 0, width: w }}
        />
        <svg
          viewBox={`0 0 ${ART_W} ${ART_H}`}
          width={w}
          height={h}
          style={{ position: "absolute", inset: 0, overflow: "visible" }}
        >
          <Mouth open={open} />
          {/* twinkle on the card he is holding */}
          <Twinkle x={232} y={470} frame={frame} delay={0} />
          <Twinkle x={318} y={600} frame={frame} delay={37} />
        </svg>
      </div>
      {/* kollectozam wordmark stays planted */}
      <Img
        src={staticFile("kz-wordmark.png")}
        style={{
          position: "absolute",
          left: left + 38 * scale,
          top: top + 1000 * scale,
          width: 1221 * scale,
          opacity: interpolate(frame, [8, 20], [0, 1], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          }),
          transform: `scale(${interpolate(enter, [0, 1], [0.6, 1])})`,
        }}
      />
    </AbsoluteFill>
  );
};

const Twinkle: React.FC<{
  x: number;
  y: number;
  frame: number;
  delay: number;
}> = ({ x, y, frame, delay }) => {
  const t = ((frame + delay) % 75) / 75;
  const s = Math.max(0, Math.sin(t * Math.PI * 2)) * 34;
  return (
    <path
      d={`M ${x} ${y - s} Q ${x} ${y} ${x + s} ${y} Q ${x} ${y} ${x} ${y + s} Q ${x} ${y} ${x - s} ${y} Q ${x} ${y} ${x} ${y - s} Z`}
      fill="#fff"
      opacity={0.95}
      transform={`rotate(${frame * 2} ${x} ${y})`}
    />
  );
};
