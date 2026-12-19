/**
 * 2D diagram shots, painted like the 3D (pilot round 2: flat circles beside a textured 3D Moon read as cheap).
 * map: outlines by name, region names, a route that draws on, cities with dots and labels; slow zoom.
 * sections: painted cross-sections side by side at the same size (the 3D cutaway's painter).
 * scenarioImpact: a giant impact strips the rocky mantle (debris, flash, the core left behind).
 * scenarioMigrate: a planet born on a far orbit is knocked onto a near one.
 * black: nothing (the grain still runs).
 */
import React, { useMemo } from 'react';
import { AbsoluteFill, Easing, interpolate, random } from 'remotion';
import { GH, GW, GlobeStars, R_CORE, SectionLook, makeSectionCanvas } from '../episodes/dc02_mercury/MercuryGlobe';
import { evalStars, sectionLook } from './GlobeShot';
import { OUTLINES } from './outlines';
import { clamp, type ShotCtx } from './time';
import type {
  BlackShot as BlackShotSpec, MapShot as MapShotSpec, ScenarioImpactShot as ImpactSpec, ScenarioMigrateShot as MigrateSpec,
  SectionsShot as SectionsShotSpec, XY,
} from './types';
import { CREDIT_FONT, Decor, Ground2D, LEMON, Label, Overlay, labelT } from './ui';
import { BlueprintGrid } from './ChartShot';

