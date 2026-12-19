/**
 * DC-02 v8 shot types for Mercury's strange spin (2026-12-18):
 * - spinOrbit: Mercury on its eccentric orbit round the Sun, turning exactly 3 times for every 2 orbits (the 3:2
 *   spin-orbit resonance), with a lemon meridian and dot on the surface so the turning reads, and an optional counter.
 * - dayYear: Mercury's year (88 Earth days) against its solar day (about 176 Earth days, two of its years) as bars
 *   drawn on a day axis on cues.
 * - sunPath: the sky from Mercury's surface; the Sun rises, stops, slips back below the horizon, rises again and
 *   climbs (what an observer at some longitudes sees near perihelion), moved along by `progress`.
 * All on the navy blueprint ground or a dark sky, deterministic (a pure function of the frame time).
 */
import React from 'react';
import { AbsoluteFill, interpolate, random } from 'remotion';
import * as THREE from 'three';
import { GH, GLOBE_DEFAULTS, GW, GlobeStars, MERCURY_MAP, MercuryGlobe, planetQuat, projectLocal } from '../episodes/dc02_mercury/MercuryGlobe';
import { BlueprintGrid } from './ChartShot';
import { EASES, clamp, type ShotCtx } from './time';
import type { DayYearShot as DayYearSpec, SpinOrbitShot as SpinOrbitSpec, SunPathShot as SunPathSpec } from './types';
import { COND, Decor, LEMON, Label, MONO, Overlay, labelT } from './ui';

export const NAVY_GROUND = 'radial-gradient(ellipse at 45% 40%, #10284a 0%, #0a1a33 50%, #050c1a 100%)';
const WHITE_TXT = 'rgba(255,255,255,0.88)';

/** The Sun as a glowing disc with a soft corona (SVG). */
export const SunDisc: React.FC<{ x: number; y: number; r: number; id: string; color?: [string, string, string] }> = ({ x, y, r, id, color }) => {
  const [c0, c1, c2] = color ?? ['#fffef4', '#ffe9a6', '#ffb347'];
  return (
    <g>
      <defs>
        <radialGradient id={`${id}-corona`} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor={c2} stopOpacity={0.55} />
          <stop offset="45%" stopColor={c2} stopOpacity={0.18} />
          <stop offset="100%" stopColor={c2} stopOpacity={0} />
        </radialGradient>
        <radialGradient id={`${id}-disc`} cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor={c0} />
          <stop offset="70%" stopColor={c1} />
          <stop offset="100%" stopColor={c2} />
        </radialGradient>
      </defs>
      <circle cx={x} cy={y} r={r * 3.4} fill={`url(#${id}-corona)`} />
      <circle cx={x} cy={y} r={r} fill={`url(#${id}-disc)`} />
    </g>
  );
};

// ---------------------------------------------------------------- spinOrbit

