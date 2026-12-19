/**
 * chart: a bar chart whose bars grow one by one on cues (kind "bars": upright bars, names under them, values
 * counting up above them), or a range chart (kind "range": one row per estimate, a horizontal bar from min to max,
 * a dot for a single value, an arrow from an earlier estimate `was` to the new one, the name under the bar).
 * Chosen bars are lemon yellow (`highlight`), the rest Physics Purple. Bars are shaded top to bottom like the 3D
 * (lesson 5: no flat shapes), on the dark navy ground, with a slow push so the frame always moves.
 * No SVG filters on lines (lesson 7); the glow behind a yellow bar is a blurred rectangle with a wide filter region.
 * Deterministic: a pure function of the frame time.
 */
import React from 'react';
import { AbsoluteFill, interpolate, staticFile } from 'remotion';
import { GH, GW, GlobeStars } from '../episodes/dc02_mercury/MercuryGlobe';
import { evalStars } from './GlobeShot';
import { EASES, clamp, type ShotCtx } from './time';
import type { ChartBarSpec, ChartShot as ChartShotSpec } from './types';
import { COND, CREDIT_FONT, Decor, LEMON, MONO, Overlay } from './ui';

const NAVY = 'radial-gradient(ellipse at 50% 40%, #0c1e3a 0%, #07152c 50%, #030a17 100%)';
const PURPLE = ['#7c66ea', '#3d2b98'];
const YELLOW = ['#f3f86e', '#b8c11c'];
const WHITE_TXT = 'rgba(255,255,255,0.88)';

/** Colours per theme. "dark" is the original navy chart (values unchanged); "light" is the bright card (2026-12-18,
 * picture v3: a light background with dark text for at least a third of the charts). */
type Pal = {
  axis: string; tick: string; label: string; text: string; textHl: string; sub: string; stroke: string; name: string;
  yellow: string[]; outline: string | null; heading: string; bar: string[];
};
const PAL_DARK: Pal = {
  axis: '#FFFFFF', tick: 'rgba(255,255,255,0.55)', label: 'rgba(255,255,255,0.78)', text: '#e8ecf4', textHl: LEMON,
  sub: 'rgba(255,255,255,0.6)', stroke: '#000', name: '#d4dae6', yellow: YELLOW, outline: null, heading: LEMON, bar: PURPLE,
};
const PAL_LIGHT: Pal = {
  axis: '#1d1b24', tick: 'rgba(29,27,36,0.62)', label: 'rgba(29,27,36,0.8)', text: '#1d1b24', textHl: '#7a5a00',
  sub: 'rgba(29,27,36,0.62)', stroke: '#ffffff', name: '#1d1b24', yellow: ['#ffd23f', '#e0a400'], outline: 'rgba(29,27,36,0.45)',
  heading: '#1d1b24', bar: PURPLE,
};
/** "accent" (picture v3.1): a saturated deep purple card with white and yellow text, like the references' purple size
 * charts (the v3 check read the cream "light" card as a lecture slide). Bars are pale lavender, highlights yellow. */
const PAL_ACCENT: Pal = {
  axis: '#FFFFFF', tick: 'rgba(255,255,255,0.75)', label: 'rgba(255,255,255,0.92)', text: '#ffffff', textHl: LEMON,
  sub: 'rgba(255,255,255,0.78)', stroke: '#1c0d55', name: '#ffffff', yellow: YELLOW, outline: null, heading: LEMON,
  bar: ['#f6f3ff', '#b9a9ff'],
};
const ACCENT_BG = 'radial-gradient(ellipse at 30% 25%, #5b3cd8 0%, #3b20a0 55%, #22106a 100%)';
const LIGHT_BG = 'radial-gradient(ellipse at 30% 25%, #fbf8f1 0%, #f1ece1 55%, #e4ddcf 100%)';
const palOf = (spec: ChartShotSpec): Pal => (spec.theme === 'light' ? PAL_LIGHT : spec.theme === 'accent' ? PAL_ACCENT : PAL_DARK);
// "blueprint" (picture v3.2): the dark navy chart with a thin drifting grid and a soft glow; purple and yellow stay accents
const BLUEPRINT_BG = 'radial-gradient(ellipse at 45% 40%, #10284a 0%, #0a1a33 50%, #050c1a 100%)';
const bgOf = (spec: ChartShotSpec): string | null =>
  spec.theme === 'light' ? LIGHT_BG : spec.theme === 'accent' ? ACCENT_BG : spec.theme === 'blueprint' ? BLUEPRINT_BG : null;

