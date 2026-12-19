/**
 * fieldLines: one or two planets on dark navy with their dipole magnetic field drawn as glowing lines.
 * A planet is the 3D globe (kind "globe", any equirectangular map), a lit textured sphere ("textured", as in the
 * scale shot) or a picture of a disc ("image", e.g. DC-01's planet_t1_earth.png).
 *
 * The field: lines r = L sin^2(theta) around a dipole whose centre may sit north of the planet's centre (`offset`,
 * Mercury: 484 km / 2,440 km = 0.2), so the magnetic equator runs north of the real one and the lines crowd into
 * the north pole and spread out over the south. Lines lie in `planes` planes through the magnetic axis that turn
 * slowly (`spin`); a line behind the planet is hidden, a line in the picture plane is brightest. Lines grow out of
 * the surface from both ends at `drawAt`. `poles` adds open lines fanning out of each pole (more lines = a stronger
 * field there). `equator` draws the real equator (dashed) and the magnetic one (solid). No SVG filters on the lines:
 * the glow is a wide faint stroke (a filter on a level line draws nothing, lesson 7).
 * Deterministic: a pure function of the frame time.
 */
import React from 'react';
import { AbsoluteFill, interpolate, staticFile } from 'remotion';
import { GH, GLOBE_DEFAULTS, GW, GlobeStars, MERCURY_MAP, MercuryGlobe } from '../episodes/dc02_mercury/MercuryGlobe';
import { BlueprintGrid } from './ChartShot';
import { cutState, evalStars, evalView, sectionLook } from './GlobeShot';
import { Bodies, type Body } from './ScaleShot';
import { EASES, clamp, type ShotCtx } from './time';
import type { FieldLinesShot as FieldLinesSpec, FieldPlanetSpec, FieldSpec } from './types';
import { Decor, Label, Overlay, labelT } from './ui';

const NAVY = 'radial-gradient(ellipse at 50% 42%, #0d2140 0%, #071731 50%, #030b19 100%)';
const FIELD_BLUE = '#9ad8ff';

type V3 = { x: number; y: number; z: number };
type Pl = { cx: number; cy: number; r: number };

/** Field-line geometry of one planet in planet radii (y up, z toward the viewer), from the dipole's frame. */
const makeGeom = (d: number, tiltDeg: number) => {
  const ta = (tiltDeg * Math.PI) / 180;
  const ct = Math.cos(ta);
  const st = Math.sin(ta);
  // point at distance rr from the dipole centre, angle th from its north axis, in the half-plane at azimuth ph
  const at = (rr: number, th: number, ph: number): V3 => {
    const rho = rr * Math.sin(th);
    const x = rho * Math.cos(ph);
    const y = rr * Math.cos(th);
    // lean the magnetic axis `tilt` degrees clockwise on screen, about the dipole centre
    return { x: x * ct + y * st, y: d - x * st + y * ct, z: rho * Math.sin(ph) };
  };
  return { at };
};

const len3 = (p: V3) => Math.sqrt(p.x * p.x + p.y * p.y + p.z * p.z);
const hidden = (p: V3) => len3(p) < 1 || (p.z < 0 && p.x * p.x + p.y * p.y < 1);

/** Sample a curve, keep what is visible, and return SVG path runs on screen. */
const runsOf = (pts: V3[], keep: (i: number) => boolean, pl: Pl): string[] => {
  const runs: string[] = [];
  let cur: string[] = [];
  pts.forEach((p, i) => {
    if (keep(i) && !hidden(p)) {
      cur.push(`${cur.length ? 'L' : 'M'}${(pl.cx + pl.r * p.x).toFixed(1)},${(pl.cy - pl.r * p.y).toFixed(1)}`);
    } else if (cur.length) {
      if (cur.length > 1) runs.push(cur.join(' '));
      cur = [];
    }
  });
  if (cur.length > 1) runs.push(cur.join(' '));
  return runs;
};

type Stroke = { d: string; o: number };

