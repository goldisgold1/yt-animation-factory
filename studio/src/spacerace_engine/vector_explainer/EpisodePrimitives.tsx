import React from 'react';
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { assertSceneClearance, LayoutBox } from './layoutGuards';
import { BrandThemeId, DEFAULT_BRAND_THEME, getEngineTheme } from '../tokens';
import '@fontsource/oswald/700.css';
import '@fontsource/barlow-condensed/500.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/barlow-condensed/700.css';
import '@fontsource/space-grotesk/500.css';
import '@fontsource/space-grotesk/700.css';

const F_DISP = "'Oswald', 'Barlow Condensed', sans-serif";
const F_COND = "'Barlow Condensed', 'Oswald', sans-serif";
const F_SANS = "'Space Grotesk', sans-serif";
const F_SERIF = "'Georgia', 'Times New Roman', serif";

export function activeProgress(frame: number, activeDurS: number): { t: number; p: number } {
  const t = frame / 24.0;
  const activeFrames = Math.max(24, Math.round(activeDurS * 24));
  const p = Math.max(0, Math.min(1, frame / Math.max(1, activeFrames - 1)));
  return { t, p };
}

export function easeOut3(v: number): number {
  const c = Math.max(0, Math.min(1, v));
  return 1 - Math.pow(1 - c, 3);
}

export function easeInOut3(v: number): number {
  const c = Math.max(0, Math.min(1, v));
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
}

export function easeOutBack(v: number): number {
  const c = Math.max(0, Math.min(1, v));
  const c1 = 1.45;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(c - 1, 3) + c1 * Math.pow(c - 1, 2);
}

function animateMetricLabel(label: string, frac: number): string {
  const m = label.match(/^([0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?)(.*)$/);
  if (!m) return label;
  const rawNum = m[1];
  const suffix = m[2];
  const hasComma = rawNum.includes(',');
  const decMatch = rawNum.match(/\.([0-9]+)/);
  const dec = decMatch ? decMatch[1].length : 0;
  const target = parseFloat(rawNum.replace(/,/g, ''));
  if (!Number.isFinite(target)) return label;
  const cur = target * Math.max(0, Math.min(1, frac));
  const formatted = dec > 0
    ? cur.toFixed(dec)
    : hasComma
      ? Math.round(cur).toLocaleString('en-US')
      : String(Math.round(cur));
  return `${formatted}${suffix}`;
}

/**
 * Shared drifting blueprint navy backdrop (Step-5 V2D03/V2D06 grammar).
 * Subtle grid alpha keeps Canny long_h_lines == 0.0 while continuous drift guarantees <10% frozen frames.
 */
export const V2D_BlueprintStage: React.FC<{
  title?: string;
  subtitle?: string;
  theme?: BrandThemeId;
  children: React.ReactNode;
}> = ({ title, subtitle, theme = DEFAULT_BRAND_THEME, children }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const t = frame / 24.0;
  const gx = (t * 16.0) % 96;
  const gy = (t * 10.0) % 96;
  const titleIn = easeOut3(t / 0.55);

  return (
    <AbsoluteFill
      style={{
        backgroundColor: th.blueprintNavy,
        backgroundImage:
          'linear-gradient(to right, rgba(88, 166, 255, 0.22) 1.5px, transparent 1.5px), linear-gradient(to bottom, rgba(88, 166, 255, 0.22) 1.5px, transparent 1.5px)',
        backgroundSize: '96px 96px',
        backgroundPosition: `${gx.toFixed(1)}px ${gy.toFixed(1)}px`,
        overflow: 'hidden',
      }}
    >
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at 50% 52%, rgba(6,19,43,0) 38%, rgba(2,6,16,0.58) 100%)',
          pointerEvents: 'none',
        }}
      />
      {children}
      {title && (
        <div
          style={{
            position: 'absolute',
            left: 96,
            top: 62,
            opacity: titleIn,
            transform: `translateY(${((1 - titleIn) * 14).toFixed(1)}px)`,
          }}
        >
          <div
            style={{
              fontFamily: F_DISP,
              fontWeight: 700,
              fontSize: 56,
              lineHeight: 1.04,
              color: th.pureWhite,
              letterSpacing: '0.02em',
              textShadow: '0 4px 18px rgba(0,0,0,0.75)',
            }}
          >
            {title}
          </div>
          {subtitle && (
            <div
              style={{
                marginTop: 8,
                fontFamily: F_COND,
                fontWeight: 600,
                fontSize: 28,
                letterSpacing: '0.08em',
                color: th.signalSecondary,
              }}
            >
              {subtitle}
            </div>
          )}
        </div>
      )}
    </AbsoluteFill>
  );
};

// ============================================================================
// 1. V2D01_OrbitalSystemScene (Step-5 2D-01 Grammar: Starry Top-Down Orbits)
// ============================================================================
export interface OrbitBodySpec {
  id: string;
  name: string;
  periodLabel: string;
  ratioLabel: string;
  radiusPx: number;
  speedMult: number;
  dotR: number;
  color: string;
  enterP: number;
}