/** A thin blueprint grid that drifts slowly (a parallax layer under the chart), with a soft central glow. */
export const BlueprintGrid: React.FC<{ ctx: ShotCtx; rate?: number }> = ({ ctx, rate = 14 }) => {
  const d = (ctx.t - ctx.start) * rate;
  const minor = 48;
  const major = 192;
  const ox = ((d % major) + major) % major;
  const oy = (((d * 0.6) % major) + major) % major;
  const lines: React.ReactNode[] = [];
  for (let x = -major; x <= GW + major; x += minor) {
    const X = x + ox;
    const isMajor = Math.round((x + major) / minor) % 4 === 0;
    lines.push(<line key={`x${x}`} x1={X} y1={0} x2={X} y2={GH} stroke="#7fb2ff" strokeOpacity={isMajor ? 0.16 : 0.06} strokeWidth={isMajor ? 1.5 : 1} />);
  }
  for (let y = -major; y <= GH + major; y += minor) {
    const Y = y + oy;
    const isMajor = Math.round((y + major) / minor) % 4 === 0;
    lines.push(<line key={`y${y}`} x1={0} y1={Y} x2={GW} y2={Y} stroke="#7fb2ff" strokeOpacity={isMajor ? 0.16 : 0.06} strokeWidth={isMajor ? 1.5 : 1} />);
  }
  return (
    <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0 }}>
      <defs>
        <radialGradient id={`${ctx.uid}-bpglow`} cx="50%" cy="45%" r="60%">
          <stop offset="0%" stopColor="#3d7bd8" stopOpacity={0.18} />
          <stop offset="100%" stopColor="#3d7bd8" stopOpacity={0} />
        </radialGradient>
      </defs>
      {lines}
      <rect x={0} y={0} width={GW} height={GH} fill={`url(#${ctx.uid}-bpglow)`} />
    </svg>
  );
};

/** A scale object over a bar: a shaded disc (a planet), a mountain or an ocean trench. */
const Marker: React.FC<{ m: NonNullable<ChartBarSpec['marker']>; cx: number; cy: number; id: string }> = ({ m, cx, cy, id }) => {
  const r = m.r ?? 34;
  const col = m.color ?? '#9a9aa2';
  if ((m.kind ?? 'disc') === 'disc') {
    // v3.3 (DC-02 side-by-side: "generic marbles, Earth without continents, Saturn without rings"): a real disc photo
    // (`image`, a PNG with alpha), cloud bands (`bands`, colours top to bottom) and a ring (`ring`, its colour)
    const ringPath = (half: 'back' | 'front') => {
      const rx = r * 2.05;
      const ry = r * 0.42;
      // the back half is the part of the ellipse above the centre line, the front half the part below
      return half === 'back'
        ? `M${cx - rx},${cy} A${rx},${ry} 0 0 1 ${cx + rx},${cy}`
        : `M${cx - rx},${cy} A${rx},${ry} 0 0 0 ${cx + rx},${cy}`;
    };
    const ring = (half: 'back' | 'front') =>
      m.ring ? (
        <g transform={`rotate(-14 ${cx} ${cy})`}>
          <path d={ringPath(half)} fill="none" stroke={m.ring} strokeWidth={r * 0.3} strokeOpacity={half === 'back' ? 0.55 : 0.9} />
          <path d={ringPath(half)} fill="none" stroke="#000000" strokeWidth={r * 0.05} strokeOpacity={0.35} />
        </g>
      ) : null;
    const flat = !m.image && !m.bands; // the original shaded marble, unchanged
    return (
      <g>
        <defs>
          <radialGradient id={id} cx="38%" cy="34%" r="70%">
            <stop offset="0%" stopColor="#ffffff" stopOpacity={flat ? 0.55 : 0.18} />
            <stop offset="35%" stopColor={col} stopOpacity={flat ? 1 : 0} />
            <stop offset="100%" stopColor="#000000" stopOpacity={flat ? 0.85 : 0.6} />
          </radialGradient>
          <clipPath id={`${id}-clip`}>
            <circle cx={cx} cy={cy} r={r} />
          </clipPath>
        </defs>
        {ring('back')}
        {m.image ? (
          <image href={staticFile(m.image)} x={cx - r} y={cy - r} width={2 * r} height={2 * r} preserveAspectRatio="xMidYMid slice"
            clipPath={`url(#${id}-clip)`} />
        ) : (
          <circle cx={cx} cy={cy} r={r} fill={col} />
        )}
        {m.bands ? (
          <g clipPath={`url(#${id}-clip)`}>
            {m.bands.map((c, k) => {
              const n = m.bands!.length;
              const y0 = cy - r + (2 * r * k) / n;
              return <rect key={k} x={cx - r} y={y0} width={2 * r} height={(2 * r) / n + 0.5} fill={c} />;
            })}
          </g>
        ) : null}
        <circle cx={cx} cy={cy} r={r} fill={`url(#${id})`} />
        {ring('front')}
      </g>
    );
  }
  if (m.kind === 'mountain') {
    return (
      <g>
        <path d={`M${cx - r * 1.3},${cy + r} L${cx - r * 0.1},${cy - r} L${cx + r * 1.3},${cy + r} Z`} fill={col} />
        <path d={`M${cx - r * 0.42},${cy - r * 0.35} L${cx - r * 0.1},${cy - r} L${cx + r * 0.3},${cy - r * 0.3} L${cx},${cy - r * 0.45} Z`} fill="#ffffff" />
      </g>
    );
  }
  return (
    <g>
      <rect x={cx - r * 1.3} y={cy - r} width={r * 2.6} height={r * 0.5} fill="#5fa3d9" />
      <path d={`M${cx - r * 1.3},${cy - r * 0.5} L${cx},${cy + r} L${cx + r * 1.3},${cy - r * 0.5} Z`} fill={col} />
    </g>
  );
};

