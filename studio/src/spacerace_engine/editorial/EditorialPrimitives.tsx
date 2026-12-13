import React from 'react';
import { AbsoluteFill } from 'remotion';
import '@fontsource/oswald/600.css';
import '@fontsource/oswald/700.css';
import '@fontsource/barlow-condensed/500.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/barlow-condensed/700.css';
import '@fontsource/jetbrains-mono/500.css';
import '@fontsource/jetbrains-mono/700.css';
import '@fontsource/space-grotesk/500.css';
import '@fontsource/space-grotesk/700.css';

// Exact 1080p pixel-sampled palette from our 22-video @TheSpaceRaceYT Bible & 15 lossless master stills
export const EDITORIAL_COLORS = {
  navyBase: '#041226',
  navyDeep: '#020916',
  navyGrid: 'rgba(98, 146, 214, 0.16)',
  purpleBase: '#6E2CF2',
  purpleGround: '#4A1BA8',
  purpleGrid: 'rgba(255, 255, 255, 0.14)',
  charcoalBase: '#4D4D4D',
  charcoalDark: '#262626',
  charcoalGrid: 'rgba(255, 255, 255, 0.10)',
  paperBase: '#E6E2D8',
  paperEdge: '#D2CCC0',
  paperInk: '#171717',
  acidYellow: '#EFEA1C',
  warmYellow: '#F5E027',
  hotPink: '#F0164A',
  crimson: '#D92044',
  limePass: '#E8F538',
  cyanTech: '#2AC7FF',
  amberSun: '#FF9A1F',
  pureWhite: '#FFFFFF',
  mutedText: 'rgba(220, 232, 248, 0.56)',
} as const;

export const FONTS = {
  display: "'Oswald', 'Barlow Condensed', sans-serif",
  condensed: "'Barlow Condensed', 'Oswald', sans-serif",
  mono: "'JetBrains Mono', monospace",
  sans: "'Space Grotesk', sans-serif",
} as const;

// Deterministic starfield generator (zero Math.random flicker across frames)
export const EDITORIAL_STARS = Array.from({ length: 160 }).map((_, i) => {
  const s1 = Math.sin(i * 127.1 + 31.7) * 43758.5453;
  const s2 = Math.sin(i * 269.5 + 17.3) * 28419.1234;
  const s3 = Math.sin(i * 419.2 + 53.1) * 19283.7711;
  const fx = s1 - Math.floor(s1);
  const fy = s2 - Math.floor(s2);
  const fr = s3 - Math.floor(s3);
  return {
    x: fx * 1920,
    y: fy * 1080,
    r: 0.6 + fr * 1.4,
    op: 0.18 + fr * 0.62,
  };
});

export const StarfieldSVG: React.FC<{ opacity?: number }> = ({ opacity = 1 }) => (
  <svg
    width={1920}
    height={1080}
    style={{ position: 'absolute', inset: 0, pointerEvents: 'none', opacity }}
  >
    {EDITORIAL_STARS.map((s, idx) => (
      <circle key={idx} cx={s.x} cy={s.y} r={s.r} fill="#DCEBFF" opacity={s.op} />
    ))}
  </svg>
);