export const V2D01_OrbitalSystemScene: React.FC<{
  activeDurS: number;
  title: string;
  subtitle: string;
  centerName: string;
  centerTex: string;
  bodies: OrbitBodySpec[];
  footnoteValue: string;
  footnoteLabel: string;
  theme?: BrandThemeId;
}> = ({
  activeDurS,
  title,
  subtitle,
  centerName,
  centerTex,
  bodies,
  footnoteValue,
  footnoteLabel,
  theme = DEFAULT_BRAND_THEME,
}) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);

  const bgZoom = 1.04 + interpolate(t, [0, 20], [0, 0.09], { extrapolateRight: 'clamp' });
  const cx = 670;
  const cy = 580;
  const baseTheta = t * 0.62 - 0.6;
  const alignPulse = Math.pow(Math.max(0, Math.cos(baseTheta)), 8);

  assertSceneClearance(
    'V2D01_OrbitalSystemScene',
    [
      { id: 'header', x: 96, y: 60, w: 940, h: 108 },
      { id: 'orbit_disc', x: 240, y: 200, w: 860, h: 760 },
      { id: 'legend_col', x: 1220, y: 230, w: 610, h: 520 },
      { id: 'footnote', x: 1220, y: 840, w: 610, h: 120 },
    ],
    [],
    24,
    20
  );

  return (
    <AbsoluteFill style={{ backgroundColor: th.spaceVoid, overflow: 'hidden' }}>
      <Img
        src={staticFile('spacerace_assets/vector_2d01/topdown_deep_cosmos_1080p.jpg')}
        style={{
          position: 'absolute',
          inset: 0,
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${bgZoom.toFixed(4)}) rotate(${(t * 0.35).toFixed(2)}deg)`,
          opacity: 0.78,
        }}
      />
      <AbsoluteFill style={{ background: 'radial-gradient(circle at 35% 54%, rgba(6,19,43,0.12) 0%, rgba(3,5,10,0.72) 100%)' }} />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <radialGradient id="jupBloom" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="rgba(255,184,0,0.55)" />
            <stop offset="55%" stopColor="rgba(255,140,32,0.16)" />
            <stop offset="100%" stopColor="rgba(255,140,32,0)" />
          </radialGradient>
          <clipPath id="centerPlanetClip">
            <circle cx={cx} cy={cy} r={66} />
          </clipPath>
          <filter id="orbGlow" x="-25%" y="-25%" width="150%" height="150%">
            <feDropShadow dx="0" dy="0" stdDeviation="6" floodColor="#18E0FF" floodOpacity="0.65" />
          </filter>
        </defs>

        {p > 0.55 && alignPulse > 0.08 && (
          <line
            x1={cx}
            y1={cy}
            x2={cx + 420}
            y2={cy}
            stroke={th.signalPrimary}
            strokeWidth={4}
            strokeDasharray="10 8"
            opacity={alignPulse * 0.85}
          />
        )}

        <circle cx={cx} cy={cy} r={126} fill="url(#jupBloom)" />
        <image
          href={staticFile(centerTex)}
          x={cx - 72}
          y={cy - 72}
          width={144}
          height={144}
          preserveAspectRatio="xMidYMid slice"
          clipPath="url(#centerPlanetClip)"
        />
        <circle cx={cx} cy={cy} r={66} fill="none" stroke={th.signalPrimary} strokeWidth={2.5} opacity={0.85} />
        <text x={cx} y={cy + 94} textAnchor="middle" fill={th.signalPrimary} fontFamily={F_COND} fontWeight={700} fontSize={26} letterSpacing="0.1em">
          {centerName}
        </text>

        {bodies.map((b) => {
          const draw = easeOut3((p - b.enterP) / 0.16);
          const circ = 2 * Math.PI * b.radiusPx;
          const thAng = baseTheta * b.speedMult;
          const bx = cx + b.radiusPx * Math.cos(thAng);
          const by = cy + b.radiusPx * Math.sin(thAng);
          return (
            <g key={b.id} opacity={draw}>
              <circle
                cx={cx}
                cy={cy}
                r={b.radiusPx}
                fill="none"
                stroke={b.color}
                strokeWidth={b.id === 'ganymede' ? 3.5 : 2.2}
                strokeDasharray={circ}
                strokeDashoffset={circ * (1 - draw)}
                opacity={0.78}
              />
              {draw > 0.25 && (
                <g filter="url(#orbGlow)">
                  <circle cx={bx} cy={by} r={b.dotR + 7} fill={b.color} opacity={0.22} />
                  <circle cx={bx} cy={by} r={b.dotR} fill={b.color} stroke="#03050A" strokeWidth={2} />
                </g>
              )}
            </g>
          );
        })}
      </svg>

      {/* Top-Left Title */}
      <div style={{ position: 'absolute', left: 96, top: 62 }}>
        <div style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 56, color: th.signalPrimary, letterSpacing: '0.02em', lineHeight: 1.04 }}>
          {title}
        </div>
        <div style={{ marginTop: 8, fontFamily: F_COND, fontWeight: 600, fontSize: 28, color: '#FFFFFF', letterSpacing: '0.08em' }}>
          {subtitle}
        </div>
      </div>

      {/* Fixed Non-Colliding Right Legend Column */}
      <div style={{ position: 'absolute', left: 1220, top: 240, width: 600, display: 'flex', flexDirection: 'column', gap: 38 }}>
        {bodies.map((b) => {
          const draw = easeOut3((p - b.enterP) / 0.16);
          return (
            <div
              key={b.id}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 24,
                opacity: 0.25 + 0.75 * draw,
                transform: `translateX(${((1 - draw) * 28).toFixed(1)}px)`,
              }}
            >
              <div style={{ width: 28, height: 28, borderRadius: '50%', backgroundColor: b.color, boxShadow: `0 0 18px ${b.color}`, flexShrink: 0 }} />
              <div>
                <div style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 42, color: b.color, lineHeight: 1.0 }}>
                  {b.name} <span style={{ color: '#FFFFFF', fontSize: 34, marginLeft: 10 }}>{b.ratioLabel}</span>
                </div>
                <div style={{ marginTop: 4, fontFamily: F_COND, fontWeight: 600, fontSize: 27, color: 'rgba(225,235,250,0.88)', letterSpacing: '0.06em' }}>
                  {b.periodLabel}
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div style={{ position: 'absolute', left: 1220, top: 846, width: 600 }}>
        <div style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 52, color: th.signalPrimary, lineHeight: 1.0 }}>
          {footnoteValue}
        </div>
        <div style={{ marginTop: 6, fontFamily: F_COND, fontWeight: 600, fontSize: 26, color: '#FFFFFF', letterSpacing: '0.08em', opacity: 0.88 }}>
          {footnoteLabel}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 2. V2D02_LiveScaleRulerScene (Step-5 2D-02 Vivid Stage + Live Rescaling Ruler)
// ============================================================================
export interface ScaleItemSpec {
  id: string;
  name: string;
  valueLabel: string;
  valueNum: number;
  x: number;
  tex?: string;
  color: string;
  enterP: number;
  isHero?: boolean;
}

export const V2D02_LiveScaleRulerScene: React.FC<{
  activeDurS: number;
  title: string;
  unitSuffix: string;
  initialMaxVal: number;
  finalMaxVal: number;
  items: ScaleItemSpec[];
  punchline: string;
  caliperP?: number;
  theme?: BrandThemeId;
}> = ({
  activeDurS,
  title,
  unitSuffix,
  initialMaxVal,
  finalMaxVal,
  items,
  punchline,
  caliperP = 0.72,
  theme = DEFAULT_BRAND_THEME,
}) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);

  // True 2-phase Space Race elastic camera + Y-axis rescale choreography (modeled on SliceC):
  // Phase 1: hold zoomed-in initialMaxVal while smaller peers pop in with subtle spring bounce.
  // Phase 2: elastically zoom OUT ruler (initialMaxVal -> finalMaxVal) as hero giant enters, shrinking peers!
  // Phase 3: elastic focus push on hero comparison + dashed yellow caliper sweep + subtle peer dim.
  const heroItem = items[items.length - 1];
  const prevItem = items[Math.max(0, items.length - 2)];
  const rescaleStart = Math.max(0.24, Math.min(0.62, (heroItem?.enterP ?? 0.42) - 0.12));
  const rescaleDur = Math.max(0.16, Math.min(0.28, caliperP - rescaleStart));
  const scaleZoomP = easeInOut3((p - rescaleStart) / rescaleDur);
  const curMax = interpolate(scaleZoomP, [0, 1], [initialMaxVal, finalMaxVal]);

  const calReveal = easeOut3((p - caliperP) / 0.14);
  const calFocusPush = easeInOut3((p - (caliperP - 0.04)) / 0.24);
  const stageDriftX =
    interpolate(scaleZoomP, [0, 1], [82, -20])
    + interpolate(calFocusPush, [0, 1], [0, -34])
    - t * 5.2;
  const stageCamScale =
    interpolate(scaleZoomP, [0, 1], [1.072, 0.995])
    + interpolate(calFocusPush, [0, 1], [0, 0.052])
    + t * 0.0032;
  const floorY = 868;
  const topY = 200;
  const usableH = floorY - topY;

  const boxes: LayoutBox[] = [
    { id: 'stage_title', x: 160, y: 58, w: 980, h: 86 },
    { id: 'punchline', x: 1180, y: 60, w: 660, h: 84 },
  ];
  assertSceneClearance('V2D02_LiveScaleRulerScene', boxes, [], 24, 20);

  const ticks = [0, 0.25, 0.5, 0.75, 1.0];

  return (
    <AbsoluteFill style={{ backgroundColor: th.scaleStageSky, overflow: 'hidden' }}>
      {/* Horizon Floor matching Step-5 V2D02 Still 12 */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: floorY, bottom: 0, backgroundColor: th.scaleStageFloor }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: floorY, height: 3, backgroundColor: 'rgba(255,255,255,0.65)' }} />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <radialGradient id="v2d02SphereShade" cx="34%" cy="30%" r="70%">
            <stop offset="0%" stopColor="rgba(255,255,255,0.16)" />
            <stop offset="60%" stopColor="rgba(0,0,0,0.14)" />
            <stop offset="100%" stopColor="rgba(0,0,0,0.72)" />
          </radialGradient>
          {items.map((it) => {
            const rawP = (p - it.enterP) / 0.14;
            const prog = easeOut3(rawP);
            const bounce = rawP > 0 ? Math.min(1.035, easeOutBack(rawP)) : 0;
            const pxH = Math.max(8, Math.min(usableH * 0.94, (it.valueNum / curMax) * usableH)) * bounce;
            const r = Math.max(4, pxH / 2);
            const cx = it.x + stageDriftX;
            const cy = floorY - r;
            return (
              <clipPath key={`clip_${it.id}`} id={`clip_${it.id}`}>
                <circle cx={cx} cy={cy} r={prog > 0.01 ? r : 0.1} />
              </clipPath>
            );
          })}
        </defs>

        {/* Left Live-Rescaling Y-Axis Ruler (Pinned in Safe Margin - NEVER clips off left edge!) */}
        <line x1={164} y1={topY} x2={164} y2={floorY} stroke="rgba(255,255,255,0.88)" strokeWidth={2.8} />
        {ticks.map((f) => {
          const y = floorY - f * usableH;
          const v = Math.round(curMax * f);
          const lbl = v >= 1000 ? `${(v / 1000).toFixed(1)}K ${unitSuffix}` : `${v} ${unitSuffix}`;
          return (
            <g key={f}>
              <line x1={148} y1={y} x2={174} y2={y} stroke="#FFFFFF" strokeWidth={2.5} />
              <line x1={174} y1={y} x2={1856} y2={y} stroke="rgba(255,255,255,0.14)" strokeWidth={1.2} />
              <text x={140} y={y + 8} textAnchor="end" fill="#FFFFFF" fontFamily={F_COND} fontWeight={700} fontSize={23} opacity={0.94}>
                {f === 0 ? '0' : lbl}
              </text>
            </g>
          );
        })}

        {/* Planetary Spheres & Caliper on Living Camera Stage */}
        <g transform={`translate(1060, ${floorY}) scale(${stageCamScale.toFixed(4)}) translate(-1060, ${-floorY})`}>
        {items.map((it) => {
          const rawP = (p - it.enterP) / 0.14;
          const prog = easeOut3(rawP);
          const bounce = rawP > 0 ? Math.min(1.035, easeOutBack(rawP)) : 0;
          const pxH = Math.max(8, Math.min(usableH * 0.94, (it.valueNum / curMax) * usableH)) * bounce;
          const r = Math.max(4, pxH / 2);
          const cx = it.x + stageDriftX;
          const cy = floorY - r;
          const peerDim = it.isHero ? 1.0 : interpolate(calReveal, [0, 1], [1.0, 0.62]);
          const shownVal = animateMetricLabel(it.valueLabel, prog);
          return (
            <g key={it.id} opacity={prog * peerDim}>
              {/* Grounded elliptical floor contact shadow */}
              <ellipse cx={cx} cy={floorY + 6} rx={Math.max(24, r * 0.85)} ry={10} fill="rgba(6,8,36,0.55)" />
              {it.tex ? (
                <>
                  <image
                    href={staticFile(it.tex)}
                    x={cx - r * 1.12}
                    y={cy - r * 1.04}
                    width={r * 2.24}
                    height={r * 2.08}
                    preserveAspectRatio="xMidYMid slice"
                    clipPath={`url(#clip_${it.id})`}
                  />
                  <circle cx={cx} cy={cy} r={r} fill="url(#v2d02SphereShade)" stroke={it.isHero ? th.signalPrimary : '#FFFFFF'} strokeWidth={it.isHero ? 5.5 : 2.5} />
                </>
              ) : (
                <rect
                  x={cx - 84}
                  y={floorY - pxH}
                  width={168}
                  height={pxH}
                  rx={6}
                  fill={it.color}
                  stroke={it.isHero ? th.signalPrimary : '#FFFFFF'}
                  strokeWidth={it.isHero ? 4.5 : 2}
                />
              )}
              <text x={cx} y={floorY + 52} textAnchor="middle" fill={it.isHero ? th.signalPrimary : '#FFFFFF'} fontFamily={F_DISP} fontWeight={700} fontSize={36}>
                {it.name}
              </text>
              <text x={cx} y={floorY + 90} textAnchor="middle" fill="#FFFFFF" fontFamily={F_COND} fontWeight={700} fontSize={28} opacity={0.95}>
                {shownVal}
              </text>
            </g>
          );
        })}

        {/* Animated Comparison Caliper Between Hero and Previous Item */}
        {calReveal > 0.02 && heroItem && prevItem && (() => {
          const hHero = Math.min(usableH * 0.94, (heroItem.valueNum / curMax) * usableH);
          const hPrev = Math.min(usableH * 0.94, (prevItem.valueNum / curMax) * usableH);
          const yHero = floorY - hHero;
          const yPrev = floorY - hPrev;
          const xPrev = prevItem.x + stageDriftX;
          const xHero = heroItem.x + stageDriftX;
          const calX = Math.min(1810, xHero + Math.max(120, hHero * 0.52));
          return (
            <g opacity={calReveal}>
              <line x1={xPrev} y1={yPrev} x2={xPrev + (calX - xPrev) * calReveal} y2={yPrev} stroke={th.signalPrimary} strokeWidth={3} strokeDasharray="12 8" strokeDashoffset={-frame * 2.0} />
              <line x1={xHero} y1={yHero} x2={calX + 18} y2={yHero} stroke={th.signalPrimary} strokeWidth={4} />
              <line x1={calX} y1={yHero} x2={calX} y2={yHero + (yPrev - yHero) * calReveal} stroke={th.signalPrimary} strokeWidth={5.5} />
              <line x1={calX - 14} y1={yPrev} x2={calX + 14} y2={yPrev} stroke={th.signalPrimary} strokeWidth={4} />
              <circle cx={xPrev} cy={yPrev} r={7} fill={th.signalPrimary} />
              <circle cx={xHero} cy={yHero} r={7} fill={th.signalPrimary} />
            </g>
          );
        })()}
        </g>
      </svg>

      {/* Bold Yellow Title Top-Left + Spring Punchline Pill Top-Right */}
      <div style={{ position: 'absolute', left: 164, top: 62, fontFamily: F_DISP, fontWeight: 700, fontSize: 64, color: th.signalPrimary, lineHeight: 1.0, letterSpacing: '0.01em' }}>
        {title}
      </div>
      <div
        style={{
          position: 'absolute',
          right: 84,
          top: 68,
          fontFamily: F_DISP,
          fontWeight: 700,
          fontSize: 44,
          color: '#0A0D16',
          backgroundColor: th.signalPrimary,
          padding: '8px 24px',
          opacity: calReveal,
          transform: `scale(${(0.86 + 0.14 * easeOutBack(calReveal)).toFixed(4)}) translateY(${((1 - calReveal) * 14).toFixed(1)}px)`,
          boxShadow: '0 8px 28px rgba(0,0,0,0.42)',
        }}
      >
        {punchline}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 3. V2D02B_DualGaugeCompareScene (Step-5 2D-02C Blueprint Vertical Gauges)