/** 1,234.5 with a fixed number of decimals (no locale: the same on every machine). */
export const fmt = (v: number, decimals = 0) => {
  const s = Math.abs(v).toFixed(decimals);
  const [i, f] = s.split('.');
  const withCommas = i.replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  return `${v < 0 ? '-' : ''}${withCommas}${f ? `.${f}` : ''}`;
};

/** Decimals a number needs (up to 2): 5429 -> 0, 2.7 -> 1. Used when the shot does not set `decimals`. */
const decOf = (v: number) => {
  for (let d = 0; d < 2; d++) if (Math.abs(v * 10 ** d - Math.round(v * 10 ** d)) < 1e-6) return d;
  return 2;
};

/** The smallest 1, 2 or 5 x 10^k step that covers the top value in six steps or fewer. */
const niceAxis = (lo: number, hi: number) => {
  const span = Math.max(1e-9, hi - lo);
  for (let p = Math.floor(Math.log10(span)) - 2; p < 20; p++) {
    for (const m of [1, 2, 5]) {
      const step = m * 10 ** p;
      const n = Math.ceil(span / step - 1e-9);
      if (n <= 6) {
        const max = lo + n * step;
        return { max, ticks: Array.from({ length: n + 1 }, (_, i) => +(lo + i * step).toFixed(10)) };
      }
    }
  }
  return { max: hi, ticks: [lo, hi] };
};

const mixHex = (a: string, b: string, k: number) => {
  const p = (h: string) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16));
  const x = p(a);
  const y = p(b);
  return `rgb(${x.map((c, i) => Math.round(c + (y[i] - c) * k)).join(',')})`;
};

type BarState = { b: ChartBarSpec; at: number; g: number; hl: number; show: number };

const barStates = (ctx: ShotCtx, spec: ChartShotSpec): BarState[] => {
  const grow = spec.grow ?? 0.6;
  const stagger = spec.stagger ?? 0.35;
  // picture v3.2: a populated chart still moves: every bar eases from `settle` (e.g. 0.85) to full over the first 1.2 s
  const settle = spec.settle === undefined ? 1 : interpolate(ctx.t, [ctx.start, ctx.start + 1.2], [spec.settle, 1], { ...clamp, easing: EASES.outCubic });
  return spec.bars.map((b, i) => {
    const at = b.at === undefined ? ctx.start + 0.4 + i * stagger : ctx.T(b.at);
    const g = settle * interpolate(ctx.t, [at, at + grow], [0, 1], { ...clamp, easing: EASES.outCubic });
    const hl = b.highlight ? 1 : b.highlightAt !== undefined ? ctx.pop(b.highlightAt, 0.3) : 0;
    return { b, at, g, hl, show: ctx.pop(at, 0.3) };
  });
};