const fieldStrokes = (ctx: ShotCtx, f: FieldSpec, pl: Pl): { lines: Stroke[]; eqReal: [V3, V3] | null; eqMag: [V3, V3] | null; eqO: number } => {
  const n = Math.max(1, Math.round(f.lines ?? 4));
  const inner = f.inner ?? 1.5;
  const reach = f.reach ?? 3.2;
  const planes = Math.max(1, Math.round(f.planes ?? 3));
  const d = ctx.N(f.offset, 0);
  const tilt = ctx.N(f.axisTilt, 0);
  const spin = (ctx.N(f.spin ?? (planes > 1 ? { rate: 6 } : 0), 0) * Math.PI) / 180;
  const op = ctx.N(f.opacity, 0.9);
  const g = makeGeom(d, tilt);
  const drawAt = f.drawAt === undefined ? null : ctx.T(f.drawAt);
  const dur = f.drawDur ?? 1.2;
  const stagger = f.stagger ?? 0.12;
  const prog = (k: number) =>
    drawAt === null ? 1 : interpolate(ctx.t, [drawAt + k * stagger, drawAt + k * stagger + dur], [0, 1], { ...clamp, easing: EASES.inOutQuad });
  const lines: Stroke[] = [];
  const S = 260;
  for (let k = 0; k < n; k++) {
    const L = n === 1 ? inner : inner + ((reach - inner) * k) / (n - 1);
    const p = prog(k);
    if (p <= 0) continue;
    for (let j = 0; j < 2 * planes; j++) {
      const ph = spin + (j * Math.PI) / planes;
      const pts: V3[] = [];
      for (let i = 0; i <= S; i++) {
        const th = 0.02 + ((Math.PI - 0.04) * i) / S;
        const s = Math.sin(th);
        pts.push(g.at(L * s * s, th, ph));
      }
      const out = pts.map((q) => len3(q) >= 1);
      const first = out.indexOf(true);
      const last = out.lastIndexOf(true);
      if (first < 0) continue;
      // grow from both footpoints toward the far side of the loop
      const m = Math.max(1, last - first);
      const keep = (i: number) => {
        const u = (i - first) / m;
        return u >= 0 && u <= 1 && (u <= p / 2 || u >= 1 - p / 2);
      };
      const facing = Math.abs(Math.cos(ph));
      // a plane seen edge-on draws all its loops on top of one another along the axis: a bright vertical bar through
      // the planet (DC-02 chunk check, 2026-12-18). Fade those planes out as they turn edge-on.
      const edge = Math.min(1, Math.max(0, (facing - 0.12) / 0.3));
      const o = op * (0.32 + 0.68 * facing) * edge * (Math.sin(ph) < -1e-6 ? 0.6 : 1);
      runsOf(pts, keep, pl).forEach((dd) => lines.push({ d: dd, o }));
    }
  }
  // open lines out of each pole: footpoints spread over the same polar cap, so more lines = denser there
  const poles = f.poles;
  if (poles && ((poles.north ?? 0) > 0 || (poles.south ?? 0) > 0)) {
    const pAt = poles.at ?? f.drawAt;
    const pp = pAt === undefined ? 1 : interpolate(ctx.t, [ctx.T(pAt), ctx.T(pAt) + dur], [0, 1], { ...clamp, easing: EASES.inOutQuad });
    const far = poles.reach ?? reach + 0.6;
    const cap = (28 * Math.PI) / 180;
    const side = (count: number, north: boolean) => {
      for (let i = 0; i < count; i++) {
        const a = cap * ((i + 0.5) / count); // angle from the magnetic axis
        const ph = spin + (i % 2 ? Math.PI : 0);
        const thF = north ? a : Math.PI - a;
        const c = Math.cos(thF);
        const rF = -d * c + Math.sqrt(d * d * c * c - d * d + 1); // dipole centre to the surface along thF
        const s0 = Math.sin(thF);
        const L = rF / Math.max(1e-6, s0 * s0);
        const pts: V3[] = [];
        for (let k = 0; k <= 120; k++) {
          const th = north ? thF + (k / 120) * (Math.PI / 2 - thF) : thF - (k / 120) * (thF - Math.PI / 2);
          const s = Math.sin(th);
          const q = g.at(L * s * s, th, ph);
          if (len3(q) > far) break;
          pts.push(q);
        }
        const nP = pts.length;
        if (nP < 2) continue;
        // fade toward the outer end: five pieces, each a little fainter
        for (let piece = 0; piece < 5; piece++) {
          const a0 = Math.floor((piece * (nP - 1)) / 5);
          const a1 = Math.floor(((piece + 1) * (nP - 1)) / 5);
          const keep = (ii: number) => ii >= a0 && ii <= a1 && ii / (nP - 1) <= pp;
          const o = op * (1 - piece * 0.19) * (Math.abs(Math.cos(ph)) > 0.5 ? 1 : 0.6);
          runsOf(pts, keep, pl).forEach((dd) => lines.push({ d: dd, o }));
        }
      }
    };
    side(poles.north ?? 0, true);
    side(poles.south ?? 0, false);
  }
  const eq = f.equator;
  const span = eq?.span ?? 2.4;
  const ta = (tilt * Math.PI) / 180;
  const eqReal: [V3, V3] | null = eq && eq.real !== false ? [{ x: -span, y: 0, z: 0 }, { x: span, y: 0, z: 0 }] : null;
  const eqMag: [V3, V3] | null =
    eq && eq.magnetic !== false
      ? [
          { x: -span * Math.cos(ta), y: d + span * Math.sin(ta), z: 0 },
          { x: span * Math.cos(ta), y: d - span * Math.sin(ta), z: 0 },
        ]
      : null;
  const eqO = eq ? ctx.pop(eq.at) : 0;
  return { lines, eqReal, eqMag, eqO };
};

const DiscImage: React.FC<{ src: string; pl: Pl; id: string }> = ({ src, pl, id }) => (
  <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0 }}>
    <defs>
      <clipPath id={`${id}-clip`}><circle cx={pl.cx} cy={pl.cy} r={pl.r} /></clipPath>
    </defs>
    <image href={staticFile(src)} x={pl.cx - pl.r} y={pl.cy - pl.r} width={2 * pl.r} height={2 * pl.r} clipPath={`url(#${id}-clip)`}
      preserveAspectRatio="xMidYMid slice" />
  </svg>
);