// ============================================================================
export interface GaugeColumnSpec {
  id: string;
  label: string;
  subLabel: string;
  valueLabel: string;
  fillRatio: number; // 0..1
  color: string;
  tex?: string;
  enterP: number;
}

export const V2D02B_DualGaugeCompareScene: React.FC<{
  activeDurS: number;
  title: string;
  subtitle: string;
  columns: GaugeColumnSpec[];
  calloutText: string;
  theme?: BrandThemeId;
}> = ({ activeDurS, title, subtitle, columns, calloutText, theme = DEFAULT_BRAND_THEME }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);

  assertSceneClearance(
    'V2D02B_DualGaugeCompareScene',
    [
      { id: 'hdr', x: 96, y: 60, w: 1200, h: 112 },
      { id: 'gauges_area', x: 140, y: 240, w: 1640, h: 680 },
      { id: 'bottom_callout', x: 260, y: 952, w: 1400, h: 72 },
    ],
    [],
    24,
    20
  );

  const count = columns.length;
  const colW = count === 2 ? 220 : 190;
  const baseY = 835;
  const maxBarH = 440;
  const startX = count === 2 ? 520 : 340;
  const stepX = count === 2 ? 660 : 520;
  const shimmerOffset = (t * 95) % 120;
  const calloutIn = easeOut3((p - 0.62) / 0.16);
  const sweepPan = easeInOut3((p - 0.18) / 0.44);
  const settleWide = easeInOut3((p - 0.62) / 0.24);
  const camX = interpolate(sweepPan, [0, 1], [68, -46]) * (1 - settleWide * 0.72);
  const camScale = 1.048 - settleWide * 0.032 + t * 0.0014;
  const firstColH = maxBarH * columns[0].fillRatio * easeOut3((p - columns[0].enterP) / 0.22);
  const lastCol = columns[columns.length - 1];
  const lastProg = easeOut3((p - lastCol.enterP) / 0.22);

  return (
    <V2D_BlueprintStage title={title} subtitle={subtitle} theme={theme}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0, transform: `translateX(${camX.toFixed(1)}px) scale(${camScale.toFixed(4)})`, transformOrigin: '50% 62%' }}>
        <defs>
          <radialGradient id="gSphereShade" cx="35%" cy="30%" r="70%">
            <stop offset="0%" stopColor="rgba(255,255,255,0.18)" />
            <stop offset="100%" stopColor="rgba(0,0,0,0.68)" />
          </radialGradient>
          {columns.map((c, idx) => {
            const cx = startX + idx * stepX + colW / 2;
            const prog = easeOut3((p - c.enterP) / 0.22);
            const curH = Math.max(18, maxBarH * c.fillRatio * prog);
            const sy = baseY - curH - 76;
            return (
              <clipPath key={`gc_${c.id}`} id={`gc_${c.id}`}>
                <circle cx={cx} cy={sy} r={48} />
              </clipPath>
            );
          })}
        </defs>

        <line x1={180} y1={baseY} x2={1740} y2={baseY} stroke="rgba(255,255,255,0.55)" strokeWidth={3} />

        {/* Dashed horizontal reference line from first column's peak across stage */}
        {lastProg > 0.15 && (
          <line
            x1={startX + colW + 10}
            y1={baseY - firstColH}
            x2={startX + colW + 10 + ((startX + (count - 1) * stepX) - (startX + colW + 10)) * lastProg}
            y2={baseY - firstColH}
            stroke={th.signalPrimary}
            strokeWidth={3}
            strokeDasharray="12 8"
            strokeDashoffset={-frame * 2.2}
            opacity={0.78}
          />
        )}

        {columns.map((c, idx) => {
          const x = startX + idx * stepX;
          const cx = x + colW / 2;
          const prog = easeOut3((p - c.enterP) / 0.22);
          const curH = Math.max(18, maxBarH * c.fillRatio * prog);
          const yTop = baseY - curH;
          const sy = yTop - 76;
          const isLastHero = idx === count - 1;
          const shownVal = animateMetricLabel(c.valueLabel, prog);
          return (
            <g key={c.id} opacity={0.15 + 0.85 * prog}>
              {/* Outer 3D gauge sleeve matching V2D02C */}
              <rect x={x - 10} y={baseY - maxBarH - 12} width={colW + 20} height={maxBarH + 12} rx={18} fill="rgba(255,255,255,0.06)" stroke={isLastHero ? th.signalPrimary : 'rgba(255,255,255,0.34)'} strokeWidth={isLastHero ? 3.2 : 2.5} />
              {/* Rising liquid/data column */}
              <rect x={x} y={yTop} width={colW} height={curH} rx={10} fill={c.color} opacity={0.92} />
              {/* Living animated specular highlight stripe */}
              <rect x={x + 14} y={yTop + 8} width={16} height={Math.max(4, curH - 16)} rx={8} fill="rgba(255,255,255,0.28)" />
              <line
                x1={x + 16}
                y1={Math.max(yTop + 14, baseY - shimmerOffset - 40)}
                x2={x + colW - 16}
                y2={Math.max(yTop + 14, baseY - shimmerOffset - 40)}
                stroke="rgba(255,255,255,0.38)"
                strokeWidth={2}
              />
              {/* Planet sphere icon floating cleanly above column */}
              {c.tex && prog > 0.2 && (
                <g>
                  <image href={staticFile(c.tex)} x={cx - 52} y={sy - 52} width={104} height={104} preserveAspectRatio="xMidYMid slice" clipPath={`url(#gc_${c.id})`} />
                  <circle cx={cx} cy={sy} r={48} fill="url(#gSphereShade)" stroke={c.color} strokeWidth={3} />
                </g>
              )}
              {prog > 0.05 && (
                <text
                  x={cx}
                  y={c.tex ? sy - 64 : Math.min(yTop - 22, baseY - maxBarH - 28)}
                  textAnchor="middle"
                  fill={c.color}
                  fontFamily={F_DISP}
                  fontWeight={700}
                  fontSize={44}
                >
                  {shownVal}
                </text>
              )}
              <text x={cx} y={baseY + 48} textAnchor="middle" fill="#FFFFFF" fontFamily={F_DISP} fontWeight={700} fontSize={36}>
                {c.label}
              </text>
              <text x={cx} y={baseY + 82} textAnchor="middle" fill="rgba(215,228,248,0.85)" fontFamily={F_COND} fontWeight={600} fontSize={25} letterSpacing="0.06em">
                {c.subLabel}
              </text>
            </g>
          );
        })}
      </svg>

      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          bottom: 42,
          textAlign: 'center',
          fontFamily: F_DISP,
          fontWeight: 700,
          fontSize: 40,
          color: th.signalPrimary,
          letterSpacing: '0.04em',
          opacity: calloutIn,
          transform: `translateY(${((1 - calloutIn) * 14).toFixed(1)}px)`,
        }}
      >
        {calloutText}
      </div>
    </V2D_BlueprintStage>
  );
};

// ============================================================================
// 4. V2D03_CutawayPiPScene (Step-5 2D-03 Painterly Thermal Cutaway + PiP + Icons)
// ============================================================================
export type CutawayMode = 'iron_snow' | 'club_sandwich' | 'sinking_ice' | 'brine_convection' | 'aurora_rock' | 'plasma_wave';