const Grad: React.FC<{ id: string; c: string[] }> = ({ id, c }) => (
  <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stopColor={c[0]} />
    <stop offset="100%" stopColor={c[1]} />
  </linearGradient>
);
const GradH: React.FC<{ id: string; c: string[] }> = ({ id, c }) => (
  <linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stopColor={c[0]} />
    <stop offset="55%" stopColor={mixHex(c[0], c[1], 0.45)} />
    <stop offset="100%" stopColor={c[1]} />
  </linearGradient>
);

// A bar with rounded top corners (upright) or rounded ends (horizontal).
const topRounded = (x: number, y: number, w: number, h: number, r: number) => {
  const rr = Math.min(r, w / 2, h);
  return `M${x},${y + h} L${x},${y + rr} Q${x},${y} ${x + rr},${y} L${x + w - rr},${y} Q${x + w},${y} ${x + w},${y + rr} L${x + w},${y + h} Z`;
};

const UprightBars: React.FC<{ ctx: ShotCtx; spec: ChartShotSpec; states: BarState[]; area: number[]; lo: number; hi: number; ticks: number[] }> = ({
  ctx, spec, states, area, lo, hi, ticks,
}) => {
  const P = palOf(spec);
  const [x, y, w, h] = area;
  const n = states.length;
  const slot = w / n;
  const bw = Math.min(slot * 0.58, 150);
  const yOf = (v: number) => y + h - ((v - lo) / (hi - lo)) * h;
  const id = ctx.uid;
  return (
    <>
      <defs>
        <Grad id={`${id}-pu`} c={P.bar} />
        <Grad id={`${id}-ye`} c={P.yellow} />
      </defs>
      {/* short tick marks on the axis, no gridlines across the plot: a gridline would run through the value labels */}
      <line x1={x} y1={y + h} x2={x} y2={yOf(hi)} stroke={P.axis} strokeOpacity={0.35} strokeWidth={2} />
      {ticks.map((tv, i) => (
        <g key={`t${i}`}>
          <line x1={x - 10} y1={yOf(tv)} x2={x} y2={yOf(tv)} stroke={P.axis} strokeOpacity={0.45} strokeWidth={2} />
          <text x={x - 22} y={yOf(tv) + 9} textAnchor="end" fill={P.tick} fontFamily={MONO} fontSize={26}>{fmt(tv, spec.decimals ?? Math.max(...ticks.map(decOf)))}</text>
        </g>
      ))}
      <line x1={x} y1={y + h} x2={x + w} y2={y + h} stroke={P.axis} strokeOpacity={0.55} strokeWidth={3} />
      {spec.axisLabel ? (
        <text x={x - 22} y={y - 46} fill={P.label} fontFamily={MONO} fontSize={30}>{spec.axisLabel}</text>
      ) : null}
      {states.map((s, i) => {
        const cx = x + slot * (i + 0.5);
        const full = Math.max(0, yOf(lo) - yOf(s.b.value ?? lo));
        const hb = full * s.g;
        const top = y + h - hb;
        const valTxt = s.b.valueText ?? `${fmt((s.b.value ?? 0) * s.g, spec.decimals ?? decOf(s.b.value ?? 0))}${spec.unit ?? ''}`;
        const valO = interpolate(s.g, [0.1, 0.4], [0, 1], clamp);
        const txtCol = mixHex(P.text, P.textHl, s.hl);
        const mk = s.b.marker;
        const mr = mk ? (mk.r ?? 34) : 0;
        const valY = mk ? top - 40 - 2 * mr : top - 20;
        return (
          <g key={i}>
            {hb > 0.5 ? (
              <>
                {s.hl > 0 ? (
                  <rect x={cx - bw / 2 - 6} y={top - 6} width={bw + 12} height={hb + 6} fill={LEMON} opacity={0.3 * s.hl} filter="url(#pgSoft14)" />
                ) : null}
                <path d={topRounded(cx - bw / 2, top, bw, hb, 8)} fill={`url(#${id}-pu)`} />
                {s.hl > 0 ? <path d={topRounded(cx - bw / 2, top, bw, hb, 8)} fill={`url(#${id}-ye)`} opacity={s.hl} /> : null}
                {P.outline ? <path d={topRounded(cx - bw / 2, top, bw, hb, 8)} fill="none" stroke={P.outline} strokeWidth={2} /> : null}
                <line x1={cx - bw / 2 + 6} y1={top + 2} x2={cx + bw / 2 - 6} y2={top + 2} stroke="#FFFFFF" strokeOpacity={0.45} strokeWidth={3} />
              </>
            ) : null}
            {spec.sweep && hb > 0.5 ? (
              (() => {
                const period = 3.2;
                const ph = (((ctx.t - ctx.start) / period) % 1 + 1) % 1;
                const sy = y + h - ph * (h + 160);
                const yy0 = Math.max(top, sy - 70);
                const yy1 = Math.min(y + h, sy + 70);
                return yy1 > yy0 ? <rect x={cx - bw / 2} y={yy0} width={bw} height={yy1 - yy0} fill="#ffffff" opacity={0.16} filter="url(#pgSoft6)" /> : null;
              })()
            ) : null}
            {mk ? (
              <g opacity={valO}>
                <Marker m={mk} cx={cx} id={`${id}-mk${i}`}
                  cy={top - 22 - mr + (spec.float ? spec.float * Math.sin((2 * Math.PI * (ctx.t - ctx.start)) / 4.2 + i * 1.3) : 0)} />
              </g>
            ) : null}
            <text x={cx} y={valY} textAnchor="middle" fill={txtCol} fontFamily={MONO} fontWeight={500} fontSize={36} opacity={valO}
              stroke={P.stroke} strokeWidth={4} style={{ paintOrder: 'stroke' }}>{valTxt}</text>
            <text x={cx} y={y + h + 50} textAnchor="middle" fill={txtCol} fontFamily={MONO} fontWeight={500} fontSize={32} opacity={s.show}>{s.b.name}</text>
            {s.b.sub ? (
              <text x={cx} y={y + h + 86} textAnchor="middle" fill={P.sub} fontFamily={CREDIT_FONT} fontSize={24} opacity={s.show}>{s.b.sub}</text>
            ) : null}
          </g>
        );
      })}
    </>
  );
};