export const FieldLinesShot: React.FC<{ spec: FieldLinesSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const stars = evalStars(ctx, spec.stars, 0.45);
  const z = ctx.N(spec.zoom ?? { from: 1, to: 1.03, ease: 'linear' }, 1);
  if (!spec.planets?.length) throw new Error('fieldLines needs "planets" (one or two)');
  const pls = spec.planets.map((p: FieldPlanetSpec) => {
    const cx = ctx.N(p.cx, GW / 2);
    const cy = ctx.N(p.cy, GH / 2);
    return { spec: p, pl: { cx: GW / 2 + (cx - GW / 2) * z, cy: GH / 2 + (cy - GH / 2) * z, r: ctx.N(p.r, 200) * z } };
  });
  const textured: Body[] = pls
    .filter(({ spec: p }) => p.kind === 'textured')
    .map(({ spec: p, pl }) => ({ kind: 'textured', texture: p.map, x: pl.cx, y: pl.cy, r: pl.r, tiltX: 0.1, spinMul: 1 }));
  const texturedSpin = ctx.N(pls.find(({ spec: p }) => p.kind === 'textured')?.spec.spin, 0);
  return (
    <AbsoluteFill style={{ background: spec.background ?? NAVY }}>
      {spec.grid ? <BlueprintGrid ctx={ctx} /> : <GlobeStars dx={stars.dx} dy={stars.dy} fade={stars.fade} />}
      {pls.map(({ spec: p, pl }, i) => {
        const kind = p.kind ?? 'globe';
        if (kind === 'image') {
          if (!p.map) throw new Error('fieldLines: an "image" planet needs "map" (the disc picture)');
          return <DiscImage key={i} src={p.map} pl={pl} id={`${ctx.uid}-p${i}`} />;
        }
        if (kind === 'globe') {
          // a planet can open like the globe shot, so a cut-open Mercury can sit beside the Moon or a cut-open Earth
          // in one 3D scene instead of a flat diagram (DC-02 hook look pilot, 2026-12-18)
          const cs = p.cutaway ? cutState(ctx, { cutaway: p.cutaway }) : null;
          const v = { ...GLOBE_DEFAULTS, ...evalView(ctx, p.view), cx: pl.cx, cy: pl.cy, radiusPx: pl.r, ...(cs ? { cut: cs.cut, slice: cs.slice } : {}) };
          return <MercuryGlobe key={i} v={v} mapSrc={p.map ?? MERCURY_MAP} section={sectionLook(p.section)} />;
        }
        return null;
      })}
      {textured.length ? <Bodies bodies={textured} spin={texturedSpin} uid={ctx.uid} /> : null}
      <Overlay>
        {pls.map(({ spec: p, pl }, i) => {
          if (!p.field) return null;
          const f = p.field;
          const col = f.color ?? FIELD_BLUE;
          const w = f.width ?? 3;
          const g = fieldStrokes(ctx, f, pl);
          const scr = (q: V3) => ({ x: pl.cx + pl.r * q.x, y: pl.cy - pl.r * q.y });
          const eqLine = (e: [V3, V3], dashed: boolean, key: string) => {
            const a = scr(e[0]);
            const b = scr(e[1]);
            return (
              <g key={key} opacity={g.eqO}>
                <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke="#000" strokeOpacity={0.35} strokeWidth={dashed ? 6 : 8}
                  strokeDasharray={dashed ? '14 12' : undefined} />
                <line x1={a.x} y1={a.y} x2={b.x} y2={b.y} stroke={dashed ? '#FFFFFF' : col} strokeOpacity={dashed ? 0.75 : 0.95}
                  strokeWidth={dashed ? 2.5 : 3.5} strokeDasharray={dashed ? '14 12' : undefined} />
              </g>
            );
          };
          return (
            <g key={i}>
              {g.lines.map((s, k) => (
                <path key={`gl${k}`} d={s.d} fill="none" stroke={col} strokeOpacity={0.16 * s.o} strokeWidth={w * 3.6} strokeLinecap="round" strokeLinejoin="round" />
              ))}
              {g.lines.map((s, k) => (
                <path key={`ln${k}`} d={s.d} fill="none" stroke={col} strokeOpacity={s.o} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" />
              ))}
              {g.eqReal && g.eqO > 0 ? eqLine(g.eqReal, true, 'eqr') : null}
              {g.eqMag && g.eqO > 0 ? eqLine(g.eqMag, false, 'eqm') : null}
            </g>
          );
        })}
        {pls.map(({ spec: p, pl }, i) =>
          (p.labels ?? []).map((l, j) => (
            <Label key={`${i}-${j}`} x={pl.cx + (l.dx ?? 0) * z} y={pl.cy + (l.dy ?? 0) * z} text={l.text} t={labelT(ctx, l)} size={l.size}
              anchor={l.anchor ?? 'middle'} box={l.box ?? true} />
          )),
        )}
      </Overlay>
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};