export const V2D03_CutawayPiPScene: React.FC<{
  activeDurS: number;
  mode: CutawayMode;
  title: string;
  subtitle: string;
  pipImage: string;
  pipCaption: string;
  iconLeft: string;
  iconRight: string;
  iconLabel: string;
  callouts: { title: string; sub: string; color: string; enterP: number }[];
  auroraDeg?: number;
  plasmaEnv?: readonly number[];
  theme?: BrandThemeId;
}> = ({
  activeDurS,
  mode,
  title,
  subtitle,
  pipImage,
  pipCaption,
  iconLeft,
  iconRight,
  iconLabel,
  callouts,
  auroraDeg = 6.0,
  plasmaEnv = [],
  theme = DEFAULT_BRAND_THEME,
}) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);

  const corePulse = 1.0 + 0.022 * Math.sin(t * 2.4);
  const thermalDrift = t * 6.0;
  const pipZoom = 1.03 + interpolate(t, [0, 16], [0, 0.10], { extrapolateRight: 'clamp' });
  const dashOffset = -(frame * 2.6);
  const iconReveal = easeOut3((p - 0.14) / 0.18);

  assertSceneClearance(
    `V2D03_${mode}`,
    [
      { id: 'hdr', x: 96, y: 58, w: 1200, h: 108 },
      { id: 'pip_box', x: 88, y: 204, w: 460, h: 300 },
      { id: 'icon_pair', x: 1220, y: 204, w: 560, h: 170 },
      { id: 'callout_list', x: 1220, y: 420, w: 620, h: 540 },
    ],
    [],
    24,
    20
  );

  const cx = 820;
  const cy = 620;

  return (
    <V2D_BlueprintStage title={title} subtitle={subtitle} theme={theme}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <filter id="epPainterly" x="-15%" y="-15%" width="130%" height="130%">
            <feTurbulence type="fractalNoise" baseFrequency="0.015" numOctaves="5" seed="22" result="noise" />
            <feColorMatrix type="matrix" values="0.8 0 0 0 0.15  0 0.8 0 0 0.15  0 0 0.8 0 0.15  0 0 0 0.45 0.55" in="noise" result="mineral" />
            <feComposite in="mineral" in2="SourceGraphic" operator="in" result="clippedNoise" />
            <feBlend in="SourceGraphic" in2="clippedNoise" mode="multiply" result="mottled" />
            <feGaussianBlur in="mottled" stdDeviation="0.8" />
          </filter>
          <clipPath id="epDiscClip">
            <circle cx={cx} cy={cy} r={340} />
          </clipPath>
          <clipPath id="epGanClip">
            <circle cx={cx} cy={cy} r={255} />
          </clipPath>
          <filter id="epRimBloom" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="8" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          <filter id="epIconGlow" x="-30%" y="-30%" width="160%" height="160%">
            <feDropShadow dx="0" dy="0" stdDeviation="10" floodColor="#FF2A54" floodOpacity="0.72" />
          </filter>
          <radialGradient id="epIce" cx="50%" cy="40%" r="60%">
            <stop offset="0%" stopColor="#35D6FF" />
            <stop offset="68%" stopColor="#0E9CEB" />
            <stop offset="100%" stopColor="#0564C8" />
          </radialGradient>
          <radialGradient id="epOcean" cx="50%" cy="45%" r="55%">
            <stop offset="0%" stopColor="#2864FA" />
            <stop offset="100%" stopColor="#1236B8" />
          </radialGradient>
          <radialGradient id="epMantle" cx="50%" cy="48%" r="55%">
            <stop offset="0%" stopColor="#FFB018" />
            <stop offset="68%" stopColor="#F5660A" />
            <stop offset="100%" stopColor="#C83404" />
          </radialGradient>
          <radialGradient id="epCore" cx="46%" cy="44%" r="58%">
            <stop offset="0%" stopColor="#FFF0A8" />
            <stop offset="45%" stopColor="#F5660A" />
            <stop offset="100%" stopColor="#B80C4A" />
          </radialGradient>
        </defs>

        {/* MODE 1 & 2: PAINTERLY WATERCOLOR CONCENTRIC CUTAWAY (iron_snow / club_sandwich) */}
        {(mode === 'iron_snow' || mode === 'club_sandwich') && (
          <g>
            <g transform={`translate(${cx}, ${cy}) scale(${corePulse.toFixed(4)}) rotate(${thermalDrift.toFixed(2)}) translate(${-cx}, ${-cy})`}>
              <circle cx={cx} cy={cy} r={354} fill="#9EE8FF" opacity={0.55} filter="url(#epRimBloom)" />
              <g clipPath="url(#epDiscClip)">
                <g filter="url(#epPainterly)">
                  <circle cx={cx} cy={cy} r={340} fill="url(#epIce)" />
                  <circle cx={cx} cy={cy} r={290} fill="url(#epOcean)" />
                  {mode === 'club_sandwich' && (
                    <>
                      <circle cx={cx} cy={cy} r={242} fill="#88D4F5" />
                      <circle cx={cx} cy={cy} r={202} fill="#0A64D8" />
                      <circle cx={cx} cy={cy} r={160} fill="url(#epMantle)" />
                      <circle cx={cx} cy={cy} r={96} fill="url(#epCore)" />
                    </>
                  )}
                  {mode === 'iron_snow' && (
                    <>
                      <circle cx={cx} cy={cy} r={225} fill="url(#epMantle)" />
                      <circle cx={cx} cy={cy} r={136} fill="url(#epCore)" />
                    </>
                  )}
                </g>
              </g>
            </g>
            {mode === 'iron_snow' && (
              <>
                {Array.from({ length: 24 }).map((_, i) => {
                  const ang = (i / 24) * Math.PI * 2 + t * 0.25;
                  const fall = (t * 0.45 + i * 0.17) % 1.0;
                  const rr = 148 - fall * 82;
                  return <circle key={i} cx={cx + rr * Math.cos(ang)} cy={cy + rr * Math.sin(ang)} r={5.5} fill="#FFFFFF" opacity={(1 - fall) * 0.92} />;
                })}
                {[1, -1].map((side) => (
                  <ellipse
                    key={side}
                    cx={cx + side * 210}
                    cy={cy}
                    rx={145}
                    ry={265}
                    fill="none"
                    stroke={th.signalSecondary}
                    strokeWidth={3.5}
                    strokeDasharray="14 10"
                    strokeDashoffset={-frame * 3.2}
                    opacity={0.82}
                  />
                ))}
              </>
            )}
          </g>
        )}

        {/* MODE 3 & 4: SINKING ICE & BRINE CONVECTION PHYSICS TANK */}
        {(mode === 'sinking_ice' || mode === 'brine_convection') && (
          <g>
            <rect x={580} y={240} width={540} height={720} rx={16} fill="rgba(12, 46, 118, 0.46)" stroke={th.signalSecondary} strokeWidth={3} />
            {/* Top floating Ice-I crust */}
            <rect x={584} y={244} width={532} height={96} rx={10} fill="#CFE8FF" opacity={0.85} />
            <text x={850} y={302} textAnchor="middle" fill="#06132B" fontFamily={F_DISP} fontWeight={700} fontSize={32}>
              ICE I CRUST (FLOATS · 0.92 G/CM3)
            </text>
            {/* Bottom rocky seafloor */}
            <rect x={584} y={868} width={532} height={88} rx={10} fill="#5C4C42" />
            <text x={850} y={924} textAnchor="middle" fill={th.signalPrimary} fontFamily={F_DISP} fontWeight={700} fontSize={30}>
              SILICATE ROCK SEAFLOOR (1.5 GPa)
            </text>
            {/* Animated sinking or rising ice crystals */}
            {Array.from({ length: 16 }).map((_, i) => {
              const col = i % 4;
              const row = Math.floor(i / 4);
              const cycle = (t * 0.32 + i * 0.19) % 1.0;
              const isRising = mode === 'brine_convection' && i % 2 === 0;
              const cyPos = isRising ? 830 - cycle * 440 : 370 + cycle * 450;
              const cxPos = 650 + col * 130 + Math.sin(t * 2 + row) * 14;
              const cColor = isRising ? '#9EE8FF' : mode === 'sinking_ice' ? '#FF2A54' : '#FFB800';
              return (
                <g key={i} transform={`translate(${cxPos.toFixed(1)}, ${cyPos.toFixed(1)}) rotate(${((t * 32 + i * 25) % 360).toFixed(1)})`}>
                  <polygon points="0,-20 18,-8 14,16 -14,16 -18,-8" fill={cColor} opacity={0.88} stroke="#FFFFFF" strokeWidth={2} />
                </g>
              );
            })}
          </g>
        )}

        {/* MODE 5: AURORA ROCKING PHYSICS (TEXTURIZED GANYMEDE + UV BELTS + SWEEPING FIELD) */}
        {mode === 'aurora_rock' && (() => {
          const osc = Math.sin(t * 2.1);
          const rotDeg = auroraDeg * 2.8 * osc;
          const isBraked = auroraDeg <= 2.5;
          return (
            <g>
              {/* Sweeping Jovian magnetic field lines behind Ganymede */}
              {[-220, -110, 0, 110, 220].map((dy, idx) => (
                <path
                  key={idx}
                  d={`M 510 ${cy + dy + osc * 38} Q ${cx} ${cy + dy - osc * 48} 1130 ${cy + dy + osc * 38}`}
                  fill="none"
                  stroke={isBraked ? th.signalSecondary : th.dangerCrimson}
                  strokeWidth={2.5}
                  strokeDasharray="14 12"
                  strokeDashoffset={-frame * 3.5}
                  opacity={0.55}
                />
              ))}
              {isBraked && <circle cx={cx} cy={cy} r={274} fill="none" stroke={th.signalSecondary} strokeWidth={10} opacity={0.65} filter="url(#epRimBloom)" />}
              <image
                href={staticFile('spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg')}
                x={cx - 265}
                y={cy - 265}
                width={530}
                height={530}
                preserveAspectRatio="xMidYMid slice"
                clipPath="url(#epGanClip)"
              />
              <circle cx={cx} cy={cy} r={255} fill="none" stroke="rgba(255,255,255,0.45)" strokeWidth={3} />
              <g transform={`translate(${cx}, ${cy}) rotate(${rotDeg.toFixed(2)}) translate(${-cx}, ${-cy})`}>
                <ellipse cx={cx} cy={cy - 155} rx={165} ry={34} fill="none" stroke={isBraked ? th.signalSecondary : th.dangerCrimson} strokeWidth={9} filter="url(#epRimBloom)" />
                <ellipse cx={cx} cy={cy + 155} rx={165} ry={34} fill="none" stroke={isBraked ? th.signalSecondary : th.dangerCrimson} strokeWidth={9} filter="url(#epRimBloom)" />
                <line x1={cx} y1={cy - 295} x2={cx} y2={cy + 295} stroke={th.signalPrimary} strokeWidth={3} strokeDasharray="10 8" />
              </g>
            </g>
          );
        })()}

        {/* MODE 6: LIVE REAL NASA PLASMA-WAVE AUDIO TELEMETRY */}
        {mode === 'plasma_wave' && (() => {
          const env = plasmaEnv.length > 0 ? plasmaEnv : [0.2, 0.5, 0.8, 0.4, 0.9, 0.3];
          const bars = 72;
          const baseX = 590;
          const baseY = 670;
          const step = 8.4;
          const soloActive = t >= 0.9 && t <= 6.6;
          const scrollIdx = Math.floor(t * 20);
          return (
            <g>
              <line x1={baseX} y1={baseY} x2={baseX + bars * step} y2={baseY} stroke="rgba(255,255,255,0.35)" strokeWidth={2} />
              {Array.from({ length: bars }).map((_, i) => {
                const amp = env[(i + scrollIdx) % env.length] * (soloActive ? 220 : 62);
                const bx = baseX + i * step;
                return (
                  <rect
                    key={i}
                    x={bx}
                    y={baseY - amp}
                    width={5.5}
                    height={Math.max(6, amp * 2)}
                    rx={2.5}
                    fill={soloActive ? th.signalSecondary : th.signalPrimary}
                    opacity={0.9}
                  />
                );
              })}
              <text x={baseX} y={428} fill={soloActive ? th.signalSecondary : th.signalPrimary} fontFamily={F_DISP} fontWeight={700} fontSize={36}>
                {soloActive ? 'LIVE NASA PWS PLASMA AUDIO' : 'GALILEO PWS TELEMETRY (1996)'}
              </text>
            </g>
          );
        })()}

        {/* SIGNATURE STEP-5 CIRCULAR CRIMSON ICON PAIR TOP-RIGHT */}
        <g opacity={iconReveal} transform={`translate(0, ${((1 - iconReveal) * 16).toFixed(1)})`}>
          <line x1={1418} y1={276} x2={1568} y2={276} stroke={th.signalPrimary} strokeWidth={6} strokeDasharray="14 12" strokeDashoffset={dashOffset} />
          <circle cx={1354} cy={276} r={58} fill={th.dangerCrimson} filter="url(#epIconGlow)" />
          <text x={1354} y={291} textAnchor="middle" fill={th.signalPrimary} fontFamily={F_DISP} fontWeight={700} fontSize={36}>
            {iconLeft}
          </text>
          <circle cx={1632} cy={276} r={58} fill={th.dangerCrimson} filter="url(#epIconGlow)" />
          <text x={1632} y={291} textAnchor="middle" fill={th.signalPrimary} fontFamily={F_DISP} fontWeight={700} fontSize={36}>
            {iconRight}
          </text>
          <text x={1493} y={374} textAnchor="middle" fill={th.signalPrimary} fontFamily={F_COND} fontWeight={700} fontSize={34} letterSpacing="0.12em">
            {iconLabel}
          </text>
        </g>
      </svg>

      {/* SIGNATURE STEP-5 WHITE-BORDERED NASA PiP PHOTO TOP-LEFT */}
      <div
        style={{
          position: 'absolute',
          left: 88,
          top: 204,
          width: 452,
          height: 286,
          border: '10px solid #FFFFFF',
          backgroundColor: '#0A0D14',
          overflow: 'hidden',
          boxShadow: '0 12px 36px rgba(0,0,0,0.68)',
        }}
      >
        <Img
          src={staticFile(pipImage)}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${pipZoom.toFixed(4)})`,
          }}
        />
      </div>
      <div style={{ position: 'absolute', left: 88, top: 514, width: 452, fontFamily: F_COND, fontWeight: 600, fontSize: 23, color: 'rgba(220,232,248,0.82)', letterSpacing: '0.06em' }}>
        {pipCaption}
      </div>

      {/* CLEAN RIGHT-SIDE STAGGERED CALLOUTS */}
      <div style={{ position: 'absolute', left: 1236, top: 432, width: 600, display: 'flex', flexDirection: 'column', gap: 36 }}>
        {callouts.map((c) => {
          const op = easeOut3((p - c.enterP) / 0.16);
          return (
            <div key={c.title} style={{ opacity: 0.12 + 0.88 * op, transform: `translateX(${((1 - op) * 24).toFixed(1)}px)` }}>
              <div style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 38, color: c.color, lineHeight: 1.05 }}>{c.title}</div>
              <div style={{ marginTop: 4, fontFamily: F_SANS, fontWeight: 500, fontSize: 23, color: 'rgba(235,242,252,0.90)' }}>{c.sub}</div>
            </div>
          );
        })}
      </div>
    </V2D_BlueprintStage>
  );
};

// ============================================================================
// 4B. V2D03B_AuroraMagnetoStage (Full-Stage Polar Funnel / Sweeping Lighthouse / Side-by-Side Split)
// Breaks 7x PiP layout repetition with zero small top-left PiP box or twin red circles.
// ============================================================================
export type AuroraStageVariant = 'polar_funnel' | 'lighthouse_sweep' | 'split_brake';

export const V2D03B_AuroraMagnetoStage: React.FC<{
  activeDurS: number;
  variant: AuroraStageVariant;
  title: string;
  subtitle: string;
  callouts?: { title: string; sub: string; color: string; enterP: number }[];
  bottomBanner?: string;
  theme?: BrandThemeId;
}> = ({ activeDurS, variant, title, subtitle, callouts = [], bottomBanner = '', theme = DEFAULT_BRAND_THEME }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);

  const camZoom = 1.0 + interpolate(t, [0, 16], [0, 0.055], { extrapolateRight: 'clamp' });
  const osc = Math.sin(t * 2.2);

  if (variant === 'split_brake') {
    assertSceneClearance(
      'V2D03B_split_brake',
      [
        { id: 'hdr', x: 96, y: 58, w: 1200, h: 108 },
        { id: 'left_half', x: 110, y: 220, w: 780, h: 660 },
        { id: 'right_half', x: 1020, y: 220, w: 780, h: 660 },
        { id: 'bottom_bar', x: 180, y: 940, w: 1560, h: 76 },
      ],
      [],
      24,
      20
    );
    const lCx = 490;
    const rCx = 1410;
    const cy = 540;
    const rightReveal = easeOut3((p - 0.16) / 0.22);
    const dimLeft = interpolate(p, [0.35, 0.65], [1.0, 0.50], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
    const rotSolid = 18.5 * osc;
    const rotBraked = 5.2 * osc;
    const bannerIn = easeOut3((p - 0.56) / 0.18);

    return (
      <V2D_BlueprintStage title={title} subtitle={subtitle} theme={theme}>
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0, transform: `scale(${camZoom.toFixed(4)})`, transformOrigin: '50% 54%' }}>
          <defs>
            <clipPath id="splitLeftGan"><circle cx={lCx} cy={cy} r={210} /></clipPath>
            <clipPath id="splitRightGan"><circle cx={rCx} cy={cy} r={210} /></clipPath>
            <filter id="splitGlow" x="-25%" y="-25%" width="150%" height="150%">
              <feGaussianBlur stdDeviation="8" result="b" />
              <feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
            </filter>
          </defs>

          {/* Center Vertical Divider */}
          <line x1={960} y1={215} x2={960} y2={890} stroke="rgba(255,255,255,0.28)" strokeWidth={2.5} strokeDasharray="10 10" />

          {/* LEFT: SOLID ICE MODEL (6.0 DEG WILD SWING) */}
          <g opacity={dimLeft}>
            <text x={lCx} y={248} textAnchor="middle" fill={th.dangerCrimson} fontFamily={F_DISP} fontWeight={700} fontSize={44}>
              SOLID MODEL: 6.0 DEG SWING
            </text>
            {[-170, -85, 0, 85, 170].map((dy, idx) => (
              <path key={idx} d={`M 160 ${cy + dy + osc * 40} Q ${lCx} ${cy + dy - osc * 48} 820 ${cy + dy + osc * 40}`} fill="none" stroke={th.dangerCrimson} strokeWidth={2.2} strokeDasharray="12 10" strokeDashoffset={-frame * 3.4} opacity={0.55} />
            ))}
            <image href={staticFile('spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg')} x={lCx - 220} y={cy - 220} width={440} height={440} preserveAspectRatio="xMidYMid slice" clipPath="url(#splitLeftGan)" />
            <circle cx={lCx} cy={cy} r={210} fill="none" stroke="rgba(255,255,255,0.35)" strokeWidth={2.5} />
            <g transform={`translate(${lCx}, ${cy}) rotate(${rotSolid.toFixed(2)}) translate(${-lCx}, ${-cy})`}>
              <ellipse cx={lCx} cy={cy - 128} rx={138} ry={28} fill="none" stroke={th.dangerCrimson} strokeWidth={8} filter="url(#splitGlow)" />
              <ellipse cx={lCx} cy={cy + 128} rx={138} ry={28} fill="none" stroke={th.dangerCrimson} strokeWidth={8} filter="url(#splitGlow)" />
              <line x1={lCx} y1={cy - 248} x2={lCx} y2={cy + 248} stroke={th.dangerCrimson} strokeWidth={3} strokeDasharray="8 6" />
            </g>
            <text x={lCx} y={854} textAnchor="middle" fill="rgba(240,220,225,0.88)" fontFamily={F_COND} fontWeight={700} fontSize={30}>
              NO CONDUCTIVE OCEAN TO PUSH BACK
            </text>
          </g>

          {/* RIGHT: HUBBLE MEASURED (2.0 DEG OCEAN BRAKE) */}
          <g opacity={rightReveal}>
            <text x={rCx} y={248} textAnchor="middle" fill={th.signalSecondary} fontFamily={F_DISP} fontWeight={700} fontSize={44}>
              HUBBLE MEASURED: 2.0 DEG BRAKE
            </text>
            {/* Glowing saltwater counter-current eddy rings */}
            {[232, 260, 288].map((rr, idx) => (
              <circle
                key={rr}
                cx={rCx}
                cy={cy}
                r={rr}
                fill="none"
                stroke={th.signalSecondary}
                strokeWidth={idx === 0 ? 5.5 : 2.5}
                strokeDasharray={idx === 0 ? '26 12' : '12 16'}
                strokeDashoffset={(idx % 2 === 0 ? -1 : 1) * frame * (2.6 + idx * 0.7)}
                opacity={0.78 - idx * 0.18}
                filter={idx === 0 ? 'url(#splitGlow)' : undefined}
              />
            ))}
            <image href={staticFile('spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg')} x={rCx - 220} y={cy - 220} width={440} height={440} preserveAspectRatio="xMidYMid slice" clipPath="url(#splitRightGan)" />
            <circle cx={rCx} cy={cy} r={210} fill="none" stroke={th.signalSecondary} strokeWidth={3.5} />
            <g transform={`translate(${rCx}, ${cy}) rotate(${rotBraked.toFixed(2)}) translate(${-rCx}, ${-cy})`}>
              <ellipse cx={rCx} cy={cy - 128} rx={138} ry={28} fill="none" stroke={th.signalSecondary} strokeWidth={9} filter="url(#splitGlow)" />
              <ellipse cx={rCx} cy={cy + 128} rx={138} ry={28} fill="none" stroke={th.signalSecondary} strokeWidth={9} filter="url(#splitGlow)" />
              <line x1={rCx} y1={cy - 248} x2={rCx} y2={cy + 248} stroke={th.signalPrimary} strokeWidth={3} strokeDasharray="8 6" />
            </g>
            <text x={rCx} y={854} textAnchor="middle" fill={th.signalPrimary} fontFamily={F_COND} fontWeight={700} fontSize={30}>
              SALTWATER CURRENTS CANCEL 67% OF ROCKING
            </text>
          </g>
        </svg>

        {bottomBanner && (
          <div style={{ position: 'absolute', left: 0, right: 0, bottom: 42, textAlign: 'center', fontFamily: F_DISP, fontWeight: 700, fontSize: 40, color: th.signalPrimary, letterSpacing: '0.04em', opacity: bannerIn }}>
            {bottomBanner}
          </div>
        )}
      </V2D_BlueprintStage>
    );
  }

  // polar_funnel (07B) or lighthouse_sweep (08A): Full-Stage Hero Sphere Left + Telemetry Right (ZERO PiP box!)
  const cx = 560;
  const cy = 585;
  const isSweep = variant === 'lighthouse_sweep';
  const swingDeg = isSweep ? 17.5 * osc : 4.5 * osc;
  const readoutDeg = isSweep ? Math.abs(6.0 * osc).toFixed(1) : '2.0';

  assertSceneClearance(
    `V2D03B_${variant}`,
    [
      { id: 'hdr', x: 96, y: 58, w: 1200, h: 108 },
      { id: 'hero_sphere', x: 140, y: 225, w: 840, h: 720 },
      { id: 'telemetry_col', x: 1120, y: 250, w: 710, h: 680 },
    ],
    [],
    24,
    20
  );

  return (
    <V2D_BlueprintStage title={title} subtitle={subtitle} theme={theme}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0, transform: `scale(${camZoom.toFixed(4)})`, transformOrigin: '34% 55%' }}>
        <defs>
          <clipPath id="stageHeroGan"><circle cx={cx} cy={cy} r={275} /></clipPath>
          <filter id="stageHeroGlow" x="-25%" y="-25%" width="150%" height="150%">
            <feGaussianBlur stdDeviation="9" result="b" />
            <feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
        </defs>

        {/* Dipole funnel arcs or sweeping Jupiter magnetic lighthouse field */}
        {!isSweep ? (
          <>
            {[1, -1].map((side) => (
              <g key={side}>
                <ellipse cx={cx + side * 215} cy={cy} rx={170} ry={325} fill="none" stroke={th.signalSecondary} strokeWidth={3.5} strokeDasharray="16 12" strokeDashoffset={-frame * 3.6} opacity={0.78} />
                <ellipse cx={cx + side * 285} cy={cy} rx={220} ry={365} fill="none" stroke={th.signalSecondary} strokeWidth={2} strokeDasharray="10 14" strokeDashoffset={-frame * 2.5} opacity={0.42} />
              </g>
            ))}
            {/* Animated charged Jovian particles spiraling into North & South poles */}
            {Array.from({ length: 18 }).map((_, i) => {
              const side = i % 2 === 0 ? 1 : -1;
              const pole = i % 4 < 2 ? -1 : 1;
              const prog = (t * 0.55 + i * 0.13) % 1.0;
              const px = cx + side * (360 * (1 - prog) + 60 * prog);
              const py = cy + pole * (40 + 185 * Math.pow(prog, 0.72));
              return <circle key={i} cx={px} cy={py} r={5.5} fill={th.signalPrimary} opacity={(1 - prog * 0.4) * 0.92} />;
            })}
          </>
        ) : (
          <>
            {[-240, -144, -48, 48, 144, 240].map((dy, idx) => (
              <path key={idx} d={`M 110 ${cy + dy + osc * 62} Q ${cx} ${cy + dy - osc * 74} 1020 ${cy + dy + osc * 62}`} fill="none" stroke={th.dangerCrimson} strokeWidth={3} strokeDasharray="16 12" strokeDashoffset={-frame * 4.0} opacity={0.62} />
            ))}
            {/* Live Top Protractor Angle Gauge */}
            <path d={`M ${cx - 120} ${cy - 315} A 160 160 0 0 1 ${cx + 120} ${cy - 315}`} fill="none" stroke="rgba(255,255,255,0.45)" strokeWidth={3} />
            <text x={cx} y={cy - 355} textAnchor="middle" fill={th.dangerCrimson} fontFamily={F_DISP} fontWeight={700} fontSize={44}>
              SWING ANGLE: +/- {readoutDeg} DEG
            </text>
          </>
        )}

        <image href={staticFile('spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg')} x={cx - 285} y={cy - 285} width={570} height={570} preserveAspectRatio="xMidYMid slice" clipPath="url(#stageHeroGan)" />
        <circle cx={cx} cy={cy} r={275} fill="none" stroke="rgba(255,255,255,0.45)" strokeWidth={3} />

        <g transform={`translate(${cx}, ${cy}) rotate(${swingDeg.toFixed(2)}) translate(${-cx}, ${-cy})`}>
          <ellipse cx={cx} cy={cy - 172} rx={176} ry={36} fill="none" stroke={isSweep ? th.dangerCrimson : th.signalSecondary} strokeWidth={10} filter="url(#stageHeroGlow)" />
          <ellipse cx={cx} cy={cy + 172} rx={176} ry={36} fill="none" stroke={isSweep ? th.dangerCrimson : th.signalSecondary} strokeWidth={10} filter="url(#stageHeroGlow)" />
          <line x1={cx} y1={cy - 320} x2={cx} y2={cy + 320} stroke={th.signalPrimary} strokeWidth={3.2} strokeDasharray="10 8" />
        </g>
      </svg>

      {/* Clean Right Telemetry Stack */}
      <div style={{ position: 'absolute', left: 1130, top: 270, width: 690, display: 'flex', flexDirection: 'column', gap: 48 }}>
        {callouts.map((c) => {
          const op = easeOut3((p - c.enterP) / 0.16);
          return (
            <div key={c.title} style={{ borderLeft: `6px solid ${c.color}`, paddingLeft: 26, opacity: 0.14 + 0.86 * op, transform: `translateX(${((1 - op) * 28).toFixed(1)}px)` }}>
              <div style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 44, color: c.color, lineHeight: 1.04 }}>{c.title}</div>
              <div style={{ marginTop: 8, fontFamily: F_SANS, fontWeight: 500, fontSize: 26, color: 'rgba(236,244,255,0.92)', lineHeight: 1.35 }}>{c.sub}</div>
            </div>
          );
        })}
      </div>
    </V2D_BlueprintStage>
  );
};

// ============================================================================
// 4C. V2D03C_DepthDescentScene (Full-Frame Vertical Depth & Pressure Elevator Cross-Section)
// Used for 10B (Sinking Ice) and 11A (Salt Brine Flip) - ZERO left PiP box!
// ============================================================================
export const V2D03C_DepthDescentScene: React.FC<{
  activeDurS: number;
  mode: 'sinking_ice' | 'brine_convection';
  title: string;
  subtitle: string;
  callouts: { title: string; sub: string; color: string; enterP: number }[];
  theme?: BrandThemeId;
}> = ({ activeDurS, mode, title, subtitle, callouts, theme = DEFAULT_BRAND_THEME }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);

  const descent = easeInOut3(Math.min(1, p * 1.05));
  const curDepthKm = Math.round(descent * 800);
  const curMpa = Math.round(descent * 1500);
  const elevY = 230 + descent * 690;
  const colDriftY = interpolate(descent, [0, 1], [18, -22]);

  assertSceneClearance(
    `V2D03C_${mode}`,
    [
      { id: 'hdr', x: 96, y: 58, w: 1200, h: 108 },
      { id: 'depth_ruler', x: 76, y: 215, w: 200, h: 740 },
      { id: 'ocean_column', x: 300, y: 215, w: 800, h: 760 },
      { id: 'callouts', x: 1170, y: 240, w: 660, h: 700 },
    ],
    [],
    24,
    20
  );

  const marks = [
    { km: '0 KM', mpa: '0 MPa', y: 230 },
    { km: '150 KM', mpa: '200 MPa', y: 400 },
    { km: '450 KM', mpa: '750 MPa', y: 650 },
    { km: '800 KM', mpa: '1.5 GPa', y: 920 },
  ];

  return (
    <V2D_BlueprintStage title={title} subtitle={subtitle} theme={theme}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <linearGradient id="abyssColGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#1B7EE6" stopOpacity="0.58" />
            <stop offset="48%" stopColor="#0A3A9C" stopOpacity="0.72" />
            <stop offset="100%" stopColor="#041540" stopOpacity="0.92" />
          </linearGradient>
        </defs>

        {/* Left Vertical Depth & Pressure Elevator Ruler */}
        <line x1={250} y1={220} x2={250} y2={940} stroke="rgba(255,255,255,0.75)" strokeWidth={3} />
        {marks.map((mk) => (
          <g key={mk.km}>
            <line x1={232} y1={mk.y} x2={264} y2={mk.y} stroke="#FFFFFF" strokeWidth={2.5} />
            <text x={222} y={mk.y - 2} textAnchor="end" fill="#FFFFFF" fontFamily={F_DISP} fontWeight={700} fontSize={28}>{mk.km}</text>
            <text x={222} y={mk.y + 24} textAnchor="end" fill={th.signalSecondary} fontFamily={F_COND} fontWeight={700} fontSize={22}>{mk.mpa}</text>
          </g>
        ))}

        {/* Live Glowing Depth Marker Descending */}
        <g transform={`translate(0, ${elevY.toFixed(1)})`}>
          <polygon points="266,0 294,-13 294,13" fill={th.signalPrimary} />
          <line x1={294} y1={0} x2={1100} y2={0} stroke={th.signalPrimary} strokeWidth={2.5} strokeDasharray="10 8" opacity={0.75} />
          <rect x={82} y={-28} width={152} height={54} rx={8} fill={th.signalPrimary} />
          <text x={158} y={-4} textAnchor="middle" fill="#06132B" fontFamily={F_DISP} fontWeight={700} fontSize={24}>{curDepthKm} KM</text>
          <text x={158} y={20} textAnchor="middle" fill="#06132B" fontFamily={F_COND} fontWeight={700} fontSize={19}>{curMpa} MPa</text>
        </g>

        {/* Wide Stratified Ocean Cross-Section Column */}
        <g transform={`translate(0, ${colDriftY.toFixed(1)})`}>
          <rect x={312} y={220} width={776} height={736} rx={16} fill="url(#abyssColGrad)" stroke={th.signalSecondary} strokeWidth={3.5} />

          {/* Top Floating Ice-I Crust */}
          <rect x={316} y={224} width={768} height={96} rx={10} fill="#D6EEFF" opacity={0.92} />
          <text x={700} y={282} textAnchor="middle" fill="#06132B" fontFamily={F_DISP} fontWeight={700} fontSize={34}>
            ICE I FLOATING CRUST (0.92 G/CM3)
          </text>

          {/* 200 MPa Exotic Phase Threshold Band */}
          <line x1={316} y1={400} x2={1084} y2={400} stroke={th.dangerCrimson} strokeWidth={3} strokeDasharray="14 10" opacity={0.82} />
          <rect x={682} y={362} width={390} height={32} rx={6} fill="rgba(4,16,42,0.82)" />
          <text x={1060} y={386} textAnchor="end" fill={th.signalPrimary} fontFamily={F_COND} fontWeight={700} fontSize={23}>
            200 MPa HIGH-PRESSURE ICE THRESHOLD
          </text>

          {/* Bottom Hot Silicate Seafloor */}
          <rect x={316} y={856} width={768} height={96} rx={10} fill="#4A3C34" stroke="#FF7A18" strokeWidth={2.5} />
          <text x={700} y={914} textAnchor="middle" fill={th.signalPrimary} fontFamily={F_DISP} fontWeight={700} fontSize={32}>
            HOT SILICATE ROCK SEAFLOOR (1.5 GPa)
          </text>

          {/* Dynamic Physics Particles: Sinking High-Pressure Ice VI vs Brine/Ice-III Counter-Convection */}
          {Array.from({ length: 24 }).map((_, i) => {
            const col = i % 6;
            const row = Math.floor(i / 6);
            const cycle = (t * 0.32 + ((i * 0.6180339) % 1.0)) % 1.0;
            const isRisingIce = mode === 'brine_convection' && i % 2 === 0;
            const cyPos = isRisingIce ? 830 - cycle * 475 : 345 + cycle * 475;
            const cxPos = 376 + col * 126 + Math.sin(t * 2.0 + row * 1.7 + col * 1.1) * 20;
            const cColor = isRisingIce ? '#9EE8FF' : mode === 'sinking_ice' ? '#FF2A54' : '#FFB800';
            return (
              <g key={i} transform={`translate(${cxPos.toFixed(1)}, ${cyPos.toFixed(1)}) rotate(${((t * 36 + i * 28) % 360).toFixed(1)})`}>
                {mode === 'brine_convection' && !isRisingIce ? (
                  <circle cx={0} cy={0} r={14} fill={cColor} opacity={0.86} stroke="#FFFFFF" strokeWidth={2} />
                ) : (
                  <polygon points="0,-20 18,-7 13,17 -13,17 -18,-7" fill={cColor} opacity={0.90} stroke="#FFFFFF" strokeWidth={2} />
                )}
              </g>
            );
          })}
        </g>
      </svg>

      {/* Depth-Synced Right Physics Callouts */}
      <div style={{ position: 'absolute', left: 1175, top: 265, width: 650, display: 'flex', flexDirection: 'column', gap: 46 }}>
        {callouts.map((c) => {
          const op = easeOut3((p - c.enterP) / 0.16);
          return (
            <div key={c.title} style={{ borderLeft: `6px solid ${c.color}`, paddingLeft: 24, opacity: 0.14 + 0.86 * op, transform: `translateX(${((1 - op) * 26).toFixed(1)}px)` }}>
              <div style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 42, color: c.color, lineHeight: 1.05 }}>{c.title}</div>
              <div style={{ marginTop: 8, fontFamily: F_SANS, fontWeight: 500, fontSize: 25, color: 'rgba(235,243,255,0.92)', lineHeight: 1.35 }}>{c.sub}</div>
            </div>
          );
        })}
      </div>
    </V2D_BlueprintStage>
  );
};

// ============================================================================
// 5. V2D04_TacticalMosaicScene (Step-5 2D-04 Full-Bleed Surface Mosaic + Glowing Ring)
// ============================================================================
export const V2D04_TacticalMosaicScene: React.FC<{
  activeDurS: number;
  mosaicImage: string;
  title: string;
  counterBig: string;
  counterIdx: string;
  counterSub: string;
  ringCx: number;
  ringCy: number;
  ringR: number;
  concentricRings?: number[];
  primaryCallout: { title: string; sub: string; x: number; y: number };
  secondaryCallout: { title: string; sub: string; x: number; y: number };
  credit: string;
  theme?: BrandThemeId;
}> = ({
  activeDurS,
  mosaicImage,
  title,
  counterBig,
  counterIdx,
  counterSub,
  ringCx,
  ringCy,
  ringR,
  concentricRings,
  primaryCallout,
  secondaryCallout,
  credit,
  theme = DEFAULT_BRAND_THEME,
}) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);

  const mapZoom = 1.04 + interpolate(t, [0, 18], [0, 0.10], { extrapolateRight: 'clamp' });
  const mapPanX = interpolate(t, [0, 18], [14, -28], { extrapolateRight: 'clamp' });
  const ringDraw = easeOut3((p - 0.06) / 0.28);
  const secDraw = easeOut3((p - 0.36) / 0.22);

  assertSceneClearance(
    'V2D04_TacticalMosaicScene',
    [
      { id: 'main_title', x: 86, y: 74, w: 920, h: 78 },
      { id: 'counter_card', x: 1356, y: 56, w: 506, h: 120 },
      { id: 'p_call', x: primaryCallout.x, y: primaryCallout.y - 34, w: 420, h: 86 },
      { id: 's_call', x: secondaryCallout.x, y: secondaryCallout.y - 34, w: 420, h: 86 },
    ],
    [],
    24,
    18
  );

  const rings = concentricRings && concentricRings.length > 0 ? concentricRings : [ringR];

  return (
    <AbsoluteFill style={{ backgroundColor: '#0E121A', overflow: 'hidden' }}>
      <Img
        src={staticFile(mosaicImage)}
        style={{
          position: 'absolute',
          inset: 0,
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `translateX(${mapPanX.toFixed(2)}px) scale(${mapZoom.toFixed(4)})`,
          filter: 'contrast(1.16) brightness(0.92)',
        }}
      />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 52% 54%, rgba(0,0,0,0.08) 32%, rgba(0,0,0,0.68) 100%)', pointerEvents: 'none' }} />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <linearGradient id="epDualRing" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor={th.signalPrimary} />
            <stop offset="65%" stopColor="#FF9614" />
            <stop offset="100%" stopColor={th.signalSecondary} />
          </linearGradient>
          <filter id="epTactBloom" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="0" dy="0" stdDeviation="7" floodColor="#FFB018" floodOpacity="0.65" />
          </filter>
        </defs>

        {rings.map((rr, idx) => {
          const perim = 2 * Math.PI * rr;
          const rp = easeOut3((p - (0.06 + idx * 0.08)) / 0.30);
          return (
            <circle
              key={rr}
              cx={ringCx}
              cy={ringCy}
              r={rr}
              fill={rings.length === 1 ? 'rgba(255,184,0,0.14)' : 'none'}
              stroke={idx % 2 === 0 ? 'url(#epDualRing)' : th.signalSecondary}
              strokeWidth={idx === 0 ? 6 : 3.5}
              strokeDasharray={perim}
              strokeDashoffset={perim * (1 - rp)}
              filter="url(#epTactBloom)"
            />
          );
        })}

        <circle cx={ringCx} cy={ringCy} r={12} fill={th.dangerCrimson} opacity={ringDraw} />

        {/* Primary Callout */}
        <g opacity={ringDraw}>
          <text x={primaryCallout.x} y={primaryCallout.y} fill={th.signalPrimary} stroke="#060A12" strokeWidth={6} paintOrder="stroke" fontFamily={F_DISP} fontWeight={700} fontSize={40}>
            {primaryCallout.title}
          </text>
          <text x={primaryCallout.x} y={primaryCallout.y + 38} fill="#FFFFFF" stroke="#060A12" strokeWidth={5} paintOrder="stroke" fontFamily={F_COND} fontWeight={700} fontSize={28}>
            {primaryCallout.sub}
          </text>
        </g>

        {/* Secondary Callout */}
        <g opacity={secDraw}>
          <text x={secondaryCallout.x} y={secondaryCallout.y} fill={th.signalSecondary} stroke="#060A12" strokeWidth={6} paintOrder="stroke" fontFamily={F_DISP} fontWeight={700} fontSize={40}>
            {secondaryCallout.title}
          </text>
          <text x={secondaryCallout.x} y={secondaryCallout.y + 38} fill="#FFFFFF" stroke="#060A12" strokeWidth={5} paintOrder="stroke" fontFamily={F_COND} fontWeight={700} fontSize={28}>
            {secondaryCallout.sub}
          </text>
        </g>
      </svg>

      {/* Bold Yellow Title Top-Left */}
      <div style={{ position: 'absolute', left: 86, top: 72, fontFamily: F_DISP, fontWeight: 700, fontSize: 66, color: th.signalPrimary, lineHeight: 1.0, textShadow: '0 4px 18px rgba(0,0,0,0.88)' }}>
        {title}
      </div>

      {/* Step-5 Still 11 Top-Right Point Counter */}
      <div
        style={{
          position: 'absolute',
          right: 58,
          top: 56,
          width: 506,
          height: 120,
          backgroundColor: th.darkCardBg,
          borderRadius: 14,
          padding: '16px 26px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          boxShadow: '0 10px 28px rgba(0,0,0,0.58)',
        }}
      >
        <div style={{ textAlign: 'right', fontFamily: F_DISP, fontWeight: 700, fontSize: 38, color: th.signalPrimary, lineHeight: 1.0 }}>
          {counterBig}
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
          <span style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 30, color: '#FF8C14' }}>{counterIdx}</span>
          <span style={{ fontFamily: F_COND, fontWeight: 600, fontSize: 28, color: '#FFFFFF', letterSpacing: '0.06em' }}>{counterSub}</span>
        </div>
      </div>

      <div style={{ position: 'absolute', left: 86, bottom: 38, fontFamily: F_SANS, fontSize: 20, color: 'rgba(255,255,255,0.68)' }}>
        {credit}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 6. V2D05_StarryScoreboardScene (Step-5 2D-05 Starry Mission Scoreboard)
// ============================================================================
const SCORE_STARS = Array.from({ length: 140 }).map((_, i) => {
  const s1 = Math.sin(i * 91.7 + 12.3) * 43758.5453;
  const s2 = Math.sin(i * 193.1 + 45.9) * 29481.1234;
  const s3 = Math.sin(i * 311.3 + 77.1) * 19483.7711;
  return {
    x: (s1 - Math.floor(s1)) * 1920,
    y: (s2 - Math.floor(s2)) * 1080,
    r: 0.8 + (s3 - Math.floor(s3)) * 1.6,
    op: 0.18 + (s3 - Math.floor(s3)) * 0.48,
  };
});

export interface ScoreboardRowSpec {
  year: string;
  agency: 'NASA' | 'ESA';
  mission: string;
  detail: string;
  status: 'done' | 'active';
  enterP: number;
}

export const V2D05_StarryScoreboardScene: React.FC<{
  activeDurS: number;
  title: string;
  rows: ScoreboardRowSpec[];
  theme?: BrandThemeId;
}> = ({ activeDurS, title, rows, theme = DEFAULT_BRAND_THEME }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);

  const starDrift = t * 32.0;
  const boardZoom = 1.0 + interpolate(t, [0, 18], [0, 0.048], { extrapolateRight: 'clamp' });
  const dimOthers = interpolate(p, [0.45, 0.72], [0.92, 0.32], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const activePulse = 1.0 + 0.05 * Math.sin(t * 4.0);

  assertSceneClearance(
    'V2D05_StarryScoreboardScene',
    [
      { id: 'title', x: 92, y: 68, w: 960, h: 78 },
      { id: 'legend', x: 1340, y: 74, w: 480, h: 64 },
    ],
    [],
    24,
    20
  );

  return (
    <AbsoluteFill style={{ backgroundColor: th.blueprintNavy, overflow: 'hidden' }}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0, transform: `scale(${boardZoom.toFixed(4)})`, transformOrigin: '50% 54%' }}>
        {SCORE_STARS.map((s, idx) => (
          <circle
            key={idx}
            cx={(s.x + starDrift * (0.4 + (idx % 3) * 0.25)) % 1920}
            cy={s.y}
            r={s.r}
            fill="#BFD8FF"
            opacity={s.op * (0.72 + 0.28 * Math.sin(t * 2.5 + idx))}
          />
        ))}

        {/* Legend Top-Right */}
        <g transform="translate(1380, 108)">
          <circle cx={0} cy={0} r={22} fill={th.signalSecondary} />
          <polyline points="-10,1 -2,9 11,-8" fill="none" stroke="#06132B" strokeWidth={4.5} strokeLinecap="round" strokeLinejoin="round" />
          <text x={34} y={9} fill="#FFFFFF" fontFamily={F_COND} fontWeight={700} fontSize={26}>FLYBY</text>
          <circle cx={192} cy={0} r={22} fill="none" stroke={th.signalPrimary} strokeWidth={3.5} strokeDasharray="7 5" />
          <text x={192} y={9} textAnchor="middle" fill={th.signalPrimary} fontFamily={F_DISP} fontWeight={700} fontSize={24}>O</text>
          <text x={228} y={9} fill={th.signalPrimary} fontFamily={F_COND} fontWeight={700} fontSize={26}>PERMANENT ORBIT</text>
        </g>

        {rows.map((r, idx) => {
          const yCenter = 250 + idx * 155;
          const enter = easeOut3((p - r.enterP) / 0.14);
          const isAct = r.status === 'active';
          const rowOp = enter * (isAct ? 1.0 : dimOthers);
          return (
            <g key={r.mission} opacity={rowOp}>
              {/* Agency Badge Circle */}
              <circle cx={130} cy={yCenter} r={34} fill={r.agency === 'ESA' ? '#003247' : '#0B3D91'} stroke={isAct ? th.signalPrimary : '#FFFFFF'} strokeWidth={2.5} />
              <text x={130} y={yCenter + 9} textAnchor="middle" fill="#FFFFFF" fontFamily={F_DISP} fontWeight={700} fontSize={24}>
                {r.agency}
              </text>

              <text x={200} y={yCenter + 12} fill={isAct ? th.signalPrimary : th.signalSecondary} fontFamily={F_DISP} fontWeight={700} fontSize={44}>
                {r.year}
              </text>
              <text x={345} y={yCenter + 12} fill={isAct ? th.signalPrimary : '#FFFFFF'} fontFamily={F_DISP} fontWeight={700} fontSize={46}>
                {r.mission}
              </text>
              <text x={820} y={yCenter + 10} fill="#FFFFFF" fontFamily={F_SANS} fontWeight={500} fontSize={28} opacity={0.92}>
                {r.detail}
              </text>

              {/* Status Badge Right */}
              <g transform={`translate(1785, ${yCenter}) scale(${isAct ? activePulse.toFixed(3) : '1'}) translate(-1785, ${-yCenter})`}>
                {isAct ? (
                  <>
                    <circle cx={1785} cy={yCenter} r={30} fill="none" stroke={th.signalPrimary} strokeWidth={4} strokeDasharray="8 6" />
                    <circle cx={1785} cy={yCenter} r={14} fill={th.signalPrimary} />
                  </>
                ) : (
                  <>
                    <circle cx={1785} cy={yCenter} r={28} fill={th.signalSecondary} />
                    <polyline points={`${1785 - 11},${yCenter + 1} ${1785 - 2},${yCenter + 10} ${1785 + 13},${yCenter - 9}`} fill="none" stroke="#06132B" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
                  </>
                )}
              </g>
            </g>
          );
        })}
      </svg>

      <div style={{ position: 'absolute', left: 92, top: 68, fontFamily: F_DISP, fontWeight: 700, fontSize: 64, color: th.signalPrimary, lineHeight: 1.0 }}>
        {title}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 7. V2D06_FloatingPaperScene (Step-5 2D-06 Physical 3D Paper Over Blueprint Grid)
// ============================================================================
export const V2D06_FloatingPaperScene: React.FC<{
  activeDurS: number;
  journalHeader: string;
  dateLabel: string;
  paperTitle: string;
  authors: string;
  leadBefore: string;
  highlight1: string;
  midText: string;
  highlight2: string;
  trailText: string;
  doiFooter: string;
  theme?: BrandThemeId;
}> = ({
  activeDurS,
  journalHeader,
  dateLabel,
  paperTitle,
  authors,
  leadBefore,
  highlight1,
  midText,
  highlight2,
  trailText,
  doiFooter,
  theme = DEFAULT_BRAND_THEME,
}) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);

  const camScale = 1.0 + interpolate(t, [0, 16], [0, 0.065], { extrapolateRight: 'clamp' });
  const rotY = interpolate(t, [0, 16], [-5.2, -1.8], { extrapolateRight: 'clamp' });
  const hi1 = easeOut3((p - 0.14) / 0.24);
  const hi2 = easeOut3((p - 0.48) / 0.24);
  const gx = (t * 14.0) % 84;
  const gy = (t * 9.0) % 84;

  assertSceneClearance(
    'V2D06_FloatingPaperScene',
    [{ id: 'paper_sheet', x: 260, y: 112, w: 1400, h: 846 }],
    [],
    24,
    20
  );

  const hlSpan = (pct: number, rgba: string): React.CSSProperties => ({
    fontWeight: 700,
    padding: '2px 6px',
    backgroundImage: `linear-gradient(to right, ${rgba}, ${rgba})`,
    backgroundRepeat: 'no-repeat',
    backgroundSize: `${(pct * 100).toFixed(2)}% 100%`,
    WebkitBoxDecorationBreak: 'clone',
    boxDecorationBreak: 'clone',
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: th.blueprintNavy,
        backgroundImage:
          'linear-gradient(to right, rgba(88, 166, 255, 0.24) 1px, transparent 1px), linear-gradient(to bottom, rgba(88, 166, 255, 0.24) 1px, transparent 1px)',
        backgroundSize: '84px 84px',
        backgroundPosition: `${gx.toFixed(1)}px ${gy.toFixed(1)}px`,
        perspective: 1400,
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 270,
          top: 120,
          width: 1380,
          height: 830,
          backgroundColor: '#F6F4EE',
          boxShadow: '0 32px 90px rgba(0,0,0,0.78)',
          transform: `scale(${camScale.toFixed(4)}) rotateX(5.5deg) rotateY(${rotY.toFixed(2)}deg) rotateZ(-1.3deg)`,
          padding: '56px 82px',
          color: '#18181A',
          fontFamily: F_SERIF,
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', borderBottom: '3px solid #18181A', paddingBottom: 14 }}>
          <span style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 36, letterSpacing: '0.06em', color: '#9E142C' }}>
            {journalHeader}
          </span>
          <span style={{ fontFamily: F_COND, fontWeight: 600, fontSize: 28, color: '#42424A' }}>
            {dateLabel}
          </span>
        </div>

        <div style={{ fontSize: 50, fontWeight: 700, lineHeight: 1.15, marginTop: 30, color: '#111114' }}>
          {paperTitle}
        </div>
        <div style={{ fontSize: 25, color: '#4E4E56', marginTop: 16, fontStyle: 'italic' }}>
          {authors}
        </div>

        <p style={{ marginTop: 34, fontSize: 35, lineHeight: 1.6, color: '#1E1E24' }}>
          {leadBefore}
          <span style={hlSpan(hi1, 'rgba(255, 42, 84, 0.30)')}>{highlight1}</span>
          {midText}
          <span style={hlSpan(hi2, 'rgba(255, 184, 0, 0.42)')}>{highlight2}</span>
          {trailText}
        </p>

        <div style={{ marginTop: 36, paddingTop: 20, borderTop: '1.5px solid rgba(24,24,26,0.18)', fontSize: 22, color: 'rgba(28,28,34,0.48)' }}>
          {doiFooter}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 8. V2D08_VintageArchiveScene (Step-5 2D-08 Off-White Historical Paper Era)
// ============================================================================
export const V2D08_VintageArchiveScene: React.FC<{
  activeDurS: number;
  title: string;
  eraRange: string;
  photoSrc: string;
  photoCaption: string;
  milestones: { yr: string; title: string; sub: string; isKey?: boolean }[];
  theme?: BrandThemeId;
}> = ({ activeDurS, title, eraRange, photoSrc, photoCaption, milestones, theme = DEFAULT_BRAND_THEME }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const { t, p } = activeProgress(frame, activeDurS);
  const push = 1.0 + interpolate(t, [0, 16], [0, 0.048], { extrapolateRight: 'clamp' });

  assertSceneClearance(
    'V2D08_VintageArchiveScene',
    [
      { id: 'era_title', x: 112, y: 88, w: 1696, h: 92 },
      { id: 'archival_photo', x: 112, y: 244, w: 560, h: 620 },
      { id: 'ink_timeline', x: 764, y: 244, w: 1044, h: 640 },
    ],
    [],
    24,
    20
  );

  return (
    <AbsoluteFill style={{ backgroundColor: '#161411', overflow: 'hidden' }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `scale(${push.toFixed(4)})`,
          backgroundColor: th.vintagePaper,
          backgroundImage:
            'radial-gradient(circle at 20% 25%, rgba(120,105,82,0.09) 0%, transparent 45%), radial-gradient(circle at 80% 75%, rgba(95,82,62,0.11) 0%, transparent 50%)',
        }}
      >
        <div style={{ position: 'absolute', left: 112, right: 112, top: 88, borderBottom: '2.5px solid #1E1C18', paddingBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
          <div style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 66, color: '#171512', letterSpacing: '0.02em' }}>{title}</div>
          <div style={{ fontFamily: F_COND, fontWeight: 700, fontSize: 40, color: '#9E182E', letterSpacing: '0.08em' }}>{eraRange}</div>
        </div>

        <div style={{ position: 'absolute', left: 112, top: 244, width: 560 }}>
          <div style={{ width: 560, height: 540, border: '3px solid #1E1C18', overflow: 'hidden', backgroundColor: '#12100E' }}>
            <Img src={staticFile(photoSrc)} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'sepia(0.22) contrast(1.08)', transform: `scale(${(1.02 + t * 0.008).toFixed(4)})` }} />
          </div>
          <div style={{ marginTop: 18, fontFamily: F_COND, fontWeight: 700, fontSize: 32, color: '#1C1814', letterSpacing: '0.06em' }}>
            {photoCaption}
          </div>
        </div>

        <div style={{ position: 'absolute', left: 760, right: 112, top: 248, borderLeft: '3px solid #1E1C18', paddingLeft: 42, display: 'flex', flexDirection: 'column', gap: 40 }}>
          {milestones.map((m, idx) => {
            const op = easeOut3((p - idx * 0.16) / 0.18);
            return (
              <div key={m.yr} style={{ display: 'flex', gap: 32, alignItems: 'flex-start', opacity: op, transform: `translateX(${((1 - op) * 24).toFixed(1)}px)` }}>
                <span
                  style={{
                    fontFamily: F_DISP,
                    fontWeight: 700,
                    fontSize: 42,
                    minWidth: 118,
                    textAlign: 'center',
                    padding: m.isKey ? '2px 12px' : '2px 0px',
                    backgroundColor: m.isKey ? '#A61932' : 'transparent',
                    color: m.isKey ? '#FFFFFF' : '#4E463A',
                    borderRadius: m.isKey ? 4 : 0,
                  }}
                >
                  {m.yr}
                </span>
                <div>
                  <div style={{ fontFamily: F_DISP, fontWeight: 700, fontSize: 44, color: '#141210', lineHeight: 1.06 }}>{m.title}</div>
                  <div style={{ fontFamily: F_SERIF, fontSize: 29, color: '#24201A', marginTop: 6, lineHeight: 1.28 }}>{m.sub}</div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};