export const NavyBlueprintCanvas: React.FC<{
  gridSize?: number;
  vignette?: number;
  stars?: boolean;
  children?: React.ReactNode;
}> = ({ gridSize = 80, vignette = 0.72, stars = false, children }) => (
  <AbsoluteFill
    style={{
      backgroundColor: EDITORIAL_COLORS.navyBase,
      backgroundImage: `
        linear-gradient(to right, ${EDITORIAL_COLORS.navyGrid} 1px, transparent 1px),
        linear-gradient(to bottom, ${EDITORIAL_COLORS.navyGrid} 1px, transparent 1px)
      `,
      backgroundSize: `${gridSize}px ${gridSize}px`,
      overflow: 'hidden',
    }}
  >
    {stars && <StarfieldSVG opacity={0.65} />}
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 50% 50%, rgba(4,18,38,0) 42%, rgba(1,4,10,${vignette}) 100%)`,
        pointerEvents: 'none',
      }}
    />
    {children}
  </AbsoluteFill>
);

export const PurplePhysicsCanvas: React.FC<{
  gridSize?: number;
  gridOffsetY?: number;
  groundHeight?: number;
  children?: React.ReactNode;
}> = ({ gridSize = 80, gridOffsetY = 24, groundHeight = 96, children }) => (
  <AbsoluteFill
    style={{
      backgroundColor: EDITORIAL_COLORS.purpleBase,
      backgroundImage: `
        linear-gradient(to right, ${EDITORIAL_COLORS.purpleGrid} 1px, transparent 1px),
        linear-gradient(to bottom, ${EDITORIAL_COLORS.purpleGrid} 1px, transparent 1px)
      `,
      backgroundSize: `${gridSize}px ${gridSize}px`,
      backgroundPosition: `0px ${gridOffsetY}px`,
      overflow: 'hidden',
    }}
  >
    {groundHeight > 0 && (
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 0,
          height: groundHeight,
          backgroundColor: EDITORIAL_COLORS.purpleGround,
          borderTop: '3px solid rgba(255,255,255,0.88)',
        }}
      />
    )}
    {children}
  </AbsoluteFill>
);

export const CharcoalScaleCanvas: React.FC<{
  gridSize?: number;
  children?: React.ReactNode;
}> = ({ gridSize = 72, children }) => (
  <AbsoluteFill
    style={{
      backgroundColor: EDITORIAL_COLORS.charcoalBase,
      backgroundImage: `
        linear-gradient(to right, ${EDITORIAL_COLORS.charcoalGrid} 1px, transparent 1px),
        linear-gradient(to bottom, ${EDITORIAL_COLORS.charcoalGrid} 1px, transparent 1px)
      `,
      backgroundSize: `${gridSize}px ${gridSize}px`,
      overflow: 'hidden',
    }}
  >
    <AbsoluteFill
      style={{
        background: 'radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 48%, rgba(0,0,0,0.45) 100%)',
        pointerEvents: 'none',
      }}
    />
    {children}
  </AbsoluteFill>
);

export const VintagePaperCanvas: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill
    style={{
      backgroundColor: EDITORIAL_COLORS.paperBase,
      backgroundImage: `
        radial-gradient(circle at 20% 25%, rgba(120,105,82,0.06) 0%, transparent 45%),
        radial-gradient(circle at 80% 75%, rgba(95,82,62,0.08) 0%, transparent 50%),
        repeating-linear-gradient(0deg, rgba(0,0,0,0.014) 0px, rgba(0,0,0,0.014) 1px, transparent 1px, transparent 4px)
      `,
      overflow: 'hidden',
    }}
  >
    {/* Authentic 1851/1930 double-line archival border with corner circle ornaments */}
    <svg
      width={1920}
      height={1080}
      style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}
    >
      <rect x={44} y={40} width={1832} height={1000} fill="none" stroke="#22201C" strokeWidth={2.5} />
      <rect x={56} y={52} width={1808} height={976} fill="none" stroke="#22201C" strokeWidth={1.2} />
      {[
        [56, 52],
        [1864, 52],
        [56, 1028],
        [1864, 1028],
      ].map(([cx, cy], i) => (
        <g key={i}>
          <circle cx={cx} cy={cy} r={14} fill={EDITORIAL_COLORS.paperBase} stroke="#22201C" strokeWidth={2} />
          <circle cx={cx} cy={cy} r={5} fill="#22201C" />
        </g>
      ))}
    </svg>
    <AbsoluteFill
      style={{
        background: 'radial-gradient(ellipse at 50% 50%, transparent 58%, rgba(62,48,28,0.22) 100%)',
        pointerEvents: 'none',
      }}
    />
    {children}
  </AbsoluteFill>
);

/**
 * Signature 3-Tier Lower-Third Lockup (Exact match to #14 Roman 2026 & #15 Rockets 2026):
 * Tier 1: White kicker pill with crisp black condensed caps
 * Tier 2: Neon-yellow (#EFEA1C) left-to-right wipe bar with heavy black condensed headline
 * Tier 3: Clean light-yellow / white uppercase sub-caption
 */
export const ThreeTierLowerThird: React.FC<{
  kicker: string;
  headline: string;
  subcaption: string;
  wipeProgress?: number; // 0..1
  left?: number;
  bottom?: number;
}> = ({ kicker, headline, subcaption, wipeProgress = 1, left = 96, bottom = 92 }) => {
  const p = Math.max(0, Math.min(1, wipeProgress));
  return (
    <div
      style={{
        position: 'absolute',
        left,
        bottom,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'flex-start',
        gap: 6,
      }}
    >
      <div
        style={{
          backgroundColor: '#FFFFFF',
          color: '#0A101E',
          fontFamily: FONTS.mono,
          fontWeight: 700,
          fontSize: 18,
          letterSpacing: '0.1em',
          padding: '4px 12px',
          textTransform: 'uppercase',
          opacity: Math.min(1, p * 2.2),
        }}
      >
        {kicker}
      </div>
      <div
        style={{
          position: 'relative',
          overflow: 'hidden',
          clipPath: `inset(0 ${(1 - p) * 100}% 0 0)`,
        }}
      >
        <div
          style={{
            backgroundColor: EDITORIAL_COLORS.acidYellow,
            color: '#070A10',
            fontFamily: FONTS.display,
            fontWeight: 700,
            fontSize: 54,
            lineHeight: 1.04,
            letterSpacing: '0.02em',
            padding: '8px 20px 10px 18px',
            textTransform: 'uppercase',
          }}
        >
          {headline}
        </div>
      </div>
      <div
        style={{
          color: '#F6F4C8',
          fontFamily: FONTS.condensed,
          fontWeight: 600,
          fontSize: 25,
          letterSpacing: '0.09em',
          textTransform: 'uppercase',
          textShadow: '0 2px 10px rgba(0,0,0,0.85)',
          opacity: Math.max(0, (p - 0.35) / 0.65),
        }}
      >
        {subcaption}
      </div>
    </div>
  );
};

/**
 * Dual-Block Red/White Alert Badge (Exact match to #18 SpaceX Impossible & #21 33 Engines)
 */
export const DualBlockBadge: React.FC<{
  topText: string;
  bottomText: string;
  accent?: string;
  style?: React.CSSProperties;
}> = ({ topText, bottomText, accent = '#9E0E2E', style }) => (
  <div
    style={{
      display: 'inline-flex',
      flexDirection: 'column',
      alignItems: 'stretch',
      border: '1.5px solid rgba(255,255,255,0.55)',
      boxShadow: '0 8px 24px rgba(0,0,0,0.55)',
      ...style,
    }}
  >
    <div
      style={{
        backgroundColor: accent,
        color: '#FFFFFF',
        fontFamily: FONTS.display,
        fontWeight: 700,
        fontSize: 34,
        lineHeight: 1.04,
        letterSpacing: '0.04em',
        padding: '9px 18px',
        textTransform: 'uppercase',
      }}
    >
      {topText}
    </div>
    <div
      style={{
        backgroundColor: '#FFFFFF',
        color: '#090E1A',
        fontFamily: FONTS.mono,
        fontWeight: 700,
        fontSize: 18,
        letterSpacing: '0.08em',
        padding: '6px 18px',
        textTransform: 'uppercase',
      }}
    >
      {bottomText}
    </div>
  </div>
);

/**
 * Signature White-Bordered Picture-in-Picture Frame (crisp flat 8px pure white border, matching still 03)
 */
export const WhiteBorderedPiP: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  label?: string;
  children: React.ReactNode;
}> = ({ x, y, w, h, label, children }) => (
  <div
    style={{
      position: 'absolute',
      left: x,
      top: y,
      width: w,
      height: h,
      border: '8px solid #FFFFFF',
      backgroundColor: '#0A0D14',
      overflow: 'hidden',
    }}
  >
    {children}
    {label && (
      <div
        style={{
          position: 'absolute',
          left: 14,
          bottom: 14,
          backgroundColor: 'rgba(4,12,24,0.92)',
          border: '1.5px solid rgba(255,255,255,0.38)',
          color: '#FFFFFF',
          fontFamily: FONTS.mono,
          fontWeight: 700,
          fontSize: 23,
          letterSpacing: '0.09em',
          padding: '7px 16px',
          textTransform: 'uppercase',
        }}
      >
        {label}
      </div>
    )}
  </div>
);
