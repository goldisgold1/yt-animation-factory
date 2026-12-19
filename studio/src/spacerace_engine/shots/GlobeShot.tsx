/**
 * globe: the photoreal 3D planet (MercuryGlobe: approved MT3D light law, limb, stars, soft focus) with an optional
 * octant cutaway and a centre-to-pole ruler. Planet-agnostic: map texture and section look are props.
 * Also exports the helpers the orbits shot uses.
 */
import React from 'react';
import { AbsoluteFill, Easing, interpolate, random } from 'remotion';
import * as THREE from 'three';
import {
  EARTH_SECTION, GH, GLOBE_DEFAULTS, GW, GlobeStars, GlobeView, GravityTint, InteriorFx, MERCURY_MAP, MERCURY_SECTION, MercuryGlobe, SectionLook,
  SunGlare, cameraDistance, planetQuat, projectLocal,
} from '../episodes/dc02_mercury/MercuryGlobe';
import { EASES, clamp, type ShotCtx, type TimeVal } from './time';
import type {
  GlobeShot as GlobeShotSpec, GlobeViewSpec, GravitySpec, LibrationSpec, RulerSpec, SectionRef, SparkleAt, StarsSpec,
} from './types';
import { Decor, IllustrationTag, LEMON, Label, Overlay } from './ui';
import { NasaSky, SunFlare, Vignette } from './Cinematic';

export const sectionLook = (s: SectionRef | undefined): SectionLook => {
  if (s === undefined || s === 'mercury') return MERCURY_SECTION;
  if (s === 'earth') return EARTH_SECTION;
  if (typeof s === 'string') throw new Error(`unknown section "${s}": use "mercury", "earth" or {core, inner, mantle}`);
  return s;
};

export const evalView = (ctx: ShotCtx, v: GlobeViewSpec | undefined): GlobeView => {
  const d = GLOBE_DEFAULTS;
  const s = v ?? {};
  return {
    ...d,
    cx: ctx.N(s.cx, d.cx),
    cy: ctx.N(s.cy, d.cy),
    radiusPx: ctx.N(s.radiusPx, d.radiusPx),
    yaw: ctx.N(s.yaw, d.yaw),
    tilt: ctx.N(s.tilt, d.tilt),
    roll: ctx.N(s.roll, d.roll),
    sun: s.sun ? [ctx.N(s.sun[0], 0), ctx.N(s.sun[1], 0), ctx.N(s.sun[2], 0)] : d.sun,
    expo: ctx.N(s.expo, d.expo),
    sliceDir: s.sliceDir ?? d.sliceDir,
    relief: ctx.N(s.relief, d.relief),
    ...(s.halo !== undefined ? { halo: ctx.N(s.halo, 1) } : {}),
    ...(s.reliefSmooth !== undefined ? { reliefSmooth: ctx.N(s.reliefSmooth, 1) } : {}),
    ...(s.sat !== undefined ? { sat: ctx.N(s.sat, 0.06) } : {}),
    ...(s.haloColor ? { haloColor: s.haloColor } : {}),
    ...(s.reliefExact ? { reliefExact: true } : {}),
  };
};

export const evalStars = (ctx: ShotCtx, s: StarsSpec | undefined, fadeDefault = 1) => ({
  dx: ctx.N(s?.dx, 0),
  dy: ctx.N(s?.dy, 0),
  fade: ctx.N(s?.fade, fadeDefault),
});

// The ruler runs up the edge where the octant's two upright faces meet: from the centre to the north pole.
const rulerPt = (f: number): [number, number, number] => [0.012, f, 0.012];

type RulerProps = {
  v: GlobeView;
  coreFrac: number;
  showCore: number;
  show85: number;
  showShell: number;
  drawT: number;
  texts: { core: string; coreSub: string; shell: string };
};