// ---------- map ----------
export const MapShot: React.FC<{ spec: MapShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  let lon0: number;
  let lat0: number;
  let k: number;
  if (spec.center) {
    [lon0, lat0] = spec.center;
    k = spec.pxPerDeg ?? 300;
  } else if (spec.bbox) {
    const [w, s, e, n] = spec.bbox;
    const m = spec.margin ?? 0.1;
    lon0 = (w + e) / 2;
    lat0 = (s + n) / 2;
    const cosL = Math.cos((lat0 * Math.PI) / 180);
    k = Math.min((GW * (1 - 2 * m)) / ((e - w) * cosL), (GH * (1 - 2 * m)) / (n - s));
  } else {
    throw new Error('map shot needs center + pxPerDeg, or bbox');
  }
  const proj = ([lon, lat]: XY) => ({
    x: GW / 2 + (lon - lon0) * k * Math.cos((lat0 * Math.PI) / 180),
    y: GH / 2 - (lat - lat0) * k,
  });
  const outlines = spec.outlines ? OUTLINES[spec.outlines] : undefined;
  if (spec.outlines && !outlines) throw new Error(`unknown outlines "${spec.outlines}"; known: ${Object.keys(OUTLINES).join(', ')}`);
  const hi = new Set(spec.highlight ?? []);
  const zoom = ctx.N(spec.zoom, 1);
  const route = spec.route;
  const pts = route ? route.points.map(proj) : [];
  const seg = pts.slice(1).map((p, i) => Math.hypot(p.x - pts[i].x, p.y - pts[i].y));
  const total = seg.reduce((a, b) => a + b, 0);
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
  const drawT = route ? ctx.N(route.draw, 1) : 0;
  const cities = (spec.cities ?? []).map((c) => ({ c, p: proj(c.lonlat) }));
  return (
    <AbsoluteFill style={{ background: spec.background ?? 'radial-gradient(ellipse at 20% 80%, #0b1a2c 0%, #071220 55%, #040a14 100%)' }}>
      <Overlay>
        <g transform={`translate(${GW / 2} ${GH / 2}) scale(${zoom}) translate(${-GW / 2} ${-GH / 2})`}>
          {outlines
            ? Object.entries(outlines).map(([code, rings]) =>
                rings.map((r, i) => (
                  <path key={`${code}-${i}`} d={r.map((p, j) => { const q = proj(p); return `${j ? 'L' : 'M'}${q.x.toFixed(1)},${q.y.toFixed(1)}`; }).join(' ') + 'Z'}
                    fill={hi.has(code) ? '#3a3a3d' : '#2c2c30'} stroke="#6b6b72" strokeWidth={2.5} />
                )),
              )
            : null}
          {(spec.regions ?? []).map((r, i) => {
            const q = proj(r.lonlat);
            const sea = r.kind === 'sea';
            return (
              <text key={`rg${i}`} x={q.x} y={q.y} textAnchor="middle" fill={sea ? 'rgba(150,190,230,0.5)' : 'rgba(255,255,255,0.42)'} fontFamily={CREDIT_FONT}
                fontSize={r.size ?? (sea ? 28 : 30)} fontStyle={sea ? 'italic' : undefined} letterSpacing={sea ? 4 : 6}>{r.text}</text>
            );
          })}
          {route ? (
            <path d={d} fill="none" stroke={LEMON} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" filter="url(#pgGlow)"
              strokeDasharray={total} strokeDashoffset={total * (1 - drawT)} />
          ) : null}
          {cities.map(({ c, p }, i) => (
            <g key={`cd${i}`} opacity={c.dotAt === undefined ? 1 : ctx.pop(c.dotAt)}>
              <circle cx={p.x} cy={p.y} r={14} fill="#FFFFFF" />
              <circle cx={p.x} cy={p.y} r={26} fill="none" stroke="#FFFFFF" strokeWidth={3} opacity={0.5} />
            </g>
          ))}
          {cities.map(({ c, p }, i) => (
            <Label key={`cl${i}`} x={p.x + (c.dx ?? 0)} y={p.y + (c.dy ?? 0)} text={c.text} t={labelT(ctx, c)} size={c.size} anchor={c.anchor} box={c.box} />
          ))}
          {route?.label && pts.length > 1 ? (
            <Label x={(pts[0].x + pts[pts.length - 1].x) / 2 + (route.label.dx ?? 0)} y={(pts[0].y + pts[pts.length - 1].y) / 2 + (route.label.dy ?? 0)}
              text={route.label.text} t={labelT(ctx, route.label)} size={route.label.size} anchor={route.label.anchor} box={route.label.box} />
          ) : null}
        </g>
      </Overlay>
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};

// ---------- sections ----------
const SectionDisc: React.FC<{ cx: number; cy: number; r: number; look: SectionLook; id: string }> = ({ cx, cy, r, look, id }) => {
  const key = JSON.stringify(look);
  const url = useMemo(() => makeSectionCanvas({ ...look, size: 1024 }).toDataURL('image/png'), [key]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <g>
      <defs>
        <clipPath id={`${id}-clip`}><circle cx={cx} cy={cy} r={r} /></clipPath>
        <radialGradient id={`${id}-shade`} cx="35%" cy="30%" r="75%">
          <stop offset="0%" stopColor="#ffffff" stopOpacity={0.1} />
          <stop offset="60%" stopColor="#000000" stopOpacity={0} />
          <stop offset="100%" stopColor="#000000" stopOpacity={0.35} />
        </radialGradient>
      </defs>
      <image href={url} x={cx - r} y={cy - r} width={2 * r} height={2 * r} clipPath={`url(#${id}-clip)`} />
      <circle cx={cx} cy={cy} r={r} fill={`url(#${id}-shade)`} />
      <circle cx={cx} cy={cy} r={r} fill="none" stroke="#8a7d70" strokeWidth={3} />
    </g>
  );
};

export const SectionsShot: React.FC<{ spec: SectionsShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const stars = evalStars(ctx, spec.stars);
  const zoom = ctx.N(spec.zoom, 1);
  const pan = ctx.N(spec.pan, 0);
  const { cy, r } = spec;
  return (
    <AbsoluteFill>
      {spec.background ? <AbsoluteFill style={{ background: spec.background }} /> : spec.ground !== false ? <Ground2D /> : null}
      {spec.grid ? <BlueprintGrid ctx={ctx} /> : <GlobeStars dx={stars.dx} dy={stars.dy} fade={stars.fade} />}
      <Overlay>
        <g transform={`translate(${pan} 0) translate(${GW / 2} ${cy}) scale(${zoom}) translate(${-GW / 2} ${-cy})`}>
          {spec.discs.map((dd, i) => <SectionDisc key={i} id={`${ctx.uid}-d${i}`} cx={dd.cx} cy={cy} r={r} look={sectionLook(dd.look)} />)}
        </g>
        {spec.discs.map((dd, i) =>
          (dd.labels ?? []).map((l, j) => (
            <Label key={`${i}-${j}`} x={dd.cx + (l.dx ?? 0)} y={cy + r + (l.dy ?? 0)} text={l.text} t={labelT(ctx, l)} size={l.size}
              anchor={l.anchor ?? 'middle'} box={l.box} />
          )),
        )}
      </Overlay>
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};

// ---------- scenario: giant impact ----------
// Mantle and core as two painted images: the mantle disc shrinks while the core keeps its size.
const MANTLE_ONLY: SectionLook = { core: 0.001, inner: 0.0005, mantle: ['#4a3e35', '#5a4d42', '#6b5d50'], size: 768 };
const CORE_ONLY: SectionLook = { core: 0.995, inner: 0.49, mantle: ['#2b2420', '#40362f', '#5a4f46'], size: 768 };

const ProtoPlanet: React.FC<{ cx: number; cy: number; R: number; core: number; id: string }> = ({ cx, cy, R, core, id }) => {
  const mantle = useMemo(() => makeSectionCanvas(MANTLE_ONLY).toDataURL('image/png'), []);
  const coreImg = useMemo(() => makeSectionCanvas(CORE_ONLY).toDataURL('image/png'), []);
  return (
    <g>
      <defs>
        <clipPath id={`${id}-clip`}><circle cx={cx} cy={cy} r={R} /></clipPath>
        <clipPath id={`${id}-coreclip`}><circle cx={cx} cy={cy} r={core} /></clipPath>
        <radialGradient id={`${id}-shade`} cx="35%" cy="30%" r="75%">
          <stop offset="0%" stopColor="#ffffff" stopOpacity={0.1} />
          <stop offset="60%" stopColor="#000000" stopOpacity={0} />
          <stop offset="100%" stopColor="#000000" stopOpacity={0.35} />
        </radialGradient>
      </defs>
      <image href={mantle} x={cx - R} y={cy - R} width={2 * R} height={2 * R} clipPath={`url(#${id}-clip)`} />
      <image href={coreImg} x={cx - core} y={cy - core} width={2 * core} height={2 * core} clipPath={`url(#${id}-coreclip)`} />
      <circle cx={cx} cy={cy} r={R} fill={`url(#${id}-shade)`} />
      <circle cx={cx} cy={cy} r={R} fill="none" stroke="#8a7d70" strokeWidth={3} />
    </g>
  );
};

export const ScenarioImpactShot: React.FC<{ spec: ImpactSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  if (spec.look === 'hot') return <HotImpact spec={spec} ctx={ctx} />;
  return <FlatImpact spec={spec} ctx={ctx} />;
};

const FlatImpact: React.FC<{ spec: ImpactSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const { t } = ctx;
  const n = spec.chunks ?? 90;
  // debris flies right and down-right only (clear of the title); seeded, same seeds as the pilot
  const chunks = useMemo(
    () =>
      Array.from({ length: n }, (_, i) => ({
        a: -1.3 + 1.9 * random(`ch-a-${i}`),
        v: 260 + 520 * random(`ch-v-${i}`),
        r: 4 + 16 * random(`ch-r-${i}`) ** 2,
        r0: 0.62 + 0.36 * random(`ch-r0-${i}`),
        g: 70 + Math.floor(60 * random(`ch-g-${i}`)),
      })),
    [n],
  );
  const hit = ctx.T(spec.hit);
  const blast = ctx.T(spec.blast);
  const { cx, cy } = spec;
  const R0 = spec.r;
  const core = spec.coreR;
  const imp = spec.impactor ?? {};
  const [fromX, fromY] = imp.from ?? [1900, 80];
  const aim = imp.aim ?? [0.7, -0.55];
  const impT = interpolate(t, [ctx.start, hit], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const ix = fromX - (fromX - (cx + R0 * aim[0])) * impT;
  const iy = fromY + (cy + R0 * aim[1] - fromY) * impT;
  const flash = interpolate(t, [hit, hit + 0.08, hit + 0.45], [0, 1, 0], clamp);
  const strip = interpolate(t, [hit, blast + 0.6], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const R = R0 + (core / (spec.coreFrac ?? R_CORE) - R0) * strip;
  const fly = Math.max(0, t - hit);
  const stars = evalStars(ctx, spec.stars);
  return (
    <AbsoluteFill>
      {spec.ground !== false ? <Ground2D /> : null}
      <GlobeStars dx={stars.dx} dy={stars.dy} fade={stars.fade} />
      <Overlay>
        {t >= hit
          ? chunks.map((c, i) => {
              const dd = c.v * fly * (1 + 0.6 * strip);
              const x = cx + Math.cos(c.a) * (R0 * c.r0 + dd);
              const y = cy - Math.sin(c.a) * (R0 * c.r0 + dd) + 40 * fly * fly;
              return <circle key={i} cx={x} cy={y} r={c.r} fill={`rgb(${c.g + 40},${c.g + 25},${c.g + 10})`} opacity={Math.max(0, 1 - fly / 2.2)} />;
            })
          : null}
        <ProtoPlanet cx={cx} cy={cy} R={R} core={core} id={`${ctx.uid}-proto`} />
        {impT < 1 ? (
          <g>
            <circle cx={ix} cy={iy} r={imp.r ?? 110} fill="#5d5046" />
            <circle cx={ix} cy={iy} r={imp.r ?? 110} fill="none" stroke="#8a7d70" strokeWidth={3} />
          </g>
        ) : null}
        <circle cx={cx + R0 * 0.62} cy={cy - R0 * 0.5} r={140} fill="#fff1c8" opacity={0.6 * flash} filter="url(#pgSoft14)" />
      </Overlay>
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};

// "hot" look (picture v3, 2026-12-18): the A8 check called the flat impact "tiny flat orange circles with scattered grey
// confetti". Same scenario, drawn full frame: a lit impactor with a glowing trail, a fireball and shock ring at the
// contact point, glowing debris that cools from white to red with motion streaks, and a camera push with a short shake.
// `run` makes it a hit-and-run: the impactor glances off and flies on, dragging a plume. The flat look is unchanged.
const HotImpact: React.FC<{ spec: ImpactSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const { t } = ctx;
  const n = spec.chunks ?? 160;
  const [a0, a1] = spec.spray ?? [-1.3, 0.6];
  const chunks = useMemo(
    () =>
      Array.from({ length: n }, (_, i) => ({
        a: a0 + (a1 - a0) * random(`hc-a-${i}`),
        v: 240 + 700 * random(`hc-v-${i}`) ** 1.5,
        r: 3 + 15 * random(`hc-r-${i}`) ** 2.2,
        r0: 0.15 + 0.35 * random(`hc-r0-${i}`),
        life: (2.4 + 2.6 * random(`hc-l-${i}`)) * (spec.debrisLife ?? 1),
        plume: random(`hc-p-${i}`) < 0.35,
      })),
    [n, a0, a1, spec.debrisLife],
  );
  const hit = ctx.T(spec.hit);
  const blast = ctx.T(spec.blast);
  const { cx, cy } = spec;
  const R0 = spec.r;
  const core = spec.coreR;
  const imp = spec.impactor ?? {};
  const ir = imp.r ?? 110;
  const [fromX, fromY] = imp.from ?? [1900, 80];
  const aim = imp.aim ?? [0.7, -0.55];
  const hx = cx + R0 * aim[0];
  const hy = cy + R0 * aim[1];
  // graze (2026-12-18 chunk check): the impactor's centre stops this many impactor radii outside the contact point, so a
  // glancing hit-and-run overlaps only the edge instead of sliding across the core (0 = head-on, the default)
  const graze = (imp as { graze?: number }).graze ?? 0;
  const gx = hx + aim[0] * ir * graze;
  const gy = hy + aim[1] * ir * graze;
  const impT = interpolate(t, [ctx.start, hit], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const fly = Math.max(0, t - hit);
  // impactor: in along a line to the contact point; with `run` it carries on to run.to after the hit
  const dirX = gx - fromX;
  const dirY = gy - fromY;
  const dLen = Math.max(1e-6, Math.hypot(dirX, dirY));
  let ix = fromX + dirX * impT;
  let iy = fromY + dirY * impT;
  let irNow = ir;
  const run = spec.run;
  if (run && t >= hit) {
    const k = interpolate(fly, [0, run.dur ?? 1.8], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
    ix = gx + (run.to[0] - gx) * k;
    iy = gy + (run.to[1] - gy) * k;
    irNow = ir + ((run.r ?? ir * 0.8) - ir) * Math.min(1, fly / 0.4);
  }
  const showImp = t < hit || !!run;
  const moveX = run && t >= hit ? run.to[0] - gx : dirX;
  const moveY = run && t >= hit ? run.to[1] - gy : dirY;
  const mLen = Math.max(1e-6, Math.hypot(moveX, moveY));
  const ux = moveX / mLen;
  const uy = moveY / mLen;
  const speedGlow = t < hit ? impT : Math.max(0, 1 - fly / 1.6);
  const trailLen = irNow * (1.2 + 4.5 * speedGlow);
  const flash = (spec.flashScale ?? 1) * interpolate(t, [hit, hit + 0.06, hit + 0.6], [0, 1, 0], clamp);
  const fire = interpolate(t, [hit, hit + 0.15, hit + 2.2], [0, 1, 0], { ...clamp, easing: Easing.out(Easing.quad) });
  // a warm afterglow that rises with the hit and stays: the frame keeps the heat of the collision
  const after = interpolate(t, [hit, hit + 0.4, hit + 3.5], [0, 0.75, 0.45], clamp);
  const ring = interpolate(fly, [0, 1.3], [0.15, 2.6], { ...clamp, easing: Easing.out(Easing.cubic) });
  const ringO = t >= hit ? (spec.ringScale ?? 1) * interpolate(fly, [0, 0.1, 1.3], [0, 0.9, 0], clamp) : 0;
  const strip = interpolate(t, [hit, blast + 0.6], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const R = R0 + (core / (spec.coreFrac ?? R_CORE) - R0) * strip;
  const z = ctx.N(spec.zoom ?? { from: 1.0, to: 1.1, ease: 'linear' }, 1);
  const sh = (spec.shake ?? 12) * Math.exp(-fly * 3.5) * (t >= hit ? 1 : 0);
  const sx = sh * Math.sin(fly * 55);
  const sy = sh * Math.cos(fly * 43);
  const stars = evalStars(ctx, spec.stars);
  const id = ctx.uid;
  const heat = (age: number) => {
    // white-yellow when fresh, orange, then dull red as it cools
    const k = Math.min(1, age / 1.6);
    const r = 255;
    const g = Math.round(240 - 150 * k);
    const b = Math.round(190 - 170 * Math.min(1, k * 1.6));
    return `rgb(${r},${Math.max(60, g)},${Math.max(20, b)})`;
  };
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 55%, #241309 0%, #0f0807 55%, #040304 100%)' }}>
      <GlobeStars dx={stars.dx} dy={stars.dy} fade={stars.fade} />
      <AbsoluteFill
        style={{ opacity: after, background: `radial-gradient(circle at ${(hx / GW) * 100}% ${(hy / GH) * 100}%, rgba(255,170,80,0.85) 0%, rgba(214,90,30,0.55) 22%, rgba(120,40,14,0.35) 48%, rgba(40,14,8,0) 80%)` }}
      />
      <Overlay>
        <defs>
          <radialGradient id={`${id}-fire`} cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#fff6d8" stopOpacity={1} />
            <stop offset="30%" stopColor="#ffb347" stopOpacity={0.85} />
            <stop offset="70%" stopColor="#e2531c" stopOpacity={0.35} />
            <stop offset="100%" stopColor="#7a1a08" stopOpacity={0} />
          </radialGradient>
          <radialGradient id={`${id}-rock`} cx="32%" cy="28%" r="80%">
            <stop offset="0%" stopColor="#b7a796" />
            <stop offset="45%" stopColor="#6b5a4c" />
            <stop offset="100%" stopColor="#1c1612" />
          </radialGradient>
          <linearGradient id={`${id}-trail`} x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#ff9a3c" stopOpacity={0} />
            <stop offset="100%" stopColor="#ffd28a" stopOpacity={0.85} />
          </linearGradient>
        </defs>
        <g transform={`translate(${cx + sx} ${cy + sy}) scale(${z}) translate(${-cx} ${-cy})`}>
          <circle cx={hx} cy={hy} r={R0 * 1.6} fill={`url(#${id}-fire)`} opacity={0.45 * fire} />
          <ProtoPlanet cx={cx} cy={cy} R={R} core={core} id={`${id}-proto`} />
          <circle cx={hx} cy={hy} r={R0 * (0.35 + 0.5 * fire)} fill={`url(#${id}-fire)`} opacity={fire} filter="url(#pgSoft14)" />
          {t >= hit
            ? chunks.map((c, i) => {
                const age = fly;
                if (age > c.life) return null;
                const along = run && c.plume;
                const ang = along ? Math.atan2(-uy, ux) + (random(`hc-j-${i}`) - 0.5) * 0.5 : c.a;
                // the plume trails the impactor: it follows part of the way, slower than the body itself
                const v = along ? c.v * 0.3 : c.v;
                const d0 = R0 * c.r0;
                const dd = v * age * (1 + 0.5 * strip);
                const ox = along ? (ix - hx) * (0.35 + 0.4 * random(`hc-f-${i}`)) : 0;
                const oy = along ? (iy - hy) * (0.35 + 0.4 * random(`hc-f-${i}`)) : 0;
                const x = hx + ox + Math.cos(ang) * (d0 + dd);
                const y = hy + oy - Math.sin(ang) * (d0 + dd) + 30 * age * age;
                const back = Math.min(dd, v * 0.07);
                const bx = x - Math.cos(ang) * back;
                const by = y + Math.sin(ang) * back;
                const o = Math.max(0, 1 - age / c.life);
                const col = heat(age);
                return (
                  <g key={i} opacity={o}>
                    <line x1={bx} y1={by} x2={x} y2={y} stroke={col} strokeWidth={c.r * 1.1} strokeLinecap="round" opacity={0.55} />
                    <circle cx={x} cy={y} r={c.r * 1.9} fill={col} opacity={0.35} filter="url(#pgSoft6)" />
                    <circle cx={x} cy={y} r={c.r} fill={col} />
                  </g>
                );
              })
            : null}
          {showImp ? (
            <g>
              <path
                d={`M${ix + uy * irNow * 0.9},${iy - ux * irNow * 0.9} L${ix - ux * trailLen},${iy - uy * trailLen} L${ix - uy * irNow * 0.9},${iy + ux * irNow * 0.9} Z`}
                fill="#ffb347" opacity={0.5 * speedGlow} filter="url(#pgSoft6)"
              />
              <circle cx={ix} cy={iy} r={irNow * 1.35} fill="#ff9a3c" opacity={0.35 * speedGlow} filter="url(#pgSoft14)" />
              <circle cx={ix} cy={iy} r={irNow} fill={`url(#${id}-rock)`} />
              <circle cx={ix + ux * irNow * 0.35} cy={iy + uy * irNow * 0.35} r={irNow * 0.75} fill="#ffcf7a" opacity={0.35 * speedGlow} filter="url(#pgSoft6)" />
            </g>
          ) : null}
          <circle cx={hx} cy={hy} r={R0 * ring} fill="none" stroke="#ffe2b0" strokeWidth={4 + 10 * (1 - ring / 2.6)} opacity={ringO} filter="url(#pgSoft6)" />
          <circle cx={hx} cy={hy} r={R0 * 1.1} fill="#fff6dc" opacity={0.9 * flash} filter="url(#pgSoft14)" />
        </g>
      </Overlay>
      {/* softer full-frame flash (chunk checks 2026-12-18: 0.35 read as a harsh white-out that washed out the title) */}
      <AbsoluteFill style={{ background: '#fff4dc', opacity: 0.14 * flash }} />
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};

// ---------- scenario: born farther out ----------
export const ScenarioMigrateShot: React.FC<{ spec: MigrateSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const { t } = ctx;
  const [sx, sy] = spec.sun;
  const inner = { a: spec.inner[0], b: spec.inner[1] };
  const outer = { a: spec.outer[0], b: spec.outer[1] };
  const at = (o: { a: number; b: number }, ph: number) => ({ x: sx + o.a * Math.cos(ph), y: sy + o.b * Math.sin(ph) });
  const knock = ctx.T(spec.knock);
  const move = interpolate(t, [knock, ctx.T(spec.settle)], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const ph = ctx.N(spec.phase, 0);
  const po = at(outer, ph);
  const pi = at(inner, ph + (spec.innerPhaseOffset ?? 0.5));
  const p = { x: po.x + (pi.x - po.x) * move, y: po.y + (pi.y - po.y) * move };
  const ring = (o: { a: number; b: number }) => <ellipse cx={sx} cy={sy} rx={o.a} ry={o.b} fill="none" stroke={LEMON} strokeOpacity={0.55} strokeWidth={3} />;
  const kick = interpolate(t, [knock - 0.05, knock + 0.1, knock + 0.6], [0, 1, 0], clamp);
  const stars = evalStars(ctx, spec.stars);
  const sunId = `${ctx.uid}-sun`;
  return (
    <AbsoluteFill>
      {spec.background ? <AbsoluteFill style={{ background: spec.background }} /> : spec.ground !== false ? <Ground2D /> : null}
      {spec.grid ? <BlueprintGrid ctx={ctx} /> : <GlobeStars dx={stars.dx} dy={stars.dy} fade={stars.fade} />}
      <Overlay>
        <g transform={`translate(${GW / 2} ${GH / 2}) scale(${ctx.N(spec.zoom, 1)}) translate(${-GW / 2} ${-GH / 2})`}>
        <defs>
          <radialGradient id={sunId} cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#FFF6B0" stopOpacity={1} />
            <stop offset="22%" stopColor="#F2D800" stopOpacity={0.95} />
            <stop offset="45%" stopColor="#9C7A06" stopOpacity={0.4} />
            <stop offset="100%" stopColor="#000" stopOpacity={0} />
          </radialGradient>
        </defs>
        <ellipse cx={sx} cy={sy} rx={520} ry={420} fill={`url(#${sunId})`} />
        <circle cx={sx} cy={sy} r={92} fill="#F5F9FB" filter="url(#pgSoft6)" />
        {ring(inner)}
        {ring(outer)}
        {move > 0 ? (
          <path d={`M${po.x},${po.y} Q${(po.x + pi.x) / 2 + 160},${(po.y + pi.y) / 2 + 220} ${p.x},${p.y}`} fill="none" stroke="#FFFFFF" strokeOpacity={0.6} strokeWidth={3} strokeDasharray="10 12" />
        ) : null}
        <circle cx={p.x} cy={p.y} r={spec.planetR ?? 22} fill={spec.planetColor ?? '#b9b0a4'} />
        <circle cx={p.x} cy={p.y} r={46} fill="#fff1c8" opacity={0.7 * kick} filter="url(#pgSoft14)" />
        </g>
      </Overlay>
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};

// An opaque black layer, so a dissolve into it fades the picture to black (final-file check 2026-12-19: it drew nothing,
// the outgoing shot stayed at full brightness through the 'fade' and then cut to black on the last frame).
export const BlackShot: React.FC<{ spec: BlackShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    <Decor ctx={ctx} spec={spec} />
  </AbsoluteFill>
);