/** Eccentric anomaly from the mean anomaly (Kepler's equation, a few Newton steps). */
const eccAnomaly = (M: number, e: number) => {
  let E = M + e * Math.sin(M);
  for (let i = 0; i < 6; i++) E -= (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
  return E;
};

export const SpinOrbitShot: React.FC<{ spec: SpinOrbitSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const [sx, sy] = spec.sun ?? [560, 560];
  const a = spec.a ?? 560;
  const e = spec.e ?? 0.2056;
  if (!(e >= 0 && e < 0.9)) throw new Error('spinOrbit.e must be between 0 and 0.9');
  if (!(a > 50)) throw new Error('spinOrbit.a must be above 50 px');
  const flat = spec.flat ?? 0.5;
  const period = spec.period ?? 6;
  if (!(period > 0)) throw new Error('spinOrbit.period must be above 0 s');
  const b = a * Math.sqrt(1 - e * e);
  // perihelion to the left of the Sun; the planet moves down from it (counterclockwise on screen)
  const at = (E: number) => ({ x: sx - a * (Math.cos(E) - e), y: sy + b * Math.sin(E) * flat });
  const since = ctx.T(spec.since ?? '@start');
  const el = Math.max(0, ctx.t - since);
  const M = ((spec.phase0 ?? 0) * Math.PI) / 180 + (2 * Math.PI * el) / period;
  const p = at(eccAnomaly(M, e));
  const spinDeg = (1.5 * M * 180) / Math.PI; // 3 turns for every 2 orbits
  const r = spec.planetR ?? 64;
  const toSun = new THREE.Vector3(sx - p.x, -(sy - p.y), 0.35 * Math.hypot(sx - p.x, sy - p.y)).normalize();
  const v = { ...GLOBE_DEFAULTS, cx: p.x, cy: p.y, radiusPx: r, yaw: spinDeg, tilt: 22, roll: 0, sun: [toSun.x, toSun.y, toSun.z] as [number, number, number], relief: 3 };
  // the lemon meridian (longitude 0) and its equator dot: only the half facing the camera
  const q = planetQuat(v);
  const merid: string[] = [];
  let cur: string[] = [];
  for (let i = 0; i <= 60; i++) {
    const ph = -Math.PI / 2 + (Math.PI * i) / 60;
    const loc: [number, number, number] = [0, Math.sin(ph) * 1.01, Math.cos(ph) * 1.01];
    const w = new THREE.Vector3(...loc).applyQuaternion(q);
    if (w.z > 0.02) {
      const s = projectLocal(loc, v);
      cur.push(`${cur.length ? 'L' : 'M'}${s.x.toFixed(1)},${s.y.toFixed(1)}`);
    } else if (cur.length) {
      if (cur.length > 1) merid.push(cur.join(' '));
      cur = [];
    }
  }
  if (cur.length > 1) merid.push(cur.join(' '));
  const dotW = new THREE.Vector3(0, 0, 1.01).applyQuaternion(q);
  const dot = dotW.z > 0.05 ? projectLocal([0, 0, 1.01], v) : null;
  // the orbit line
  const drawAt = spec.drawAt === undefined ? null : ctx.T(spec.drawAt);
  const draw = drawAt === null ? 1 : interpolate(ctx.t, [drawAt, drawAt + 1], [0, 1], { ...clamp, easing: EASES.inOutQuad });
  const orbit: string[] = [];
  for (let i = 0; i <= 240 * draw; i++) {
    const s = at((2 * Math.PI * i) / 240);
    orbit.push(`${i ? 'L' : 'M'}${s.x.toFixed(1)},${s.y.toFixed(1)}`);
  }
  const counter = spec.counter;
  const cAlpha = counter ? ctx.pop(counter.at) : 0;
  const orbits = Math.floor(Math.max(0, M - ((spec.phase0 ?? 0) * Math.PI) / 180) / (2 * Math.PI) + 1e-6);
  const spins = Math.floor((1.5 * Math.max(0, M - ((spec.phase0 ?? 0) * Math.PI) / 180)) / (2 * Math.PI) + 1e-6);
  // the planet passes in front of the Sun in the lower half of the orbit, behind it in the upper half
  const behindSun = p.y < sy;
  const sunLayer = (
    <Overlay>
      <SunDisc x={sx} y={sy} r={spec.sunR ?? 70} id={`${ctx.uid}-sun`} />
    </Overlay>
  );
  return (
    <AbsoluteFill style={{ background: spec.background ?? '#000' /* one dark world (2026-12-18): stars unless grid: true */ }}>
      {spec.grid === true ? <BlueprintGrid ctx={ctx} /> : <GlobeStars fade={0.5} />}
      <Overlay>
        {orbit.length > 1 ? (
          <>
            <path d={orbit.join(' ')} fill="none" stroke="#9ad8ff" strokeOpacity={0.14} strokeWidth={10} />
            <path d={orbit.join(' ')} fill="none" stroke="#9ad8ff" strokeOpacity={0.75} strokeWidth={2.5} strokeDasharray="10 9" />
          </>
        ) : null}
      </Overlay>
      {behindSun ? null : sunLayer}
      <MercuryGlobe v={v} mapSrc={spec.map ?? MERCURY_MAP} />
      {behindSun ? sunLayer : null}
      <Overlay>
        {merid.map((d, i) => (
          <path key={i} d={d} fill="none" stroke={LEMON} strokeWidth={Math.max(2, r * 0.05)} strokeLinecap="round" />
        ))}
        {dot ? <circle cx={dot.x} cy={dot.y} r={Math.max(5, r * 0.12)} fill={LEMON} stroke="#000" strokeWidth={2} /> : null}
        {counter && cAlpha > 0 ? (
          <g opacity={cAlpha}>
            <Label x={counter.x ?? 1450} y={counter.y ?? 860} text={`ORBITS  ${orbits}`} t={1} size={40} box />
            <Label x={counter.x ?? 1450} y={(counter.y ?? 860) + 64} text={`SPINS   ${spins}`} t={1} size={40} box />
          </g>
        ) : null}
      </Overlay>
      <Decor ctx={ctx} spec={spec} tag={spec.tag ?? true} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- dayYear

const BAR_PURPLE = ['#8a76f0', '#3d2b98'];
const BAR_YELLOW = ['#f3f86e', '#b8c11c'];

export const DayYearShot: React.FC<{ spec: DayYearSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  if (!Array.isArray(spec.rows) || !spec.rows.length || spec.rows.length > 3) throw new Error('dayYear needs "rows" (1 to 3)');
  spec.rows.forEach((r, i) => {
    if (!(r.days > 0)) throw new Error(`dayYear.rows[${i}].days must be above 0`);
    if (!r.text) throw new Error(`dayYear.rows[${i}].text is missing`);
  });
  const axis = spec.axisDays ?? 200;
  const tickEvery = spec.tickEvery ?? 20;
  const x0 = 300;
  const x1 = 1640;
  const X = (d: number) => x0 + ((x1 - x0) * d) / axis;
  const top = spec.heading ? 380 : 300;
  const rowH = 200;
  const barH = 74;
  const axisY = top + spec.rows.length * rowH + (spec.bracket ? 70 : -40); // below the bracket's label when there is one
  const z = ctx.N({ from: 1, to: 1.03, ease: 'linear' }, 1);
  const unit = spec.unit ?? 'EARTH DAYS';
  const head = spec.heading;
  const br = spec.bracket;
  return (
    <AbsoluteFill style={{ background: '#000' }}>
      <GlobeStars fade={0.5} />
      <AbsoluteFill style={{ transform: `scale(${z})` }}>
        <Overlay>
          <defs>
            {[['p', BAR_PURPLE], ['y', BAR_YELLOW]].map(([k, c]) => (
              <linearGradient key={k as string} id={`${ctx.uid}-${k}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor={(c as string[])[0]} />
                <stop offset="100%" stopColor={(c as string[])[1]} />
              </linearGradient>
            ))}
          </defs>
          {head ? (
            <g opacity={ctx.pop(head.at)}>
              <text x={x0} y={200} fill={LEMON} fontFamily={COND} fontWeight={800} fontSize={84}>{head.text}</text>
            </g>
          ) : null}
          {/* the day axis */}
          <line x1={x0} y1={axisY} x2={x1} y2={axisY} stroke="#FFFFFF" strokeOpacity={0.75} strokeWidth={2.5} />
          {Array.from({ length: Math.floor(axis / tickEvery) + 1 }, (_, i) => i * tickEvery).map((d) => (
            <g key={d}>
              <line x1={X(d)} y1={axisY} x2={X(d)} y2={axisY + 14} stroke="#FFFFFF" strokeOpacity={0.6} strokeWidth={2} />
              <text x={X(d)} y={axisY + 48} textAnchor="middle" fill="rgba(255,255,255,0.62)" fontFamily={MONO} fontSize={24}>{d}</text>
            </g>
          ))}
          <text x={x1} y={axisY + 92} textAnchor="end" fill="rgba(255,255,255,0.7)" fontFamily={MONO} fontSize={26}>{unit}</text>
          {spec.rows.map((r, i) => {
            const t0 = ctx.T(r.at);
            const g = interpolate(ctx.t, [t0, t0 + 1.1], [0, 1], { ...clamp, easing: EASES.outCubic });
            const y = top + i * rowH;
            const w = Math.max(0, (X(r.days) - x0) * g);
            const tA = ctx.pop(r.at);
            const vA = interpolate(ctx.t, [t0 + 0.9, t0 + 1.3], [0, 1], clamp);
            return (
              <g key={i} opacity={tA}>
                <text x={x0} y={y - 22} fill={WHITE_TXT} fontFamily={MONO} fontWeight={500} fontSize={36}>{r.text}</text>
                {w > 0 ? (
                  <>
                    {r.highlight ? <rect x={x0} y={y} width={w} height={barH} rx={6} fill={BAR_YELLOW[0]} opacity={0.25} filter="url(#pgSoft14)" /> : null}
                    <rect x={x0} y={y} width={w} height={barH} rx={6} fill={`url(#${ctx.uid}-${r.highlight ? 'y' : 'p'})`} />
                  </>
                ) : null}
                <g opacity={vA}>
                  <Label x={x0 + w + 22} y={y + barH * 0.68} text={r.value ?? `${r.days} ${unit}`} t={1} size={38} box />
                </g>
              </g>
            );
          })}
          {br ? (() => {
            const r = spec.rows[br.row];
            if (!r) throw new Error(`dayYear.bracket.row ${br.row} is not a row`);
            if (!(br.every > 0)) throw new Error('dayYear.bracket.every must be above 0');
            const y = top + br.row * rowH;
            const bA = ctx.pop(br.at);
            const cuts = [];
            for (let d = br.every; d < r.days - 1e-6; d += br.every) cuts.push(d);
            return (
              <g opacity={bA}>
                {cuts.map((d) => (
                  <line key={d} x1={X(d)} y1={y - 8} x2={X(d)} y2={y + barH + 8} stroke="#000" strokeWidth={6} strokeDasharray="10 8" />
                ))}
                {Array.from({ length: Math.round(r.days / br.every) }, (_, k) => k).map((k) => {
                  const a0 = X(k * br.every) + 8;
                  const a1 = X(Math.min(r.days, (k + 1) * br.every)) - 8;
                  const yb = y + barH + 22;
                  return (
                    <path key={k} d={`M${a0},${yb} L${a0},${yb + 14} L${a1},${yb + 14} L${a1},${yb}`} fill="none" stroke={LEMON} strokeWidth={3} />
                  );
                })}
                <Label x={(X(0) + X(r.days)) / 2} y={y + barH + 82} text={br.text} t={1} size={36} anchor="middle" box />
              </g>
            );
          })() : null}
        </Overlay>
      </AbsoluteFill>
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- sunPath

type P = { x: number; y: number };

/** Catmull-Rom through the points, sampled densely, with the cumulative length for even motion along it. */
const splineOf = (pts: P[], per = 40) => {
  const out: P[] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let k = 0; k < per; k++) {
      const t = k / per;
      const t2 = t * t;
      const t3 = t2 * t;
      const f = (a: number, b: number, c: number, d: number) =>
        0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      out.push({ x: f(p0.x, p1.x, p2.x, p3.x), y: f(p0.y, p1.y, p2.y, p3.y) });
    }
  }
  out.push(pts[pts.length - 1]);
  const len = [0];
  for (let i = 1; i < out.length; i++) len.push(len[i - 1] + Math.hypot(out[i].x - out[i - 1].x, out[i].y - out[i - 1].y));
  return { pts: out, len, total: len[len.length - 1] };
};

const pointAt = (s: ReturnType<typeof splineOf>, u: number): { p: P; i: number } => {
  const target = Math.min(1, Math.max(0, u)) * s.total;
  let i = 1;
  while (i < s.len.length - 1 && s.len[i] < target) i++;
  const f = (target - s.len[i - 1]) / Math.max(1e-6, s.len[i] - s.len[i - 1]);
  return { p: { x: s.pts[i - 1].x + (s.pts[i].x - s.pts[i - 1].x) * f, y: s.pts[i - 1].y + (s.pts[i].y - s.pts[i - 1].y) * f }, i };
};

const pathD = (pts: P[]) => pts.map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');

export const SunPathShot: React.FC<{ spec: SunPathSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  if (spec.progress === undefined) throw new Error('sunPath needs "progress" (0..1, tween it on cues)');
  const H = spec.horizonY ?? 780;
  // rises, slows, stops, slips back and down below the horizon, rises again, then climbs across the sky
  const ctrl: P[] = [
    { x: 250, y: H + 90 }, { x: 330, y: H - 40 }, { x: 410, y: H - 120 }, { x: 470, y: H - 150 }, { x: 490, y: H - 140 },
    { x: 460, y: H - 80 }, { x: 410, y: H + 10 }, { x: 395, y: H + 60 }, { x: 440, y: H + 40 }, { x: 520, y: H - 90 },
    { x: 660, y: H - 290 }, { x: 900, y: H - 480 }, { x: 1250, y: H - 610 }, { x: 1700, y: H - 650 },
  ];
  const s = splineOf(ctrl);
  const u = ctx.N(spec.progress, 0);
  const { p: sun, i: si } = pointAt(s, u);
  const trail = pathD([...s.pts.slice(0, si), sun]);
  const ghost = pathD(s.pts);
  const ghostO = ctx.N(spec.ghost, 0.25);
  const R = spec.sunSize ?? 46;
  // a jagged crater-rim horizon, seeded so it never changes between frames
  const ground: P[] = [];
  for (let x = -20; x <= GW + 20; x += 24) {
    const n = Math.sin(x * 0.006) * 18 + Math.sin(x * 0.017 + 1.3) * 9 + (random(`hz-${x}`) - 0.5) * 8;
    ground.push({ x, y: H + n });
  }
  const groundD = `${pathD(ground)} L${GW + 20},${GH} L-20,${GH} Z`;
  const sunLow = interpolate(sun.y, [H - 200, H], [0, 1], clamp); // the rim catches the light when the Sun is low
  return (
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, #010207 0%, #050b1c 62%, #0b1a35 100%)' }}>
      <GlobeStars fade={0.55} />
      <Overlay>
        <defs>
          <linearGradient id={`${ctx.uid}-gnd`} x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#3a332c" />
            <stop offset="35%" stopColor="#1b1814" />
            <stop offset="100%" stopColor="#080706" />
          </linearGradient>
        </defs>
        <path d={ghost} fill="none" stroke="#ffd27a" strokeOpacity={ghostO} strokeWidth={3} strokeDasharray="6 10" />
        {si > 1 ? (
          <>
            <path d={trail} fill="none" stroke="#ffc46b" strokeOpacity={0.22} strokeWidth={16} strokeLinecap="round" strokeLinejoin="round" />
            <path d={trail} fill="none" stroke="#ffe29a" strokeOpacity={0.95} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" />
          </>
        ) : null}
        <SunDisc x={sun.x} y={sun.y} r={R} id={`${ctx.uid}-sun`} />
        {/* the ground in front of the Sun: below the horizon it is hidden */}
        <path d={groundD} fill={`url(#${ctx.uid}-gnd)`} />
        <path d={pathD(ground)} fill="none" stroke="#ffdca8" strokeOpacity={0.12 + 0.4 * sunLow} strokeWidth={2.5} />
        {(spec.marks ?? []).map((m, k) => {
          const { p } = pointAt(s, m.u);
          return <Label key={k} x={p.x} y={p.y + (m.dy ?? -70)} text={m.text} t={labelT(ctx, { at: m.at })} size={34} anchor="middle" box />;
        })}
      </Overlay>
      <Decor ctx={ctx} spec={spec} tag={spec.tag ?? true} />
    </AbsoluteFill>
  );
};
