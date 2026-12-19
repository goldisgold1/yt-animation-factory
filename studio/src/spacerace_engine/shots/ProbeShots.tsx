/**
 * DC-02 v8 shot types for how the inside was measured and why it matters (2026-12-18):
 * - radarWobble: a radar dish on Earth (a real photo when given), pulses to Mercury and echoes back, the planet rocking
 *   in longitude (exaggerated, said on screen), and an inset: a solid planet's small wobble against the measured one.
 * - exoplanetCutaway: an iron-rich world by a red dwarf, cut open; or the same world beside Earth to scale.
 * - instrumentCards: 2 to 4 cards rising in on cues, each an icon, a title and one line (BepiColombo's instruments).
 * Deterministic: a pure function of the frame time.
 */
import React from 'react';
import { AbsoluteFill, interpolate, staticFile } from 'remotion';
import * as THREE from 'three';
import { GLOBE_DEFAULTS, GlobeStars, MERCURY_MAP, MERCURY_SECTION, MercuryGlobe, type SectionLook } from '../episodes/dc02_mercury/MercuryGlobe';
import { BlueprintGrid } from './ChartShot';
import { cutState } from './GlobeShot';
import { NAVY_GROUND, SunDisc } from './SpinShots';
import { EASES, clamp, type ShotCtx } from './time';
import type {
  ExoplanetCutawayShot as ExoSpec, InstrumentCardSpec, InstrumentCardsShot as CardsSpec, RadarWobbleShot as RadarSpec,
} from './types';
import { COND, CREDIT_FONT, Decor, LEMON, Label, MONO, Overlay } from './ui';

const CYAN = '#9ad8ff';

/** Sun direction (camera space) from a globe at (cx, cy) toward a light at (lx, ly) on screen. */
const lightFrom = (cx: number, cy: number, lx: number, ly: number): [number, number, number] => {
  const d = new THREE.Vector3(lx - cx, -(ly - cy), 0.4 * Math.hypot(lx - cx, ly - cy)).normalize();
  return [d.x, d.y, d.z];
};

// ---------------------------------------------------------------- radarWobble

const DishSilhouette: React.FC<{ x: number; y: number; w: number; h: number }> = ({ x, y, w, h }) => {
  const cx = x + w * 0.5;
  const base = y + h * 0.92;
  return (
    <g stroke="#cfd8e6" strokeWidth={4} fill="none" opacity={0.9}>
      <path d={`M${x + w * 0.12},${y + h * 0.42} Q${cx},${y + h * 0.88} ${x + w * 0.88},${y + h * 0.42}`} fill="rgba(200,215,235,0.18)" />
      <line x1={x + w * 0.12} y1={y + h * 0.42} x2={x + w * 0.88} y2={y + h * 0.42} strokeOpacity={0.5} />
      <line x1={cx} y1={y + h * 0.65} x2={cx} y2={y + h * 0.16} />
      <circle cx={cx} cy={y + h * 0.14} r={8} fill="#cfd8e6" />
      <path d={`M${cx - w * 0.08},${base} L${cx},${y + h * 0.66} L${cx + w * 0.08},${base} Z`} fill="rgba(200,215,235,0.25)" />
      <line x1={x} y1={base} x2={x + w} y2={base} strokeOpacity={0.5} />
    </g>
  );
};