// Copied from the pilot's CutawayRuler: a faint white guide over the whole radius, the core part bold lemon in the
// core shot, only the shell part bold in the shell shot, labels outside the planet on level leader lines.
const CutawayRuler: React.FC<RulerProps> = ({ v, coreFrac, showCore, show85, showShell, drawT, texts }) => {
  const c0 = projectLocal(rulerPt(0), v);
  const c85 = projectLocal(rulerPt(coreFrac), v);
  const c1 = projectLocal(rulerPt(1), v);
  const tip = { x: c0.x + (c1.x - c0.x) * drawT, y: c0.y + (c1.y - c0.y) * drawT };
  const nx = -(c1.y - c0.y);
  const ny = c1.x - c0.x;
  const nl = Math.hypot(nx, ny) || 1;
  const labelX = Math.min(GW - 470, v.cx + v.radiusPx * 1.06 + 50);
  const shellMid = { x: (c85.x + c1.x) / 2, y: (c85.y + c1.y) / 2 };
  const tick = (p: { x: number; y: number }, k = 16) => (
    <line x1={p.x - (nx / nl) * k} y1={p.y - (ny / nl) * k} x2={p.x + (nx / nl) * k} y2={p.y + (ny / nl) * k} stroke={LEMON} strokeWidth={3} />
  );
  const k = Math.min(drawT / coreFrac, 1);
  const coreTip = { x: c0.x + (c85.x - c0.x) * k, y: c0.y + (c85.y - c0.y) * k };
  const shellMode = showShell > 0 || showCore === 0;
  return (
    <Overlay>
      <g opacity={Math.min(1, drawT * 4) * 0.45}>
        <line x1={c0.x} y1={c0.y} x2={tip.x} y2={tip.y} stroke="#FFFFFF" strokeWidth={2} strokeDasharray="8 8" />
      </g>
      <g filter="url(#pgGlow)" opacity={Math.min(1, drawT * 4)}>
        {!shellMode ? <line x1={c0.x} y1={c0.y} x2={coreTip.x} y2={coreTip.y} stroke={LEMON} strokeWidth={4} /> : null}
        {tick(c0, 12)}
        {drawT > coreFrac - 0.01 ? tick(c85) : null}
        {drawT > 0.99 ? tick(c1, 12) : null}
      </g>
      <g opacity={showShell} filter="url(#pgGlow)">
        <line x1={c85.x} y1={c85.y} x2={c1.x} y2={c1.y} stroke={LEMON} strokeWidth={7} />
      </g>
      {/* no filter on the level leader lines: a filter on a perfectly level line has a zero-height box */}
      <g opacity={showCore}>
        <line x1={c85.x + 18} y1={c85.y} x2={labelX - 14} y2={c85.y} stroke={LEMON} strokeWidth={2.5} />
      </g>
      <Label x={labelX} y={c85.y + 14} text={texts.core} t={showCore} size={44} />
      <Label x={labelX} y={c85.y + 60} text={texts.coreSub} t={show85} size={32} />
      <g opacity={showShell}>
        <line x1={shellMid.x + 10} y1={shellMid.y} x2={labelX - 14} y2={shellMid.y} stroke={LEMON} strokeWidth={2.5} />
      </g>
      <Label x={labelX} y={shellMid.y + 13} text={texts.shell} t={showShell} size={36} />
    </Overlay>
  );
};

export const cutState = (ctx: ShotCtx, spec: Pick<GlobeShotSpec, 'cutaway'>): { cut: boolean; slice: number; tag: boolean } => {
  const c = spec.cutaway ?? { mode: 'none' as const };
  const inOutCubic = Easing.inOut(Easing.cubic);
  switch (c.mode) {
    case 'none':
      return { cut: false, slice: 0, tag: false };
    case 'closed':
      return { cut: true, slice: 0, tag: true };
    case 'open':
      return { cut: true, slice: 1, tag: true };
    case 'open-at': {
      const s = ctx.T(c.at);
      const cut = ctx.t >= s;
      return { cut, slice: interpolate(ctx.t, [s, s + (c.dur ?? 1.4)], [0, 1], { ...clamp, easing: inOutCubic }), tag: cut };
    }
    case 'close-at': {
      const slice = interpolate(ctx.t, [ctx.T(c.at), ctx.T(c.until)], [1, 0], { ...clamp, easing: inOutCubic });
      return { cut: true, slice, tag: slice > 0.002 };
    }
    default:
      throw new Error(`unknown cutaway mode ${JSON.stringify(c)}`);
  }
};

const rulerOf = (ctx: ShotCtx, r: RulerSpec, v: GlobeView, coreFrac: number) => {
  const drawT = ctx.N(r.draw, 0);
  if (!(drawT > 0)) return null;
  const at = (x?: { at: TimeVal }) => (x ? ctx.pop(x.at) : 0);
  return (
    <CutawayRuler
      v={v}
      coreFrac={coreFrac}
      drawT={drawT}
      showCore={at(r.core)}
      show85={at(r.coreSub)}
      showShell={at(r.shell)}
      texts={{ core: r.core?.text ?? '', coreSub: r.coreSub?.text ?? '', shell: r.shell?.text ?? '' }}
    />
  );
};

