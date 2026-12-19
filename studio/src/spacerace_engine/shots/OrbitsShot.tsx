/**
 * orbits: spacecraft orbits drawn around the 3D planet (the pilot's BepiColombo shot). Each orbit is an ellipse in
 * planet radii, turned `rot` degrees on screen; its far half passes behind the planet, its near half in front, and
 * a dot rides it. Orbits draw on at `drawAt`.
 * Options: `tugs`, small arrows along one orbit that flicker on cues (the tiny gravitational tugs a mapping orbiter
 * feels), and `gravity`, an illustrative gravity map painted onto the planet over a time range.
 */
import React from 'react';
import { AbsoluteFill, interpolate } from 'remotion';
import { GLOBE_DEFAULTS, GlobeStars, MERCURY_MAP, MercuryGlobe } from '../episodes/dc02_mercury/MercuryGlobe';
import { evalStars, evalView, gravityTint, sectionLook } from './GlobeShot';
import { EASES, clamp, type ShotCtx } from './time';
import type { OrbitsShot as OrbitsShotSpec, TugsSpec } from './types';
import { Decor, LEMON, Overlay } from './ui';

type P = { x: number; y: number };
type Ell = { a: number; b: number; c: number };

// Flicker in (three quick blinks over 0.3 s), hold, then fade over 0.3 s. Deterministic: a function of time only.
const flicker = (x: number, hold: number) => {
  if (x < 0) return 0;
  if (x < 0.3) return [1, 0.25, 1, 0.4, 1, 0.55][Math.min(5, Math.floor(x / 0.05))];
  if (hold <= 0) return 0.9;
  return 0.9 * interpolate(x, [0.3 + hold, 0.6 + hold], [1, 0], clamp);
};

type Tug = { p: P; dir: P; o: number };

const tugItems = (ctx: ShotCtx, tugs: TugsSpec, e: Ell, ell: (o: Ell, ph: number) => P): Tug[] => {
  const times = Array.isArray(tugs.at)
    ? tugs.at.map((x) => ctx.T(x))
    : tugs.phases.map((_, i) => ctx.T(tugs.at as string | number) + i * (tugs.every ?? 0.3));
  if (times.length !== tugs.phases.length) throw new Error(`tugs: ${tugs.phases.length} phases but ${times.length} times in "at"`);
  return tugs.phases.map((ph, i) => {
    const p = ell(e, ph);
    // the orbit's own direction of travel (increasing phase) and the way to the planet's centre (local frame)
    const tx = -e.a * Math.sin(ph);
    const ty = e.b * Math.cos(ph);
    const tl = Math.hypot(tx, ty) || 1;
    const il = Math.hypot(p.x, p.y) || 1;
    const dir = (tugs.dir ?? 'in') === 'along' ? { x: tx / tl, y: ty / tl } : { x: -p.x / il, y: -p.y / il };
    return { p, dir, o: flicker(ctx.t - times[i], tugs.hold ?? 1.2) };
  });
};