const RangeBars: React.FC<{ ctx: ShotCtx; spec: ChartShotSpec; states: BarState[]; area: number[]; lo: number; hi: number; ticks: number[] }> = ({
  ctx, spec, states, area, lo, hi, ticks,
}) => {
  const P = palOf(spec);
  const [x, y, w, h] = area;
  const n = states.length;
  const rowH = h / n;
  const bh = Math.min(44, rowH * 0.34);
  const xOf = (v: number) => x + ((v - lo) / (hi - lo)) * w;
  const id = ctx.uid;
  const dec = (v: number) => spec.decimals ?? decOf(v);
  const tickDec = spec.decimals ?? Math.max(...ticks.map(decOf));
  const unit = spec.unit ?? '';
  const valSize = 36;
  const nameSize = 28;
  return (
    <>
      <defs>
        <GradH id={`${id}-pu`} c={P.bar} />
        <GradH id={`${id}-ye`} c={P.yellow} />
      </defs>
      {ticks.map((tv, i) => (
        <g key={`t${i}`}>
          <line x1={xOf(tv)} y1={y + h} x2={xOf(tv)} y2={y + h + 10} stroke={P.axis} strokeOpacity={0.45} strokeWidth={2} />
          <text x={xOf(tv)} y={y + h + 40} textAnchor="middle" fill={P === PAL_DARK ? 'rgba(255,255,255,0.6)' : P.tick} fontFamily={MONO} fontSize={28}>{fmt(tv, tickDec)}</text>
        </g>
      ))}
      <line x1={x} y1={y + h} x2={x + w} y2={y + h} stroke={P.axis} strokeOpacity={0.55} strokeWidth={3} />
      {spec.axisLabel ? (
        <text x={x + w} y={y + h + 86} textAnchor="end" fill={P.label} fontFamily={MONO} fontSize={30}>{spec.axisLabel}</text>
      ) : null}
      {states.map((s, i) => {
        const b = s.b;
        const cy = y + rowH * (i + 0.32);
        const isPoint = b.min === undefined || b.max === undefined;
        const v0 = isPoint ? (b.was ?? b.value ?? lo) : (b.min as number);
        const v1 = isPoint ? (b.value ?? v0) : (b.max as number);
        const xa = xOf(v0);
        const xb = xa + (xOf(v1) - xa) * s.g;
        const fillU = `url(#${id}-pu)`;
        const fillY = `url(#${id}-ye)`;
        const txtCol = mixHex(P.text, P.textHl, s.hl);
        const text = b.valueText ?? (isPoint ? `${fmt(v1, dec(v1))}${unit}` : `${fmt(v0, dec(v0))} TO ${fmt(v1, dec(v1))}${unit}`);
        const tw = text.length * valSize * 0.6;
        const right = Math.max(xb, xOf(v1)) + bh * 0.6 + 22;
        const onRight = right + tw < GW - 96;
        const valX = onRight ? right : Math.min(xa, xOf(v1)) - bh * 0.6 - 22;
        const valO = interpolate(s.g, [0.75, 1], [0, 1], clamp);
        const nameW = b.name.length * nameSize * 0.6;
        const nameX = Math.max(x, Math.min(Math.min(xa, xOf(v1)) - bh / 2, x + w - nameW));
        const dotR = bh * 0.55;
        const tipX = Math.min(xb, xOf(v1) - dotR - 8); // the arrow stops at the new value's dot
        return (
          <g key={i}>
            {isPoint ? (
              <>
                {b.was !== undefined ? (
                  <g opacity={s.show}>
                    <circle cx={xa} cy={cy} r={dotR} fill="none" stroke={P.axis} strokeOpacity={0.6} strokeWidth={3} strokeDasharray="6 6" />
                    {tipX - xa > dotR + 22 ? (
                      <>
                        <line x1={xa + dotR + 4} y1={cy} x2={tipX - 4} y2={cy} stroke={txtCol} strokeWidth={5} strokeLinecap="round" />
                        <path d={`M${tipX - 18},${cy - 12} L${tipX - 2},${cy} L${tipX - 18},${cy + 12}`} fill="none" stroke={txtCol} strokeWidth={5}
                          strokeLinecap="round" strokeLinejoin="round" />
                      </>
                    ) : null}
                  </g>
                ) : null}
                {s.g > 0.92 ? (
                  <g transform={`translate(${xOf(v1)} ${cy}) scale(${interpolate(s.g, [0.92, 1], [0.3, 1], clamp)})`}>
                    {s.hl > 0 ? <circle r={dotR * 2} fill={LEMON} opacity={0.3 * s.hl} filter="url(#pgSoft14)" /> : null}
                    <circle r={dotR} fill={fillU} />
                    {s.hl > 0 ? <circle r={dotR} fill={fillY} opacity={s.hl} /> : null}
                    <circle r={dotR} fill="none" stroke={P.outline ?? '#FFFFFF'} strokeOpacity={P.outline ? 1 : 0.5} strokeWidth={2} />
                  </g>
                ) : null}
              </>
            ) : xb - xa > 0.5 ? (
              <g>
                {s.hl > 0 ? (
                  <rect x={xa - 6} y={cy - bh / 2 - 6} width={xb - xa + 12} height={bh + 12} rx={bh / 2} fill={LEMON} opacity={0.3 * s.hl} filter="url(#pgSoft14)" />
                ) : null}
                <rect x={xa} y={cy - bh / 2} width={Math.max(xb - xa, 1)} height={bh} rx={Math.min(bh / 2, (xb - xa) / 2)} fill={fillU} />
                {s.hl > 0 ? (
                  <rect x={xa} y={cy - bh / 2} width={Math.max(xb - xa, 1)} height={bh} rx={Math.min(bh / 2, (xb - xa) / 2)} fill={fillY} opacity={s.hl} />
                ) : null}
                <line x1={xa + bh / 2} y1={cy - bh / 2 + 3} x2={Math.max(xa + bh / 2, xb - bh / 2)} y2={cy - bh / 2 + 3} stroke="#FFFFFF" strokeOpacity={0.4} strokeWidth={2.5} />
              </g>
            ) : null}
            <text x={valX} y={cy + valSize * 0.35} textAnchor={onRight ? 'start' : 'end'} fill={txtCol} fontFamily={MONO} fontWeight={500} fontSize={valSize}
              opacity={valO} stroke={P.stroke} strokeWidth={4} style={{ paintOrder: 'stroke' }}>{text}</text>
            <text x={nameX} y={cy + bh / 2 + 40} fill={mixHex(P.name, P.textHl, s.hl * 0.85)} fontFamily={MONO} fontSize={nameSize} opacity={s.show}>{b.name}</text>
          </g>
        );
      })}
    </>
  );
};