export const RadarWobbleShot: React.FC<{ spec: RadarSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const pl = spec.planet ?? {};
  const cx = pl.cx ?? 1390;
  const cy = pl.cy ?? 470;
  const r = pl.r ?? 260;
  const amp = pl.ampDeg ?? 16;
  const period = pl.period ?? 2.6;
  if (!(period > 0)) throw new Error('radarWobble.planet.period must be above 0 s');
  const since = ctx.T(pl.since ?? '@start');
  const x = ctx.t - since;
  const env = x <= 0 ? 0 : EASES.smooth(Math.min(1, x / (period / 2)));
  const yaw = 30 + amp * env * Math.sin((2 * Math.PI * Math.max(0, x)) / period);
  const v = { ...GLOBE_DEFAULTS, cx, cy, radiusPx: r, yaw, tilt: 12, roll: 0, sun: [-0.55, 0.3, 0.78] as [number, number, number], relief: 3 };
  // the dish frame (left) and the beam from its focus to the planet's limb
  const fx = 90;
  const fy = 150;
  const [fw, fh] = spec.dish?.size ?? [560, 420];
  const src = spec.dish?.src;
  // the beam leaves the dish itself: [0.34, 0.5] of the frame is the Goldstone dish's feed in its photo (chunk check
  // 2026-12-18: at [0.72, 0.28] the beam started in the sky beside the dish); override with dish.focus
  const ff = (spec.dish as { focus?: [number, number] } | undefined)?.focus ?? (src ? [0.34, 0.5] : [0.72, 0.28]);
  const focus = { x: fx + fw * ff[0], y: fy + fh * ff[1] };
  const hit = { x: cx - r * 0.97, y: cy };
  const beamT0 = ctx.T(spec.beamAt ?? '@start');
  const bt = ctx.t - beamT0;
  const pulses: React.ReactNode[] = [];
  if (bt > 0) {
    for (let k = 0; k < 6; k++) {
      const u = (bt * 0.75 - k * 0.22) % 1.3; // outgoing pulse position along the beam (0..1), echoes after 1
      if (u < 0 || bt * 0.75 - k * 0.22 < 0) continue;
      if (u <= 1) {
        const px = focus.x + (hit.x - focus.x) * u;
        const py = focus.y + (hit.y - focus.y) * u;
        pulses.push(<circle key={`o${k}`} cx={px} cy={py} r={9} fill={LEMON} opacity={0.9} />);
      } else {
        const w = 1 - (u - 1) / 0.3;
        const px = hit.x + (focus.x - hit.x) * (1 - w);
        const py = hit.y + (focus.y - hit.y) * (1 - w);
        pulses.push(<circle key={`e${k}`} cx={px} cy={py} r={6} fill={CYAN} opacity={0.7} />);
      }
    }
  }
  const beamO = interpolate(bt, [0, 0.4], [0, 1], clamp);
  const ch = spec.chart;
  const chA = ch ? ctx.pop(ch.at) : 0;
  const chT = ch ? interpolate(ctx.t, [ctx.T(ch.at), ctx.T(ch.at) + 1.6], [0, 1], { ...clamp, easing: EASES.inOutQuad }) : 0;
  const solid = ch?.solid ?? 1;
  const measured = ch?.measured ?? 2;
  const big = Math.max(solid, measured);
  // each wave sits under its own line of text (chunk check 2026-12-18: drawn across the words before)
  const wave = (y0: number, a: number, col: string, w: number) => {
    const xs = 130;
    const xe = 130 + 540 * chT;
    const pts: string[] = [];
    for (let px = xs; px <= xe; px += 4) pts.push(`${px === xs ? 'M' : 'L'}${px},${(y0 - 30 * (a / big) * Math.sin(((px - xs) / 540) * 4 * Math.PI)).toFixed(1)}`);
    return pts.length > 1 ? <path d={pts.join(' ')} fill="none" stroke={col} strokeWidth={w} strokeLinecap="round" /> : null;
  };
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <GlobeStars fade={0.4} />
      <Overlay>
        <defs>
          <clipPath id={`${ctx.uid}-dish`}><rect x={fx} y={fy} width={fw} height={fh} rx={14} /></clipPath>
        </defs>
        <rect x={fx - 4} y={fy - 4} width={fw + 8} height={fh + 8} rx={16} fill="#0a1426" stroke="rgba(154,216,255,0.45)" strokeWidth={2} />
        {src ? (
          <image href={staticFile(src)} x={fx} y={fy} width={fw} height={fh} preserveAspectRatio="xMidYMid slice" clipPath={`url(#${ctx.uid}-dish)`} />
        ) : (
          <DishSilhouette x={fx + 40} y={fy + 30} w={fw - 80} h={fh - 60} />
        )}
        <line x1={focus.x} y1={focus.y} x2={hit.x} y2={hit.y} stroke={LEMON} strokeOpacity={0.18 * beamO} strokeWidth={14} />
        <line x1={focus.x} y1={focus.y} x2={hit.x} y2={hit.y} stroke={LEMON} strokeOpacity={0.55 * beamO} strokeWidth={2.5} strokeDasharray="12 10" />
        {pulses}
      </Overlay>
      <MercuryGlobe v={v} mapSrc={pl.map ?? MERCURY_MAP} />
      <Overlay>
        <text x={cx} y={cy + r + 58} textAnchor="middle" fill="rgba(255,255,255,0.72)" fontFamily={CREDIT_FONT} fontSize={26}>
          {spec.exaggerated ?? 'MOTION EXAGGERATED'}
        </text>
        {ch && chA > 0 ? (
          <g opacity={chA}>
            <rect x={90} y={650} width={620} height={340} rx={14} fill="rgba(6,12,26,0.86)" stroke="rgba(154,216,255,0.4)" strokeWidth={2} />
            <text x={120} y={705} fill={LEMON} fontFamily={COND} fontWeight={800} fontSize={44}>THE WOBBLE</text>
            <text x={120} y={758} fill="rgba(255,255,255,0.9)" fontFamily={MONO} fontSize={34}>{ch.solidText ?? 'SOLID PLANET'}</text>
            {wave(808, solid, 'rgba(255,255,255,0.8)', 3)}
            <text x={120} y={878} fill={LEMON} fontFamily={MONO} fontSize={34}>{ch.measuredText ?? 'MEASURED'}</text>
            {wave(944, measured, LEMON, 4)}
          </g>
        ) : null}
      </Overlay>
      <Decor ctx={ctx} spec={spec} tag={spec.tag ?? true} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- exoplanetCutaway

const RED_DWARF: [string, string, string] = ['#ffe6cc', '#ff8c4d', '#d63a1e'];

export const ExoplanetCutawayShot: React.FC<{ spec: ExoSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const mode = spec.mode ?? 'cutaway';
  if (mode !== 'cutaway' && mode !== 'lineup') throw new Error(`exoplanetCutaway.mode must be "cutaway" or "lineup", got "${mode}"`);
  const st = spec.star ?? {};
  const sx = st.x ?? 300;
  const sy = st.y ?? 330;
  const sr = st.r ?? 110;
  const p = spec.planet ?? {};
  const tint = p.tint ?? 'sepia(0.55) saturate(1.7) hue-rotate(-12deg) brightness(0.92)';
  const coreFrac = p.coreFrac ?? 0.8;
  if (!(coreFrac > 0.1 && coreFrac < 0.98)) throw new Error('exoplanetCutaway.planet.coreFrac must be between 0.1 and 0.98');
  const look: SectionLook = { ...MERCURY_SECTION, core: coreFrac, inner: coreFrac * 0.45 };
  const spin = (ctx.t - ctx.start) * (p.yawRate ?? 5); // degrees: a slow turn
  const starLayer = (
    <Overlay>
      <SunDisc x={sx} y={sy} r={sr} id={`${ctx.uid}-star`} color={st.color ? [RED_DWARF[0], st.color, RED_DWARF[2]] : RED_DWARF} />
    </Overlay>
  );
  if (mode === 'lineup') {
    const lu = spec.lineup;
    if (!lu) throw new Error('exoplanetCutaway in "lineup" mode needs "lineup" { planetKm, earthSrc }');
    if (!(lu.planetKm > 0)) throw new Error('exoplanetCutaway.lineup.planetKm must be above 0');
    if (!lu.earthSrc) throw new Error('exoplanetCutaway.lineup.earthSrc is missing (a picture of Earth\'s disc)');
    const earthKm = lu.earthKm ?? 6371;
    const big = lu.largestPx ?? 300;
    const k = big / Math.max(lu.planetKm, earthKm);
    const pr = lu.planetKm * k;
    const er = earthKm * k;
    const gap = 120;
    const total = 2 * pr + 2 * er + gap;
    const pcx = 960 - total / 2 + pr;
    const ecx = pcx + pr + gap + er;
    const cy = 560;
    const la = ctx.pop(lu.at);
    const v = { ...GLOBE_DEFAULTS, cx: pcx, cy, radiusPx: pr, yaw: 40 + spin, tilt: 10, roll: 0, sun: p.sun ?? ([-0.6, 0.35, 0.72] as [number, number, number]), relief: 3,
      ...(p.halo !== undefined ? { halo: p.halo } : {}), ...(p.haloColor ? { haloColor: p.haloColor } : {}) };
    return (
      <AbsoluteFill style={{ background: '#000' }}>
        <GlobeStars fade={0.4} />
        <AbsoluteFill style={{ filter: tint }}>
          <MercuryGlobe v={v} mapSrc={p.map ?? MERCURY_MAP} section={look} />
        </AbsoluteFill>
        <Overlay>
          <defs>
            <clipPath id={`${ctx.uid}-earth`}><circle cx={ecx} cy={cy} r={er} /></clipPath>
          </defs>
          <image href={staticFile(lu.earthSrc)} x={ecx - er} y={cy - er} width={2 * er} height={2 * er} preserveAspectRatio="xMidYMid slice"
            clipPath={`url(#${ctx.uid}-earth)`} />
          <g opacity={la}>
            <Label x={pcx} y={cy + Math.max(pr, er) + 80} text={lu.planetText ?? 'SUPER-MERCURY'} t={1} size={38} anchor="middle" box />
            <Label x={ecx} y={cy + Math.max(pr, er) + 80} text={lu.earthText ?? 'EARTH'} t={1} size={38} anchor="middle" box />
          </g>
        </Overlay>
        <Decor ctx={ctx} spec={spec} tag={spec.tag ?? true} />
      </AbsoluteFill>
    );
  }
  const cs = cutState(ctx, { cutaway: spec.cutaway ?? { mode: 'open-at', at: '@start+0.8' } });
  const cx = p.cx ?? 1180;
  const cy = p.cy ?? 580;
  const r = p.r ?? 330;
  const v = {
    ...GLOBE_DEFAULTS, cx, cy, radiusPx: r, yaw: -40 + spin, tilt: 14, roll: 0, sun: p.sun ?? lightFrom(cx, cy, sx, sy), relief: 3,
    cut: cs.cut, slice: cs.slice,
    ...(p.halo !== undefined ? { halo: p.halo } : {}), ...(p.haloColor ? { haloColor: p.haloColor } : {}),
  };
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <GlobeStars fade={0.6} />
      {starLayer}
      <AbsoluteFill style={{ filter: tint }}>
        <MercuryGlobe v={v} mapSrc={p.map ?? MERCURY_MAP} section={look} />
      </AbsoluteFill>
      <Decor ctx={ctx} spec={spec} tag={spec.tag ?? true} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- instrumentCards

const Icon: React.FC<{ kind: InstrumentCardSpec['icon']; x: number; y: number; s: number }> = ({ kind, x, y, s }) => {
  const st = { stroke: LEMON, strokeWidth: Math.max(3, s * 0.045), fill: 'none', strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const };
  const h = s / 2;
  switch (kind) {
    case 'radio':
      return (
        <g transform={`translate(${x},${y})`} {...st}>
          <path d={`M${-h * 0.8},${h * 0.1} Q0,${h * 0.9} ${h * 0.8},${h * 0.1}`} />
          <line x1={0} y1={h * 0.5} x2={0} y2={-h * 0.15} />
          {[0.35, 0.6, 0.85].map((k) => (
            <path key={k} d={`M${-h * k * 0.6},${-h * (0.2 + k * 0.6)} Q0,${-h * (0.45 + k * 0.75)} ${h * k * 0.6},${-h * (0.2 + k * 0.6)}`} />
          ))}
        </g>
      );
    case 'accel':
      return (
        <g transform={`translate(${x},${y})`} {...st}>
          <rect x={-h * 0.45} y={-h * 0.45} width={h * 0.9} height={h * 0.9} rx={6} />
          <line x1={-h * 0.95} y1={0} x2={-h * 0.6} y2={0} />
          <path d={`M${-h * 0.8},${-h * 0.15} L${-h * 0.98},0 L${-h * 0.8},${h * 0.15}`} />
          <line x1={h * 0.6} y1={0} x2={h * 0.95} y2={0} />
          <path d={`M${h * 0.8},${-h * 0.15} L${h * 0.98},0 L${h * 0.8},${h * 0.15}`} />
          <circle cx={0} cy={0} r={h * 0.15} fill={LEMON} />
        </g>
      );
    case 'laser':
      return (
        <g transform={`translate(${x},${y})`} {...st}>
          <rect x={-h * 0.35} y={-h * 0.95} width={h * 0.7} height={h * 0.45} rx={6} />
          <line x1={0} y1={-h * 0.5} x2={0} y2={h * 0.55} strokeDasharray={`${s * 0.06} ${s * 0.05}`} />
          <path d={`M${-h * 0.95},${h * 0.75} L${-h * 0.4},${h * 0.6} L${0},${h * 0.72} L${h * 0.45},${h * 0.55} L${h * 0.95},${h * 0.7}`} />
        </g>
      );
    case 'magnet':
      return (
        <g transform={`translate(${x},${y})`} {...st}>
          <circle cx={0} cy={0} r={h * 0.22} fill={LEMON} />
          <ellipse cx={-h * 0.45} cy={0} rx={h * 0.45} ry={h * 0.7} />
          <ellipse cx={h * 0.45} cy={0} rx={h * 0.45} ry={h * 0.7} />
          <ellipse cx={-h * 0.6} cy={0} rx={h * 0.6} ry={h * 0.95} strokeOpacity={0.55} />
          <ellipse cx={h * 0.6} cy={0} rx={h * 0.6} ry={h * 0.95} strokeOpacity={0.55} />
        </g>
      );
    case 'camera':
      return (
        <g transform={`translate(${x},${y})`} {...st}>
          <rect x={-h * 0.9} y={-h * 0.5} width={h * 1.8} height={h * 1.1} rx={10} />
          <circle cx={0} cy={h * 0.05} r={h * 0.35} />
          <rect x={-h * 0.4} y={-h * 0.72} width={h * 0.5} height={h * 0.22} rx={4} />
        </g>
      );
    case 'gamma': {
      // a tight wave (short wavelength) running into a detector block: distinct from the X-ray burst
      const pts: string[] = [];
      for (let i = 0; i <= 60; i++) {
        const u = i / 60;
        const px = -h * 0.95 + u * h * 1.25;
        const py = Math.sin(u * Math.PI * 9) * h * 0.18;
        pts.push(`${i ? 'L' : 'M'}${px.toFixed(1)},${py.toFixed(1)}`);
      }
      return (
        <g transform={`translate(${x},${y})`} {...st}>
          <path d={pts.join(' ')} />
          <rect x={h * 0.42} y={-h * 0.5} width={h * 0.5} height={h} rx={h * 0.08} />
          <line x1={h * 0.55} y1={-h * 0.22} x2={h * 0.79} y2={-h * 0.22} />
          <line x1={h * 0.55} y1={h * 0.0} x2={h * 0.79} y2={h * 0.0} />
          <line x1={h * 0.55} y1={h * 0.22} x2={h * 0.79} y2={h * 0.22} />
        </g>
      );
    }
    case 'xray':
    default:
      return (
        <g transform={`translate(${x},${y})`} {...st}>
          {[0, 45, 90, 135, 180, 225, 270, 315].map((a) => {
            const c = Math.cos((a * Math.PI) / 180);
            const sn = Math.sin((a * Math.PI) / 180);
            return <line key={a} x1={c * h * 0.3} y1={sn * h * 0.3} x2={c * h * 0.9} y2={sn * h * 0.9} />;
          })}
          <circle cx={0} cy={0} r={h * 0.18} fill={LEMON} />
        </g>
      );
  }
};

const wrap = (text: string, max: number): string[] => {
  const out: string[] = [];
  let cur = '';
  text.split(/\s+/).forEach((w) => {
    if (cur && (cur + ' ' + w).length > max) {
      out.push(cur);
      cur = w;
    } else cur = cur ? `${cur} ${w}` : w;
  });
  if (cur) out.push(cur);
  return out;
};

const ICONS = new Set(['radio', 'accel', 'laser', 'magnet', 'camera', 'xray', 'gamma']);

export const InstrumentCardsShot: React.FC<{ spec: CardsSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const cards = spec.cards;
  if (!Array.isArray(cards) || cards.length < 1 || cards.length > 4) throw new Error('instrumentCards needs "cards" (1 to 4)');
  cards.forEach((c, i) => {
    if (!ICONS.has(c.icon)) throw new Error(`instrumentCards.cards[${i}].icon "${c.icon}": use radio, accel, laser, magnet, camera, xray or gamma`);
    if (!c.title) throw new Error(`instrumentCards.cards[${i}].title is missing`);
  });
  const grid = (spec.layout ?? (cards.length === 4 ? 'grid' : 'row')) === 'grid';
  const top = spec.heading ? 300 : 220;
  const boxes = cards.map((_, i) => {
    if (grid) {
      const col = i % 2;
      const row = Math.floor(i / 2);
      return { x: 140 + col * 840, y: top + row * 330, w: 800, h: 290 };
    }
    const w = Math.min(430, (1760 - (cards.length - 1) * 40) / cards.length);
    const x0 = 960 - (cards.length * w + (cards.length - 1) * 40) / 2;
    return { x: x0 + i * (w + 40), y: top + 40, w, h: 520 };
  });
  const z = ctx.N({ from: 1, to: 1.03, ease: 'linear' }, 1);
  const head = spec.heading;
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <GlobeStars fade={0.4} />
      <AbsoluteFill style={{ transform: `scale(${z})` }}>
        <Overlay>
          {head ? (
            <text x={140} y={200} fill={LEMON} fontFamily={COND} fontWeight={800} fontSize={84} opacity={ctx.pop(head.at)}>{head.text}</text>
          ) : null}
          {cards.map((c, i) => {
            const b = boxes[i];
            const t = ctx.pop(c.at, 0.5);
            if (t <= 0) return null;
            const lift = (1 - t) * 40;
            const lines = wrap(c.line, grid ? Math.floor((b.w - 230 - 40) / 22) : Math.max(14, Math.floor((b.w - 40) / 22))); // MONO 36 px (the style sheet's key-label floor) is about 22 px a character
            const accent = c.highlight ? LEMON : '#8a76f0';
            const iconS = grid ? 150 : 170;
            const ix = grid ? b.x + 120 : b.x + b.w / 2;
            const iy = grid ? b.y + b.h / 2 : b.y + 150;
            const tx = grid ? b.x + 230 : b.x + b.w / 2;
            const ty = grid ? b.y + 90 : b.y + 320;
            const anchor = grid ? 'start' : 'middle';
            return (
              <g key={i} opacity={t} transform={`translate(0,${lift})`}>
                <rect x={b.x} y={b.y} width={b.w} height={b.h} rx={16} fill="rgba(6,13,28,0.9)" stroke="rgba(154,216,255,0.38)" strokeWidth={2} />
                <rect x={b.x} y={b.y} width={b.w} height={8} rx={4} fill={accent} />
                <circle cx={ix} cy={iy} r={iconS * 0.62} fill="rgba(226,234,44,0.06)" />
                <Icon kind={c.icon} x={ix} y={iy} s={iconS} />
                <text x={tx} y={ty} textAnchor={anchor} fill={c.highlight ? LEMON : '#FFFFFF'} fontFamily={COND} fontWeight={800} fontSize={grid ? 56 : 52}>
                  {c.title}
                </text>
                {lines.map((ln, k) => (
                  <text key={k} x={tx} y={ty + 64 + k * 46} textAnchor={anchor} fill="rgba(255,255,255,0.9)" fontFamily={MONO} fontSize={36}>{ln}</text>
                ))}
              </g>
            );
          })}
        </Overlay>
      </AbsoluteFill>
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};