export const OrbitsShot: React.FC<{ spec: OrbitsShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const { t } = ctx;
  const view = evalView(ctx, spec.planet);
  const R = view.radiusPx;
  const { cx, cy } = view;
  const stars = evalStars(ctx, spec.stars);
  const r = (spec.rot * Math.PI) / 180;
  const toScreen = (p: P) => ({ x: cx + p.x * Math.cos(r) - p.y * Math.sin(r), y: cy + p.x * Math.sin(r) + p.y * Math.cos(r) });
  const ell = (o: Ell, ph: number): P => ({ x: o.c + o.a * Math.cos(ph), y: o.b * Math.sin(ph) });
  const orbitPath = (o: Ell, half: 'back' | 'front') => {
    const n = 120;
    const pts: string[] = [];
    for (let i = 0; i <= n; i++) {
      const ph = (half === 'back' ? Math.PI : 0) + (i / n) * Math.PI;
      const s = toScreen(ell(o, ph));
      pts.push(`${i ? 'L' : 'M'}${s.x.toFixed(1)},${s.y.toFixed(1)}`);
    }
    return pts.join(' ');
  };
  const len = (o: Ell) => Math.PI * (3 * (o.a + o.b) - Math.sqrt((3 * o.a + o.b) * (o.a + 3 * o.b)));
  const items = spec.orbits.map((o) => {
    const a = o.a * R;
    const e: Ell = { a, b: o.flat * a, c: (o.c ?? 0) * R };
    const s = ctx.T(o.drawAt);
    const draw = interpolate(t, [s, s + (o.drawDur ?? 0.9)], [0, 1], { ...clamp, easing: EASES.snap });
    return { e, draw, p: ell(e, ctx.N(o.phase, 0)), glow: o.glow };
  });
  const dot = (p: P, o: number, col: string, key: number) => {
    const s = toScreen(p);
    return (
      <g key={key} opacity={o}>
        <circle cx={s.x} cy={s.y} r={16} fill={col} opacity={0.35} filter="url(#pgSoft6)" />
        <circle cx={s.x} cy={s.y} r={6} fill="#FFFFFF" />
      </g>
    );
  };
  const behind = (p: P) => p.y < 0; // sin(ph) < 0 passes behind the planet in this view

  const tugSpec = spec.tugs;
  const tugOrbit = tugSpec ? items[tugSpec.orbit ?? 0] : undefined;
  if (tugSpec && !tugOrbit) throw new Error(`tugs.orbit ${tugSpec.orbit} is not one of the ${items.length} orbits`);
  const tugs = tugSpec && tugOrbit ? tugItems(ctx, tugSpec, tugOrbit.e, ell) : [];
  const tugLen = tugSpec?.len ?? 44;
  const tugCol = tugSpec?.color ?? '#FFFFFF';
  const arrow = (g: Tug, key: number) => {
    if (g.o <= 0) return null;
    const along = (tugSpec?.dir ?? 'in') === 'along';
    // an inward arrow starts a little inside the orbit line; an along arrow sits on it, centred
    const start = along ? { x: g.p.x - (g.dir.x * tugLen) / 2, y: g.p.y - (g.dir.y * tugLen) / 2 } : { x: g.p.x + g.dir.x * 10, y: g.p.y + g.dir.y * 10 };
    const tip = { x: start.x + g.dir.x * tugLen, y: start.y + g.dir.y * tugLen };
    const a = toScreen(start);
    const b = toScreen(tip);
    const ux = (b.x - a.x) / tugLen;
    const uy = (b.y - a.y) / tugLen;
    const h = Math.min(16, tugLen * 0.4);
    const head = `M${(b.x - ux * h - uy * h * 0.6).toFixed(1)},${(b.y - uy * h + ux * h * 0.6).toFixed(1)} L${b.x.toFixed(1)},${b.y.toFixed(1)} L${(b.x - ux * h + uy * h * 0.6).toFixed(1)},${(b.y - uy * h - ux * h * 0.6).toFixed(1)}`;
    return (
      <g key={key} opacity={g.o}>
        {/* glow as a wide faint stroke, not a filter: a filter on a level or upright line has a zero-size box (lesson 7) */}
        <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={tugCol} strokeOpacity={0.22} strokeWidth={12} strokeLinecap="round" />
        <path d={head} fill="none" stroke={tugCol} strokeOpacity={0.22} strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" />
        <line x1={a.x} y1={a.y} x2={b.x - ux * 3} y2={b.y - uy * 3} stroke={tugCol} strokeWidth={4} strokeLinecap="round" />
        <path d={head} fill="none" stroke={tugCol} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />
      </g>
    );
  };
  const tint = gravityTint(ctx, spec.gravity);
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <GlobeStars dx={stars.dx} dy={stars.dy} fade={stars.fade} />
      <Overlay>
        {items.map((o, i) => (
          <path key={i} d={orbitPath(o.e, 'back')} fill="none" stroke={LEMON} strokeOpacity={0.45} strokeWidth={3}
            strokeDasharray={len(o.e)} strokeDashoffset={len(o.e) * (1 - o.draw)} />
        ))}
        {items.map((o, i) => (behind(o.p) ? dot(o.p, o.draw, o.glow, i) : null))}
        {tugs.map((g, i) => (behind(g.p) ? arrow(g, i) : null))}
      </Overlay>
      <MercuryGlobe v={{ ...GLOBE_DEFAULTS, ...view }} mapSrc={spec.map ?? MERCURY_MAP} section={sectionLook(spec.section)} tint={tint} />
      <Overlay>
        {items.map((o, i) => (
          <path key={i} d={orbitPath(o.e, 'front')} fill="none" stroke={LEMON} strokeWidth={3} filter="url(#pgGlow)"
            strokeDasharray={len(o.e)} strokeDashoffset={len(o.e) * (1 - o.draw)} />
        ))}
        {items.map((o, i) => (!behind(o.p) ? dot(o.p, o.draw, o.glow, i) : null))}
        {tugs.map((g, i) => (!behind(g.p) ? arrow(g, i) : null))}
      </Overlay>
      <Decor ctx={ctx} spec={spec} tag={spec.tag ?? (spec.gravity ? true : undefined)} />
    </AbsoluteFill>
  );
};