/** Heading, subheading and source line drawn by the chart itself (in the theme's colours; Decor's title is lemon). */
const ChartText: React.FC<{ spec: ChartShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const P = palOf(spec);
  const card = !spec.bars.length;
  const hx = card ? GW / 2 : 120;
  const anchor = card ? 'middle' : 'start';
  const hy = card ? 470 : 150;
  return (
    <Overlay>
      {spec.heading ? (
        <text x={hx} y={hy} textAnchor={anchor} fill={P.heading} fontFamily={COND} fontWeight={800} fontSize={card ? 120 : 76}
          opacity={ctx.pop(spec.headingAt)}>{spec.heading}</text>
      ) : null}
      {spec.subheading ? (
        <text x={hx} y={hy + (card ? 90 : 56)} textAnchor={anchor} fill={P.label} fontFamily={MONO} fontWeight={500} fontSize={card ? 44 : 32}
          opacity={ctx.pop(spec.subheadingAt)}>{spec.subheading}</text>
      ) : null}
      {spec.source ? (
        <text x={120} y={1030} fill={P.sub} fontFamily={CREDIT_FONT} fontSize={24}>{spec.source}</text>
      ) : null}
    </Overlay>
  );
};

export const ChartShot: React.FC<{ spec: ChartShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  if (!spec.bars || (!spec.bars.length && !spec.heading)) throw new Error('chart needs "bars" (or a "heading" for a text card)');
  const light = spec.theme === 'light' || spec.theme === 'accent';
  const themedBg = bgOf(spec);
  if (!spec.bars.length) {
    const zc = ctx.N(spec.zoom ?? { from: 1, to: 1.06, ease: 'linear' }, 1);
    return (
      <AbsoluteFill style={{ background: spec.background ?? themedBg ?? NAVY }}>
        {spec.theme === 'blueprint' ? <BlueprintGrid ctx={ctx} /> : light ? null : <GlobeStars fade={0.35} />}
        <AbsoluteFill style={{ transform: `scale(${zc})` }}>
          <ChartText spec={spec} ctx={ctx} />
        </AbsoluteFill>
        <Decor ctx={ctx} spec={spec} />
      </AbsoluteFill>
    );
  }
  const kind = spec.kind ?? 'bars';
  if (kind !== 'bars' && kind !== 'range') throw new Error(`chart kind "${kind}": use "bars" or "range"`);
  const stars = evalStars(ctx, spec.stars, 0.35);
  const area = spec.area ?? (kind === 'bars' ? [330, 270, 1300, 560] : [300, 250, 1340, 540]);
  const vals = spec.bars.flatMap((b) => [b.value, b.min, b.max, b.was].filter((v): v is number => typeof v === 'number'));
  const lo = spec.min ?? 0;
  const auto = niceAxis(lo, Math.max(lo + 1e-9, ...vals));
  const hi = spec.max ?? auto.max;
  const ticks = spec.ticks ?? (spec.max === undefined ? auto.ticks : niceAxis(lo, hi).ticks.filter((v) => v <= hi + 1e-9));
  const z = ctx.N(spec.zoom ?? { from: 1, to: 1.035, ease: 'linear' }, 1);
  const zx = spec.zoomFocus ? spec.zoomFocus[0] : area[0] + area[2] / 2;
  const zy = spec.zoomFocus ? spec.zoomFocus[1] : area[1] + area[3] / 2;
  const states = barStates(ctx, spec);
  return (
    <AbsoluteFill style={{ background: spec.background ?? themedBg ?? NAVY }}>
      {spec.theme === 'blueprint' ? <BlueprintGrid ctx={ctx} /> : light ? null : <GlobeStars dx={stars.dx} dy={stars.dy} fade={stars.fade} />}
      <Overlay>
        <g transform={`translate(${zx} ${zy}) scale(${z}) translate(${-zx} ${-zy})`}>
          {kind === 'bars' ? (
            <UprightBars ctx={ctx} spec={spec} states={states} area={area} lo={lo} hi={hi} ticks={ticks} />
          ) : (
            <RangeBars ctx={ctx} spec={spec} states={states} area={area} lo={lo} hi={hi} ticks={ticks} />
          )}
        </g>
      </Overlay>
      {spec.heading || spec.subheading || spec.source ? <ChartText spec={spec} ctx={ctx} /> : null}
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};