/** Libration: rock the planet about its spin axis (added to the yaw), eased in over the first half period. */
export const librationYaw = (ctx: ShotCtx, lib: LibrationSpec | undefined): number => {
  if (!lib) return 0;
  const p = lib.period ?? 2.4;
  if (!(p > 0)) throw new Error('libration.period must be above 0 s');
  const x = ctx.t - ctx.T(lib.since ?? '@start');
  if (x <= 0) return 0;
  const env = EASES.smooth(Math.min(1, x / (p / 2)));
  return ctx.N(lib.amp, 0) * env * Math.sin((2 * Math.PI * x) / p);
};

/** The gravity map's state at this frame (painting runs from t0 to t1). */
export const gravityTint = (ctx: ShotCtx, g: GravitySpec | undefined): GravityTint | undefined => {
  if (!g) return undefined;
  const a = ctx.T(g.t0);
  const b = ctx.T(g.t1);
  return {
    amount: ctx.N(g.opacity, 0.75),
    reveal: b > a ? interpolate(ctx.t, [a, b], [0, 1], { ...clamp, easing: EASES.inOutQuad }) : ctx.t >= a ? 1 : 0,
    detail: g.detail ?? 1,
    sweep: g.sweep ?? 'down',
    lon0: g.lon0 ?? 0,
    seed: g.seed ?? 1,
  };
};

const timesOf = (ctx: ShotCtx, s: SparkleAt | undefined): number[] =>
  s === undefined ? [] : (Array.isArray(s) ? s : [s]).map((x) => ctx.T(x));

/** How much a sparkle lifts the glow: a quick rise, then a soft fall over about a second. */
const sparkleEnv = (t: number, times: number[]) =>
  times.reduce((acc, s) => {
    const x = t - s;
    if (x < 0 || x > 2) return acc;
    return Math.max(acc, x < 0.15 ? x / 0.15 : Math.exp(-(x - 0.15) / 0.45));
  }, 0);

// A point on one of the three cut faces (planet frame), at radius r and angle a (0..pi/2) within the quarter disc,
// and the face's normal looking into the gap.
const FACE_PT: Record<'x0' | 'y0' | 'z0', (r: number, a: number) => [number, number, number]> = {
  z0: (r, a) => [r * Math.cos(a), r * Math.sin(a), 0],
  x0: (r, a) => [0, r * Math.sin(a), r * Math.cos(a)],
  y0: (r, a) => [r * Math.cos(a), 0, r * Math.sin(a)],
};
const FACE_N: Record<'x0' | 'y0' | 'z0', [number, number, number]> = { z0: [0, 0, 1], x0: [1, 0, 0], y0: [0, 1, 0] };

type Glint = { x: number; y: number; s: number; o: number; rot: number; cool: boolean };

/** Glints along a circle on the cut faces: each lives about 0.5 s, staggered over 0.8 s after every sparkle time. */
const glintsOn = (ctx: ShotCtx, v: GlobeView, times: number[], r: number, salt: string, cool: boolean, open: number): Glint[] => {
  if (!times.length || open <= 0) return [];
  const q = planetQuat(v);
  const cam = new THREE.Vector3(0, 0, cameraDistance(v.radiusPx));
  const out: Glint[] = [];
  const faces = ['z0', 'x0', 'y0'] as const;
  times.forEach((s, k) => {
    for (let i = 0; i < 15; i++) {
      const life = 0.5;
      const u = (ctx.t - s - 0.8 * random(`gl-d-${salt}-${k}-${i}`)) / life;
      if (u <= 0 || u >= 1) continue;
      const face = faces[i % 3];
      const a = (0.1 + 0.8 * random(`gl-a-${salt}-${k}-${i}`)) * (Math.PI / 2);
      const p = FACE_PT[face](r, a);
      const n = new THREE.Vector3(...FACE_N[face]).applyQuaternion(q);
      const pw = new THREE.Vector3(...p).applyQuaternion(q);
      if (n.dot(cam.clone().sub(pw)) <= 0) continue; // this face looks away from the camera
      const sp = projectLocal(p, v);
      if (sp.x < -80 || sp.x > GW + 80 || sp.y < -80 || sp.y > GH + 80) continue;
      const pulse = Math.sin(Math.PI * u);
      out.push({
        x: sp.x,
        y: sp.y,
        s: Math.min(90, Math.max(22, v.radiusPx * 0.1)) * (0.6 + 0.6 * random(`gl-s-${salt}-${k}-${i}`)) * (0.6 + 0.4 * pulse),
        o: Math.pow(pulse, 1.4) * open,
        rot: -12 + 24 * random(`gl-r-${salt}-${k}-${i}`),
        cool,
      });
    }
  });
  return out;
};

const star = (l: number, w: number) => `M0,${-l} L${w},${-w} L${l},0 L${w},${w} L0,${l} L${-w},${w} L${-l},0 L${-w},${-w} Z`;

const Glints: React.FC<{ glints: Glint[] }> = ({ glints }) =>
  glints.length ? (
    <Overlay>
      {glints.map((g, i) => (
        <g key={i} transform={`translate(${g.x.toFixed(1)} ${g.y.toFixed(1)}) rotate(${g.rot.toFixed(1)})`} opacity={g.o}>
          <circle r={g.s * 0.9} fill={g.cool ? '#bfe4ff' : '#ffe2a8'} opacity={0.4} filter="url(#pgSoft14)" />
          <path d={star(g.s, g.s * 0.09)} fill="#FFFFFF" />
          <path d={star(g.s * 0.45, g.s * 0.07)} fill="#FFFFFF" opacity={0.8} transform="rotate(45)" />
          <circle r={g.s * 0.16} fill="#FFFFFF" />
        </g>
      ))}
    </Overlay>
  ) : null;

export const GlobeShot: React.FC<{ spec: GlobeShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const cs = cutState(ctx, spec);
  const base = evalView(ctx, spec.view);
  const view: GlobeView = { ...base, yaw: base.yaw + librationYaw(ctx, spec.libration), cut: cs.cut, slice: cs.slice };
  const stars = evalStars(ctx, spec.stars, Math.min(1, view.expo + 0.3));
  const glare = ctx.N(spec.glare, 0);
  const look = sectionLook(spec.section);
  const tag = spec.tag ?? (cs.tag || !!spec.gravity);
  const sky = spec.sky;
  const flare = spec.flare;
  const ic = spec.innerCore;
  const db = spec.diamondBand;
  const icTimes = timesOf(ctx, ic?.sparkleAt);
  const dbTimes = timesOf(ctx, db?.sparkleAt);
  const interior: InteriorFx | undefined =
    ic || db
      ? {
          inner: ic ? { frac: ic.frac ?? 0.5, show: ctx.N(ic.show, 1), glow: ctx.N(ic.glow, 0) + 0.8 * sparkleEnv(ctx.t, icTimes) } : undefined,
          band: db ? { width: db.width ?? 0.025, show: ctx.N(db.show, 1), glow: ctx.N(db.glow, 0) + 0.9 * sparkleEnv(ctx.t, dbTimes) } : undefined,
        }
      : undefined;
  const open = cs.cut ? interpolate(cs.slice, [0.45, 0.9], [0, 1], clamp) : 0;
  const glints = [
    ...(ic ? glintsOn(ctx, view, icTimes, (ic.frac ?? 0.5) * look.core, 'ic', false, open * Math.min(1, ctx.N(ic.show, 1))) : []),
    ...(db ? glintsOn(ctx, view, dbTimes, look.core - (db.width ?? 0.025) / 2, 'db', true, open * Math.min(1, ctx.N(db.show, 1))) : []),
  ];
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      {sky ? (
        <NasaSky u={sky.u ?? 0.5} v={sky.v ?? 0.5} zoom={sky.zoom ?? 2.4} roll={sky.roll ?? 0} opacity={ctx.N(sky.opacity, 0.35)}
          dx={ctx.N(sky.dx, 0)} dy={ctx.N(sky.dy, 0)} />
      ) : (
        <GlobeStars dx={stars.dx} dy={stars.dy} fade={stars.fade} />
      )}
      {glare > 0 ? <SunGlare sun={view.sun} strength={glare} /> : null}
      <MercuryGlobe v={view} mapSrc={spec.map ?? MERCURY_MAP} section={look} interior={interior} tint={gravityTint(ctx, spec.gravity)} />
      <Glints glints={glints} />
      {flare ? <SunFlare x={ctx.N(flare.x, 0)} y={ctx.N(flare.y, 0)} strength={ctx.N(flare.strength, 1)} size={flare.size ?? 40} /> : null}
      <Vignette strength={spec.vignette ?? 0} />
      {tag ? <IllustrationTag /> : null}
      {spec.ruler ? rulerOf(ctx, spec.ruler, view, look.core) : null}
      <Decor ctx={ctx} spec={spec} tag={false} />
    </AbsoluteFill>
  );
};
