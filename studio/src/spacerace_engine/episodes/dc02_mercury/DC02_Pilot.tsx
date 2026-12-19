/**
 * DC-02 pilot (DOCUMENTARY-ADDENDUM A3): the approved hook (sound and picture) plus the core reveal, about 86 s.
 * Script and shot plan: niches/dizzy-cosmos/projects/DC-02-mercury-interior/00C-PILOT-DC-02.md. Every cut and pop is
 * placed on a word from dc02PilotCues.ts (Whisper on the mixed pilot audio). Rendered silent; the mixed audio
 * (Videos/spacerace_study/dc02_pilot/pilot_audio.wav) is muxed afterwards so the sound stays bit-exact.
 *
 * Looks come only from the four match tests the owner approved on 2026-12-17:
 * - 3D: MercuryGlobe.tsx (the MT3D_JupiterReveal light law, limb, stars and soft focus);
 * - 2D: near-black ground, lemon JetBrains Mono labels with a warm glow, Barlow Condensed 800 titles wiping on at the
 *   top right (MT2D_PlutoKuiper.tsx);
 * - archival: full-bleed NASA pictures, plain white credit line touching the top edge (MTArch_ArtemisPress.tsx).
 * Edit rhythm: hard cuts, one dissolve (into "cannonball"), one silence drop before the last line.
 *
 * Sources (all NASA public domain unless noted): PIA19411 water ice (NASA/JHU APL/Carnegie Institution of Washington);
 * PIA11412 MESSENGER departing shots (same credit); PIA17386 map on the 3D globe; LRO LROC colour map on the Moon;
 * Natural Earth 1:50m state outlines (public domain). Facts: research pack findings 2, 6, 9, 10, 11.
 * Deterministic: frame clock and seeded random only (PDF section 14).
 */
import React, { useEffect, useMemo, useState } from 'react';
import {
  AbsoluteFill,
  Easing,
  Img,
  OffthreadVideo,
  Sequence,
  cancelRender,
  continueRender,
  delayRender,
  interpolate,
  random,
  staticFile,
  useCurrentFrame,
} from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import * as THREE from 'three';
import '@fontsource/barlow-condensed/800.css';
import '@fontsource/jetbrains-mono/500.css';
import { DC02_PILOT_CUES as C } from './dc02PilotCues';
import {
  EARTH_SECTION, GH, GLOBE_DEFAULTS, GW, GlobeStars, GlobeView, MERCURY_SECTION, MercuryGlobe, R_CORE, SectionLook, SunGlare,
  makeSectionCanvas, projectLocal,
} from './MercuryGlobe';
import { SW_STATES } from './swStates';

export const DC02_PILOT_FPS = 24;
export const DC02_PILOT_FRAMES = Math.ceil(85.8 * DC02_PILOT_FPS);
const FPS = DC02_PILOT_FPS;

const LEMON = '#E2EA2C';
const MONO = '"JetBrains Mono"';
const COND = '"Barlow Condensed"';
const CREDIT_FONT = '"Segoe UI", "Open Sans", Arial, sans-serif';

const ease3 = Easing.bezier(0.215, 0.61, 0.355, 1);
const io = Easing.bezier(0.45, 0, 0.55, 1);
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const pop = (t: number, s: number, d = 0.35) => interpolate(t, [s, s + d], [0, 1], { ...clamp, easing: ease3 });
const lerp = (t: number, a: number, b: number, v0: number, v1: number, e = io) => interpolate(t, [a, b], [v0, v1], { ...clamp, easing: e });
const w0 = (k: keyof typeof C) => C[k][0];

// ---------- shot table (seconds, absolute pilot time). Hard cut at each start unless noted ----------
const S = {
  h1: 0,
  h2: 5.6, // "real water ice"
  h3: 11.95, // "But the ice isn't even..."
  h4: 17.55, // the music's drop, "When we finally measured"
  h5: 22.75, // "It's mostly metal": the slice
  h6: 29.72, // "But a few weeks ago, two spacecraft"
  p1: 37.72, // "So here's what mostly metal actually looks like" (runs on through the slice)
  p3: 49.28, // "That ball of metal ... bigger than our entire Moon" (round 2: held to "Mercury," so the labels read)
  p4: 54.3, // "the craters, the cliffs, the ice ... 400 km"
  p5: 60.45, // "roughly the drive from Los Angeles to Las Vegas" (round 2: longer, it was gone before it read)
  p6: 64.35, // "Earth's core ... a little past halfway out"
  p7: 67.6, // dissolve into "cannonball" (0.45 s)
  p8: 74.98, // "Maybe something huge slammed into it"
  p9: 78.98, // "Maybe it was born farther out"
  p10: 81.86, // silence, "Honestly, nobody knows yet": NASA MESSENGER
  black: 84.25,
  end: 85.8,
};
const DISSOLVE = 0.45;

// ---------- shared pieces ----------
const useFonts = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all([document.fonts.load(`800 80px ${COND}`), document.fonts.load(`500 40px ${MONO}`)])
      .then(() => continueRender(handle))
      .catch(() => continueRender(handle));
  }, [handle]);
};

const SvgDefs: React.FC = () => (
  <defs>
    <filter id="pgGlow" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="3" result="b" />
      <feColorMatrix in="b" type="matrix" values="1 0 0 0 0.1  0 1 0 0 0.05  0 0 0.4 0 0  0 0 0 0.9 0" result="warm" />
      <feMerge><feMergeNode in="warm" /><feMergeNode in="SourceGraphic" /></feMerge>
    </filter>
    <filter id="pgShadow" x="-10%" y="-30%" width="120%" height="160%">
      <feDropShadow dx="0" dy="2" stdDeviation="4" floodColor="#000" floodOpacity="0.85" />
    </filter>
    {/* round 2: wide filter regions; the default 10% margin clipped the blur of small glows into a visible square */}
    <filter id="pgSoft6" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="6" /></filter>
    <filter id="pgSoft14" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="14" /></filter>
  </defs>
);

// box: a dark plate behind the text, for labels over bright pictures (round 2: unreadable over the ice image)
const Label: React.FC<{ x: number; y: number; text: string; t: number; size?: number; anchor?: 'start' | 'middle' | 'end'; box?: boolean }> = ({
  x, y, text, t, size = 40, anchor = 'start', box = false,
}) => {
  const w = text.length * size * 0.6 + 24;
  const x0 = anchor === 'start' ? -12 : anchor === 'middle' ? -w / 2 : -w + 12;
  return (
    <g opacity={t} transform={`translate(${x}, ${y + (1 - t) * 10})`}>
      {box ? <rect x={x0} y={-size * 0.95} width={w} height={size * 1.3} rx={4} fill="rgba(0,0,0,0.62)" /> : null}
      <text x={0} y={0} textAnchor={anchor} fill={LEMON} fontFamily={MONO} fontWeight={500} fontSize={size} filter="url(#pgGlow)"
        stroke="#000" strokeWidth={4} style={{ paintOrder: 'stroke' }}>{text}</text>
    </g>
  );
};

const Title: React.FC<{ text: string; t: number }> = ({ text, t }) => {
  const id = `tw${text.replace(/[^A-Za-z0-9]/g, '')}`;
  return (
  <>
    <clipPath id={id}><rect x={1840 - 760} y={0} width={760 * t} height={130} /></clipPath>
    <g clipPath={`url(#${id})`}>
      <text x={1840} y={78} textAnchor="end" fill={LEMON} fontFamily={COND} fontWeight={800} fontSize={82}
        stroke={LEMON} strokeWidth={1} style={{ paintOrder: 'stroke' }}>{text}</text>
    </g>
  </>
  );
};

const Overlay: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <svg width={GW} height={GH} viewBox={`0 0 ${GW} ${GH}`} style={{ position: 'absolute', inset: 0 }}>
    <SvgDefs />
    {children}
  </svg>
);

const Credit: React.FC<{ text: string }> = ({ text }) => (
  <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0 }}>
    <text x={GW / 2} y={21.2} textAnchor="middle" fill="#FFFFFF" fontFamily={CREDIT_FONT} fontSize={29}>{text}</text>
  </svg>
);

const IllustrationTag: React.FC = () => (
  <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0 }}>
    <text x={GW - 40} y={GH - 36} textAnchor="end" fill="rgba(255,255,255,0.68)" fontFamily={CREDIT_FONT} fontSize={25}>Illustration</text>
  </svg>
);

const Ground2D: React.FC = () => (
  <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 40% 70%, #08080B 0%, #050507 45%, #020203 100%)' }} />
);

const Globe: React.FC<{ v: Partial<GlobeView>; stars?: { dx: number; dy: number }; glare?: number }> = ({ v, stars, glare = 0 }) => {
  const view = { ...GLOBE_DEFAULTS, ...v };
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <GlobeStars dx={stars?.dx ?? 0} dy={stars?.dy ?? 0} fade={Math.min(1, view.expo + 0.3)} />
      {glare > 0 ? <SunGlare sun={view.sun} strength={glare} /> : null}
      <MercuryGlobe v={view} />
    </AbsoluteFill>
  );
};

// The cutaway framing shared by the core reveal shots: the removed octant faces the camera, up and to the right.
const CUT_YAW = -30;
const CUT_TILT = 12;

// ---------- hook ----------
const H1: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.h1;
  return (
    <Globe
      glare={lerp(lt, 0.4, 3.0, 0, 0.55)}
      stars={{ dx: -6 * lt, dy: 0 }}
      v={{
        cx: 1090, cy: 560, radiusPx: lerp(lt, 0, 5.6, 330, 368, Easing.linear),
        yaw: 120 + 2.2 * lt, tilt: 8, roll: -8,
        sun: [-0.92, 0.22, -0.3],
        expo: lerp(lt, 0.3, 2.6, 0, 1, Easing.out(Easing.quad)),
      }}
    />
  );
};

const H2: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.h2;
  const span = S.h3 - S.h2;
  const s = lerp(lt, 0, span, 1.0, 1.38, Easing.inOut(Easing.quad)); // round 3: a clear push (1.16 read as a frozen photo)
  // push toward the polar craters with radar-bright ice (image fraction 0.48, 0.52)
  const fx = 0.48 * GW;
  const fy = 0.52 * GH;
  const imgH = GW * (2179 / 4000);
  const lab = pop(t, w0('water') + 0.5);
  return (
    <AbsoluteFill style={{ backgroundColor: '#000', overflow: 'hidden' }}>
      <div style={{ position: 'absolute', left: 0, top: (GH - imgH) / 2, width: GW, height: imgH, transformOrigin: `${fx}px ${fy - (GH - imgH) / 2}px`, transform: `scale(${s})` }}>
        <Img src={staticFile('spacerace_assets/dc02_mercury/pia19411_water_ice_mercury.jpg')} style={{ width: GW, height: imgH }} />
      </div>
      <Overlay>
        <g opacity={lab}>
          <line x1={1230} y1={300} x2={fx + (930 - fx) * s} y2={fy + (555 - fy) * s} stroke={LEMON} strokeWidth={3} filter="url(#pgGlow)" />
          <circle cx={fx + (930 - fx) * s} cy={fy + (555 - fy) * s} r={7} fill={LEMON} />
        </g>
        <Label x={1245} y={290} text="WATER ICE" t={lab} size={46} box />
        <Label x={1245} y={345} text="RADAR-BRIGHT, SHOWN IN YELLOW" t={pop(t, w0('water') + 0.75)} size={26} box />
      </Overlay>
      <Credit text="Image courtesy of NASA/JHU APL/Carnegie Institution of Washington" />
    </AbsoluteFill>
  );
};

const H3: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.h3;
  const span = S.h4 - S.h3;
  const push = lerp(lt, 0, span, 0, 1, Easing.in(Easing.quad));
  return (
    <Globe
      glare={0}
      stars={{ dx: -10 * lt, dy: 2 * lt }}
      v={{
        cx: 960, cy: 545, radiusPx: 300 + 120 * push,
        yaw: 40 + 3 * lt, tilt: 6, roll: 4,
        sun: [-0.78, 0.28, 0.56],
      }}
    />
  );
};

const H4: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.h4;
  const span = S.h5 - S.h4;
  return (
    <Globe
      glare={0}
      stars={{ dx: 26 * lt, dy: -3 * lt }}
      v={{
        cx: lerp(lt, 0, span, 880, 980, Easing.linear), cy: 560,
        radiusPx: lerp(lt, 0, span, 440, 470, Easing.linear),
        yaw: lerp(lt, 0, span, -10, 22, Easing.out(Easing.quad)), tilt: lerp(lt, 0, span, 2, 14), roll: 0,
        sun: [-0.7, 0.32, 0.64],
      }}
    />
  );
};

// The slice lifts out as a solid wedge and leaves frame: ease in and out over 1.4 s from `start`.
const sliceAt = (t: number, start: number) => interpolate(t, [start, start + 1.4], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
// Cutaway light: round 2 moved the sun to the front-left, so the cut sits on the lit side (round 1 lit it from the
// side; the cut faces glowed over the black night side and the planet read as a lopsided egg).
const CUT_SUN: [number, number, number] = [-0.38, 0.42, 0.82];

// Hook: on "mostly metal" a hard cut to the cutaway already open, low and close (round 2: the slice animation plays
// once only, in the core reveal; round 1 played it twice).
const H5: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.h5;
  const span = S.h6 - S.h5;
  return (
    <>
      <Globe
        glare={0}
        stars={{ dx: -8 * lt, dy: 0 }}
        v={{
          // round 3: about the size and place of the shot before it (round 2 jumped in size and clipped the bottom)
          cx: lerp(lt, 0, span, 990, 960, Easing.linear), cy: 560, radiusPx: lerp(lt, 0, span, 450, 480, Easing.linear),
          yaw: CUT_YAW + lerp(lt, 0, span, -22, -6, Easing.out(Easing.quad)), tilt: lerp(lt, 0, span, 4, 9), roll: 0,
          sun: CUT_SUN,
          cut: true, slice: 1,
        }}
      />
      <IllustrationTag />
    </>
  );
};

// BepiColombo: two orbiters around a small Mercury (schematic orbits; MPO low and nearly circular, Mio elongated).
const H6: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.h6;
  // round 3: a bigger planet and orbits that fill the frame (round 2: a tiny planet in a corner of empty black)
  const R = 160;
  const cx = 640;
  const cy = 650;
  const rot = -35; // near-polar orbits, seen from the side
  const draw = (s: number) => interpolate(t, [s, s + 0.9], [0, 1], { ...clamp, easing: ease3 });
  const mpo = { a: 1.42 * R, b: 0.42 * 1.42 * R, c: 0 };
  const mio = { a: 3.0 * R, b: 0.42 * 3.0 * R, c: 1.95 * R }; // apoapsis about 4.95 R from the centre, inside the frame
  const ell = (o: typeof mpo, ph: number) => {
    const x = o.c + o.a * Math.cos(ph);
    const y = o.b * Math.sin(ph);
    return { x, y };
  };
  const toScreen = (p: { x: number; y: number }) => {
    const r = (rot * Math.PI) / 180;
    return { x: cx + p.x * Math.cos(r) - p.y * Math.sin(r), y: cy + p.x * Math.sin(r) + p.y * Math.cos(r) };
  };
  const pMpo = ell(mpo, 1.2 + lt * 1.6);
  const pMio = ell(mio, 2.6 + lt * 0.32);
  const dMpo = draw(w0('two'));
  const dMio = draw(w0('spacecraft') + 0.25);
  const orbitPath = (o: typeof mpo, half: 'back' | 'front' | 'all') => {
    const n = 120;
    const pts: string[] = [];
    for (let i = 0; i <= n; i++) {
      const ph = (half === 'back' ? Math.PI : 0) + (i / n) * (half === 'all' ? 2 * Math.PI : Math.PI);
      const s = toScreen(ell(o, ph));
      pts.push(`${i ? 'L' : 'M'}${s.x.toFixed(1)},${s.y.toFixed(1)}`);
    }
    return pts.join(' ');
  };
  const Dot: React.FC<{ p: { x: number; y: number }; o: number; col: string }> = ({ p, o, col }) => {
    const s = toScreen(p);
    return (
      <g opacity={o}>
        <circle cx={s.x} cy={s.y} r={16} fill={col} opacity={0.35} filter="url(#pgSoft6)" />
        <circle cx={s.x} cy={s.y} r={6} fill="#FFFFFF" />
      </g>
    );
  };
  const len = (o: typeof mpo) => Math.PI * (3 * (o.a + o.b) - Math.sqrt((3 * o.a + o.b) * (o.a + 3 * o.b)));
  const behind = (p: { y: number }) => p.y < 0; // the half with sin(ph) < 0 passes behind the planet in this view
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <GlobeStars dx={-4 * lt} dy={0} />
      <Overlay>
        {[mpo, mio].map((o, i) => (
          <path key={i} d={orbitPath(o, 'back')} fill="none" stroke={LEMON} strokeOpacity={0.45} strokeWidth={3}
            strokeDasharray={len(o)} strokeDashoffset={len(o) * (1 - (i ? dMio : dMpo))} />
        ))}
        {behind(pMpo) ? <Dot p={pMpo} o={dMpo} col="#9fd0ff" /> : null}
        {behind(pMio) ? <Dot p={pMio} o={dMio} col="#ffd59a" /> : null}
      </Overlay>
      {/* round 2: lit from the front-left so the planet reads round and the orbits visibly pass behind it */}
      <MercuryGlobe v={{ ...GLOBE_DEFAULTS, cx, cy, radiusPx: R, yaw: 70 + 6 * lt, tilt: 8, sun: [-0.45, 0.35, 0.82] }} />
      <Overlay>
        {[mpo, mio].map((o, i) => (
          <path key={i} d={orbitPath(o, 'front')} fill="none" stroke={LEMON} strokeWidth={3} filter="url(#pgGlow)"
            strokeDasharray={len(o)} strokeDashoffset={len(o) * (1 - (i ? dMio : dMpo))} />
        ))}
        {!behind(pMpo) ? <Dot p={pMpo} o={dMpo} col="#9fd0ff" /> : null}
        {!behind(pMio) ? <Dot p={pMio} o={dMio} col="#ffd59a" /> : null}
        <Label x={cx + 230} y={cy + 205} text="ESA · MPO" t={pop(t, w0('spacecraft'))} size={38} />
        <Label x={cx + 4.95 * R * Math.cos((35 * Math.PI) / 180) + 30} y={cy - 4.95 * R * Math.sin((35 * Math.PI) / 180) + 10} text="JAXA · MIO" t={pop(t, w0('spacecraft') + 0.35)} size={38} />
        <Label x={1840} y={940} text="IN ORBIT SINCE 21 NOV 2026" t={pop(t, w0('orbit'))} size={36} anchor="end" />
        <Label x={1840} y={995} text="SCIENCE FROM APRIL 2027" t={pop(t, w0('starting'))} size={36} anchor="end" />
        <Title text="BEPICOLOMBO" t={pop(t, w0('orbit') - 0.1)} />
      </Overlay>
    </AbsoluteFill>
  );
};

// ---------- core reveal ----------
// The ruler runs up the edge where the octant's two upright faces meet: from the centre to the north pole.
const rulerPt = (f: number): [number, number, number] => [0.012, f, 0.012];

const CutawayRuler: React.FC<{ v: GlobeView; showCore: number; show85: number; showShell: number; drawT: number }> = ({ v, showCore, show85, showShell, drawT }) => {
  const c0 = projectLocal(rulerPt(0), v);
  const c85 = projectLocal(rulerPt(R_CORE), v);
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
  // round 3: the judge read one full-radius lemon line as "the core" and "the shell" at once. Now the whole radius is a
  // faint white guide; the core part (centre to 85%) is the bold lemon line in the core shot, and only the shell
  // part (85% to the surface) is bold in the shell shot.
  const k = Math.min(drawT / 0.85, 1);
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
        {drawT > 0.84 ? tick(c85) : null}
        {drawT > 0.99 ? tick(c1, 12) : null}
      </g>
      <g opacity={showShell} filter="url(#pgGlow)">
        <line x1={c85.x} y1={c85.y} x2={c1.x} y2={c1.y} stroke={LEMON} strokeWidth={7} />
      </g>
      {/* labels sit outside the planet on the right, joined to their tick by a level leader line (no filter: an SVG
          filter on a perfectly level line has a zero-height box and draws nothing) */}
      <g opacity={showCore}>
        <line x1={c85.x + 18} y1={c85.y} x2={labelX - 14} y2={c85.y} stroke={LEMON} strokeWidth={2.5} />
      </g>
      <Label x={labelX} y={c85.y + 14} text="IRON CORE" t={showCore} size={44} />
      <Label x={labelX} y={c85.y + 60} text="85% OF THE RADIUS" t={show85} size={32} />
      <g opacity={showShell}>
        <line x1={shellMid.x + 10} y1={shellMid.y} x2={labelX - 14} y2={shellMid.y} stroke={LEMON} strokeWidth={2.5} />
      </g>
      <Label x={labelX} y={shellMid.y + 13} text="ROCKY SHELL ≈ 400 KM" t={showShell} size={36} />
    </Overlay>
  );
};

const p1View = (t: number): GlobeView => {
  const lt = t - S.p1;
  const span = S.p3 - S.p1;
  return {
    ...GLOBE_DEFAULTS,
    cx: lerp(lt, 0, span, 930, 900, Easing.linear), cy: 560,
    radiusPx: lerp(lt, 0, span, 330, 400, Easing.inOut(Easing.quad)),
    yaw: CUT_YAW + lerp(lt, 0, span, -24, 4, Easing.inOut(Easing.quad)), tilt: CUT_TILT, roll: 0,
    sun: CUT_SUN,
    cut: t >= w0('slice') + 0.15,
    slice: sliceAt(t, w0('slice') + 0.15),
  };
};

const P1: React.FC<{ t: number }> = ({ t }) => {
  const v = p1View(t);
  const lt = t - S.p1;
  const drawT = interpolate(t, [w0('core2'), w0('pct85') + 0.2], [0, 1], { ...clamp, easing: ease3 });
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <GlobeStars dx={-7 * lt} dy={0} />
      <MercuryGlobe v={v} />
      {v.cut ? <IllustrationTag /> : null}
      {drawT > 0 ? <CutawayRuler v={v} showCore={pop(t, w0('pct85'))} show85={pop(t, w0('pct85') + 0.25)} showShell={0} drawT={drawT} /> : null}
    </AbsoluteFill>
  );
};

// The Moon beside the core, to scale by radius (core about 2,074 km, Moon about 1,740 km; finding 11).
const useTex = (src: string, srgb = true) => {
  const [handle] = useState(() => delayRender(`tex ${src}`));
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  useEffect(() => {
    new THREE.TextureLoader().load(staticFile(src), (x) => {
      if (srgb) x.colorSpace = THREE.SRGBColorSpace;
      x.anisotropy = 8;
      setTex(x);
      continueRender(handle);
    }, undefined, (e) => cancelRender(e));
  }, [handle, src, srgb]);
  return tex;
};

// Round 2: the core is a turning 3D ball of molten metal in the same light as the Moon (round 1 drew a flat
// gradient circle beside a textured 3D Moon and the judge called it cheap).
const makeMolten = (): THREE.CanvasTexture => {
  const w = 1024;
  const h = 512;
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const g = c.getContext('2d')!;
  g.fillStyle = '#ec8a2a';
  g.fillRect(0, 0, w, h);
  // round 3: every blob is also drawn one map-width left and right so the texture wraps without a seam (round 2
  // showed a vertical seam down the ball), and the blobs are smaller and softer (it read as blotchy).
  // Blobs go sharp on a padded layer that is blurred ONCE (see makeMolten in shots/ScaleShot.tsx: a blur on each of
  // the 4,200 fills froze the Colab render at frame 1185).
  const pad = 32;
  const layer = document.createElement('canvas');
  layer.width = w + 2 * pad;
  layer.height = h;
  const b = layer.getContext('2d')!;
  for (let i = 0; i < 1400; i++) {
    const x = random(`mo-x-${i}`) * w;
    const y = random(`mo-y-${i}`) * h;
    const r = 4 + 22 * random(`mo-r-${i}`) ** 2;
    const k = random(`mo-k-${i}`);
    b.fillStyle = k < 0.45 ? `rgba(255, ${195 + 45 * k}, 120, 0.28)` : k < 0.8 ? 'rgba(185, 75, 15, 0.24)' : 'rgba(255, 238, 200, 0.26)';
    for (const dx of [-w, 0, w]) {
      b.beginPath(); b.ellipse(x + dx + pad, y, r * 2.6, r, 0, 0, Math.PI * 2); b.fill();
    }
  }
  g.filter = 'blur(6px)';
  g.drawImage(layer, -pad, 0);
  g.filter = 'none';
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  return t;
};

const CoreAndMoon: React.FC<{ core: { x: number; y: number; r: number }; moon: { x: number; y: number; r: number }; spin: number }> = ({ core, moon, spin }) => {
  const tex = useTex('spacerace_assets/textures/nasa_lroc_color_2k.jpg');
  const molten = useMemo(() => makeMolten(), []);
  const cam = useMemo(() => {
    const c = new THREE.OrthographicCamera(-GW / 2, GW / 2, GH / 2, -GH / 2, 0.1, 5000);
    c.position.set(0, 0, 2000);
    return c;
  }, []);
  return (
    <AbsoluteFill>
      <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <radialGradient id="coreHalo" cx="50%" cy="50%" r="50%">
            <stop offset="62%" stopColor="#ff9a3c" stopOpacity={0.32} />
            <stop offset="100%" stopColor="#ff9a3c" stopOpacity={0} />
          </radialGradient>
        </defs>
        <circle cx={core.x} cy={core.y} r={core.r * 1.55} fill="url(#coreHalo)" />
      </svg>
      <ThreeCanvas width={GW} height={GH} camera={cam} flat gl={{ alpha: true, antialias: true }} style={{ background: 'transparent' }}>
        <ambientLight intensity={0.03} />
        <directionalLight position={[-1400, 500, 900]} intensity={2.6} color="#fff6ea" />
        <mesh position={[core.x - GW / 2, GH / 2 - core.y, 0]} rotation={[0.25, spin * 1.6, 0]} scale={[core.r, core.r, core.r]}>
          <sphereGeometry args={[1, 128, 96]} />
          <meshStandardMaterial map={molten} emissiveMap={molten} emissive="#ffffff" emissiveIntensity={0.75} roughness={0.55} metalness={0.2} />
        </mesh>
        {tex ? (
          <mesh position={[moon.x - GW / 2, GH / 2 - moon.y, 0]} rotation={[0.1, spin, 0]} scale={[moon.r, moon.r, moon.r]}>
            <sphereGeometry args={[1, 128, 96]} />
            <meshStandardMaterial map={tex} roughness={1} metalness={0} />
          </mesh>
        ) : null}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

// A painted cross-section (the same painter as the 3D cutaway faces) as a flat disc with a little light and shade.
const SectionDisc: React.FC<{ cx: number; cy: number; r: number; look: SectionLook; id: string }> = ({ cx, cy, r, look, id }) => {
  const url = useMemo(() => makeSectionCanvas({ ...look, size: 1024 }).toDataURL('image/png'), [look]);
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

const P3: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.p3;
  const rCore = 300;
  const rMoon = rCore * (1740 / 2074);
  // round 2: the Moon arrives on "bigger" and both labels hold for about two seconds
  const slide = interpolate(t, [w0('bigger') - 0.2, w0('bigger') + 0.6], [0, 1], { ...clamp, easing: ease3 });
  const coreX = lerp(lt, 0, 1.0, 960, 640, ease3);
  const moonX = 2350 - (2350 - 1300) * slide;
  const cy = 520;
  return (
    <AbsoluteFill>
      <Ground2D />
      <GlobeStars dx={-5 * lt} dy={0} fade={0.6} />
      <CoreAndMoon core={{ x: coreX, y: cy, r: rCore }} moon={{ x: moonX, y: cy, r: rMoon }} spin={0.6 + 0.08 * lt} />
      <Overlay>
        <Label x={coreX} y={cy + rCore + 80} text="MERCURY'S IRON CORE" t={pop(t, w0('that') + 0.3)} size={38} anchor="middle" />
        <Label x={coreX} y={cy + rCore + 128} text="RADIUS ≈ 2,070 KM" t={pop(t, w0('bigger') + 0.5)} size={30} anchor="middle" />
        <Label x={moonX} y={cy + rCore + 80} text="THE MOON" t={pop(t, w0('bigger') + 0.4)} size={38} anchor="middle" />
        <Label x={moonX} y={cy + rCore + 128} text="RADIUS ≈ 1,740 KM" t={pop(t, w0('bigger') + 0.6)} size={30} anchor="middle" />
      </Overlay>
    </AbsoluteFill>
  );
};

const P4: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.p4;
  const span = S.p5 - S.p4;
  const v: GlobeView = {
    ...GLOBE_DEFAULTS,
    cx: lerp(lt, 0, span, 820, 640, Easing.inOut(Easing.quad)), cy: lerp(lt, 0, span, 560, 780, Easing.inOut(Easing.quad)),
    radiusPx: lerp(lt, 0, span, 420, 700, Easing.inOut(Easing.quad)),
    yaw: CUT_YAW + lerp(lt, 0, span, 8, 0), tilt: CUT_TILT, roll: 0,
    sun: CUT_SUN,
    cut: true, slice: 1,
  };
  // round 3: the shell lights up on "shell" (about 1.9 s before the cut; round 2 gave the label barely a second)
  const shell = pop(t, w0('km400') - 0.8);
  const drawT = interpolate(t, [w0('km400') - 1.5, w0('km400') - 0.8], [0, 1], { ...clamp, easing: ease3 });
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <GlobeStars dx={-9 * lt} dy={0} />
      <MercuryGlobe v={v} />
      <IllustrationTag />
      {drawT > 0 ? <CutawayRuler v={v} showCore={0} show85={0} showShell={shell} drawT={drawT} /> : null}
    </AbsoluteFill>
  );
};

// Los Angeles to Las Vegas on I-15 (about 435 km by road; the script says "roughly").
const ROAD: [number, number][] = [
  [-118.24, 34.05], [-117.65, 34.06], [-117.45, 34.32], [-117.29, 34.54], [-117.02, 34.9], [-116.07, 35.27], [-115.39, 35.61], [-115.14, 36.17],
];
const MAP = { lon0: -116.6, lat0: 35.05, k: 300 };
const proj = ([lon, lat]: [number, number]) => ({
  x: GW / 2 + (lon - MAP.lon0) * MAP.k * Math.cos((MAP.lat0 * Math.PI) / 180),
  y: GH / 2 - (lat - MAP.lat0) * MAP.k,
});
const P5: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.p5;
  const zoom = lerp(lt, 0, S.p6 - S.p5, 1.0, 1.06, Easing.linear);
  // round 2: the map holds about 3.9 s and the road draws from the first frame (round 1: 2.8 s, read as rushed)
  const drawT = interpolate(t, [S.p5 + 0.15, w0('vegas') - 0.1], [0, 1], { ...clamp, easing: io });
  const pts = ROAD.map(proj);
  const seg = pts.slice(1).map((p, i) => Math.hypot(p.x - pts[i].x, p.y - pts[i].y));
  const total = seg.reduce((a, b) => a + b, 0);
  const d = pts.map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(1)},${p.y.toFixed(1)}`).join(' ');
  const la = pts[0];
  const lv = pts[pts.length - 1];
  const region = (lon: number, lat: number) => proj([lon, lat]);
  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 20% 80%, #0b1a2c 0%, #071220 55%, #040a14 100%)' }}>
      <Overlay>
        <g transform={`translate(${GW / 2} ${GH / 2}) scale(${zoom}) translate(${-GW / 2} ${-GH / 2})`}>
          {Object.entries(SW_STATES).map(([code, rings]) =>
            rings.map((r, i) => (
              <path key={`${code}-${i}`} d={r.map((p, j) => { const q = proj(p); return `${j ? 'L' : 'M'}${q.x.toFixed(1)},${q.y.toFixed(1)}`; }).join(' ') + 'Z'}
                fill={code === 'US-CA' || code === 'US-NV' ? '#3a3a3d' : '#2c2c30'} stroke="#6b6b72" strokeWidth={2.5} />
            )),
          )}
          {/* round 2: place names for context, quiet so the road stays the hero */}
          <text x={region(-119.4, 35.6).x} y={region(-119.4, 35.6).y} textAnchor="middle" fill="rgba(255,255,255,0.42)" fontFamily={CREDIT_FONT} fontSize={30} letterSpacing={6}>CALIFORNIA</text>
          {/* round 3: NEVADA sat above the frame and PACIFIC OCEAN ran off the left edge; both moved inside */}
          <text x={region(-115.6, 36.55).x} y={region(-115.6, 36.55).y} textAnchor="middle" fill="rgba(255,255,255,0.42)" fontFamily={CREDIT_FONT} fontSize={30} letterSpacing={6}>NEVADA</text>
          <text x={region(-113.6, 34.4).x} y={region(-113.6, 34.4).y} textAnchor="middle" fill="rgba(255,255,255,0.42)" fontFamily={CREDIT_FONT} fontSize={30} letterSpacing={6}>ARIZONA</text>
          <text x={region(-119.3, 33.45).x} y={region(-119.3, 33.45).y} textAnchor="middle" fill="rgba(150,190,230,0.5)" fontFamily={CREDIT_FONT} fontSize={28} fontStyle="italic" letterSpacing={4}>PACIFIC OCEAN</text>
          <path d={d} fill="none" stroke={LEMON} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" filter="url(#pgGlow)"
            strokeDasharray={total} strokeDashoffset={total * (1 - drawT)} />
          {[la, lv].map((p, i) => (
            <g key={i} opacity={i ? pop(t, w0('vegas') - 0.05) : 1}>
              <circle cx={p.x} cy={p.y} r={14} fill="#FFFFFF" />
              <circle cx={p.x} cy={p.y} r={26} fill="none" stroke="#FFFFFF" strokeWidth={3} opacity={0.5} />
            </g>
          ))}
          <Label x={la.x - 24} y={la.y + 62} text="LOS ANGELES" t={pop(t, S.p5 + 0.1)} size={40} anchor="middle" />
          <Label x={lv.x + 34} y={lv.y - 30} text="LAS VEGAS" t={pop(t, w0('vegas') - 0.15)} size={40} />
          <Label x={(la.x + lv.x) / 2 + 120} y={(la.y + lv.y) / 2 + 96} text="≈ 400 KM" t={pop(t, w0('los'))} size={50} />
        </g>
      </Overlay>
    </AbsoluteFill>
  );
};

// Earth's core reaches about 3,520 of 6,371 km (55%), Mercury's about 85% (finding 11). Shown at the same size.
// Round 2: both are painted by the same painter as the 3D cutaway faces (round 1's flat circles read as cheap).
const P6: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.p6;
  const r = 290;
  const ex = 560;
  const mx = 1360;
  const cy = 500;
  const zoom = lerp(lt, 0, S.p7 + DISSOLVE - S.p6, 1.0, 1.04, Easing.linear);
  return (
    <AbsoluteFill>
      <Ground2D />
      <GlobeStars dx={-4 * lt} dy={0} fade={0.5} />
      <Overlay>
        <g transform={`translate(${GW / 2} ${cy}) scale(${zoom}) translate(${-GW / 2} ${-cy})`}>
          <SectionDisc id="earthSec" cx={ex} cy={cy} r={r} look={EARTH_SECTION} />
          <SectionDisc id="mercSec" cx={mx} cy={cy} r={r} look={MERCURY_SECTION} />
        </g>
        <Label x={ex} y={cy + r + 80} text="EARTH" t={1} size={44} anchor="middle" />
        <Label x={mx} y={cy + r + 80} text="MERCURY" t={1} size={44} anchor="middle" />
        <Label x={ex} y={cy + r + 128} text="CORE: 55% OF THE WAY OUT" t={pop(t, w0('halfway') - 0.2)} size={30} anchor="middle" />
        <Label x={mx} y={cy + r + 128} text="CORE: 85% OF THE WAY OUT" t={pop(t, w0('earths') + 0.3)} size={30} anchor="middle" />
        <text x={GW / 2} y={GH - 70} textAnchor="middle" fill="rgba(255,255,255,0.7)" fontFamily={CREDIT_FONT} fontSize={26}>Shown at the same size</text>
      </Overlay>
    </AbsoluteFill>
  );
};

// "a cannonball wearing a thin rocky jacket": round 2 makes the joke a picture beat. The cutaway (the cannonball)
// is seen from a new, higher angle, then on "wearing a thin rocky jacket" the slice flies back in and the planet is
// whole again for "Planets aren't supposed to be built like this" (round 1 held a fourth, static cutaway).
const P7: React.FC<{ t: number }> = ({ t }) => {
  const lt = t - S.p7;
  const span = S.p8 - S.p7;
  const back = interpolate(t, [w0('cannonball'), C.jacket[1] + 0.1], [1, 0], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  return (
    <>
      <Globe
        glare={0}
        stars={{ dx: 10 * lt, dy: 0 }}
        v={{
          cx: 960, cy: 575, radiusPx: lerp(lt, 0, span, 360, 430, Easing.linear),
          yaw: CUT_YAW + lerp(lt, 0, span, 18, 60, Easing.linear), tilt: lerp(lt, 0, span, 26, 14), roll: 0,
          sun: CUT_SUN,
          cut: true, slice: back,
        }}
      />
      {back > 0.002 ? <IllustrationTag /> : null}
    </>
  );
};

// Scenario 1: a giant impact strips the rock (hypothesis, finding 9). Round 2: the debris flies right and down-right
// only, clear of the title, and fades sooner; the planet is painted like the cutaway (mantle and core images).
const CHUNKS = Array.from({ length: 90 }, (_, i) => ({
  a: -1.3 + 1.9 * random(`ch-a-${i}`),
  v: 260 + 520 * random(`ch-v-${i}`),
  r: 4 + 16 * random(`ch-r-${i}`) ** 2,
  r0: 0.62 + 0.36 * random(`ch-r0-${i}`),
  g: 70 + Math.floor(60 * random(`ch-g-${i}`)),
}));
// Mantle and core as two painted images: the mantle disc shrinks while the core keeps its size.
const MANTLE_ONLY: SectionLook = { core: 0.001, inner: 0.0005, mantle: ['#4a3e35', '#5a4d42', '#6b5d50'], size: 768 };
const CORE_ONLY: SectionLook = { core: 0.995, inner: 0.49, mantle: ['#2b2420', '#40362f', '#5a4f46'], size: 768 };
const ProtoPlanet: React.FC<{ cx: number; cy: number; R: number; core: number }> = ({ cx, cy, R, core }) => {
  const mantle = useMemo(() => makeSectionCanvas(MANTLE_ONLY).toDataURL('image/png'), []);
  const coreImg = useMemo(() => makeSectionCanvas(CORE_ONLY).toDataURL('image/png'), []);
  return (
    <g>
      <defs>
        <clipPath id="protoClip"><circle cx={cx} cy={cy} r={R} /></clipPath>
        <clipPath id="protoCoreClip"><circle cx={cx} cy={cy} r={core} /></clipPath>
        <radialGradient id="protoShade" cx="35%" cy="30%" r="75%">
          <stop offset="0%" stopColor="#ffffff" stopOpacity={0.1} />
          <stop offset="60%" stopColor="#000000" stopOpacity={0} />
          <stop offset="100%" stopColor="#000000" stopOpacity={0.35} />
        </radialGradient>
      </defs>
      <image href={mantle} x={cx - R} y={cy - R} width={2 * R} height={2 * R} clipPath="url(#protoClip)" />
      <image href={coreImg} x={cx - core} y={cy - core} width={2 * core} height={2 * core} clipPath="url(#protoCoreClip)" />
      <circle cx={cx} cy={cy} r={R} fill="url(#protoShade)" />
      <circle cx={cx} cy={cy} r={R} fill="none" stroke="#8a7d70" strokeWidth={3} />
    </g>
  );
};

const P8: React.FC<{ t: number }> = ({ t }) => {
  const hit = w0('slammed') + 0.1;
  const blast = w0('blasted');
  const cx = 820;
  const cy = 560;
  const R0 = 270;
  const core = 150;
  const impT = interpolate(t, [S.p8, hit], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const ix = 1900 - (1900 - (cx + R0 * 0.7)) * impT;
  const iy = 80 + (cy - R0 * 0.55 - 80) * impT;
  const flash = interpolate(t, [hit, hit + 0.08, hit + 0.45], [0, 1, 0], clamp);
  const strip = interpolate(t, [hit, blast + 0.6], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const R = R0 + (core / R_CORE - R0) * strip;
  const fly = Math.max(0, t - hit);
  return (
    <AbsoluteFill>
      <Ground2D />
      <GlobeStars dx={0} dy={0} fade={0.5} />
      <Overlay>
        {t >= hit
          ? CHUNKS.map((c, i) => {
              const d = c.v * fly * (1 + 0.6 * strip);
              const x = cx + Math.cos(c.a) * (R0 * c.r0 + d);
              const y = cy - Math.sin(c.a) * (R0 * c.r0 + d) + 40 * fly * fly;
              return <circle key={i} cx={x} cy={y} r={c.r} fill={`rgb(${c.g + 40},${c.g + 25},${c.g + 10})`} opacity={Math.max(0, 1 - fly / 2.2)} />;
            })
          : null}
        <ProtoPlanet cx={cx} cy={cy} R={R} core={core} />
        {impT < 1 ? (
          <g>
            <circle cx={ix} cy={iy} r={110} fill="#5d5046" />
            <circle cx={ix} cy={iy} r={110} fill="none" stroke="#8a7d70" strokeWidth={3} />
          </g>
        ) : null}
        <circle cx={cx + R0 * 0.62} cy={cy - R0 * 0.5} r={140} fill="#fff1c8" opacity={0.6 * flash} filter="url(#pgSoft14)" />
        <Label x={cx} y={cy + R0 + 90} text="YOUNG MERCURY" t={pop(t, S.p8 + 0.15) * interpolate(t, [blast, blast + 0.3], [1, 0], clamp)} size={36} anchor="middle" />
        <Label x={cx} y={cy + R0 + 90} text="MOSTLY IRON LEFT" t={pop(t, blast + 0.5)} size={36} anchor="middle" />
        <Title text="A GIANT IMPACT?" t={pop(t, S.p8 + 0.08)} />
      </Overlay>
    </AbsoluteFill>
  );
};

// Scenario 2: formed farther out (about as far as Mars, ESA) and knocked inward (finding 9).
const P9: React.FC<{ t: number }> = ({ t }) => {
  const sx = 250;
  const sy = 640;
  const inner = { a: 430, b: 150 };
  const outer = { a: 1200, b: 420 };
  const at = (o: { a: number; b: number }, ph: number) => ({ x: sx + o.a * Math.cos(ph), y: sy + o.b * Math.sin(ph) });
  const knock = w0('knocked');
  const move = interpolate(t, [knock, S.p10 - 0.1], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const ph = -0.32 + 0.22 * (t - S.p9);
  const po = at(outer, ph);
  const pi = at(inner, ph + 0.5);
  const p = { x: po.x + (pi.x - po.x) * move, y: po.y + (pi.y - po.y) * move };
  const ring = (o: { a: number; b: number }) => <ellipse cx={sx} cy={sy} rx={o.a} ry={o.b} fill="none" stroke={LEMON} strokeOpacity={0.55} strokeWidth={3} />;
  const kick = interpolate(t, [knock - 0.05, knock + 0.1, knock + 0.6], [0, 1, 0], clamp);
  return (
    <AbsoluteFill>
      <Ground2D />
      <GlobeStars dx={0} dy={0} fade={0.5} />
      <Overlay>
        <defs>
          <radialGradient id="p9sun" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#FFF6B0" stopOpacity={1} />
            <stop offset="22%" stopColor="#F2D800" stopOpacity={0.95} />
            <stop offset="45%" stopColor="#9C7A06" stopOpacity={0.4} />
            <stop offset="100%" stopColor="#000" stopOpacity={0} />
          </radialGradient>
        </defs>
        <ellipse cx={sx} cy={sy} rx={520} ry={420} fill="url(#p9sun)" />
        <circle cx={sx} cy={sy} r={92} fill="#F5F9FB" filter="url(#pgSoft6)" />
        {ring(inner)}
        {ring(outer)}
        {move > 0 ? (
          <path d={`M${po.x},${po.y} Q${(po.x + pi.x) / 2 + 160},${(po.y + pi.y) / 2 + 220} ${p.x},${p.y}`} fill="none" stroke="#FFFFFF" strokeOpacity={0.6} strokeWidth={3} strokeDasharray="10 12" />
        ) : null}
        <circle cx={p.x} cy={p.y} r={22} fill="#b9b0a4" />
        <circle cx={p.x} cy={p.y} r={46} fill="#fff1c8" opacity={0.7 * kick} filter="url(#pgSoft14)" />
        {/* round 2: labels sit in clear space between the orbits (round 1 had lines running through them) */}
        <Label x={90} y={850} text="MERCURY'S ORBIT TODAY" t={pop(t, S.p9 + 0.2)} size={30} />
        <Label x={560} y={178} text="ABOUT AS FAR OUT AS MARS" t={pop(t, w0('farther'))} size={30} />
        <Title text="BORN FARTHER OUT?" t={pop(t, S.p9 + 0.08)} />
      </Overlay>
    </AbsoluteFill>
  );
};

// Real footage: MESSENGER departing Mercury after its second flyby, 6 Oct 2008 (NASA PIA11412), 512 px upscaled.
// Round 2: starts 2.3 s in, where the whole disc is in frame (round 1 began on frames that crop the poles), slowed
// to 0.72 so the last frame of the clip lands at the cut to black.
const P10: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    <div style={{ position: 'absolute', left: (GW - 1080) / 2, top: 0, width: 1080, height: 1080 }}>
      <OffthreadVideo src={staticFile('spacerace_assets/dc02_mercury/pia11412_messenger_departing_1080.mp4')} startFrom={55} playbackRate={0.72} muted style={{ width: 1080, height: 1080 }} />
    </div>
    <Credit text="Video courtesy of NASA/JHU APL/Carnegie Institution of Washington" />
  </AbsoluteFill>
);

const Shot: React.FC<{ t: number }> = ({ t }) => {
  if (t < S.h2) return <H1 t={t} />;
  if (t < S.h3) return <H2 t={t} />;
  if (t < S.h4) return <H3 t={t} />;
  if (t < S.h5) return <H4 t={t} />;
  if (t < S.h6) return <H5 t={t} />;
  if (t < S.p1) return <H6 t={t} />;
  if (t < S.p3) return <P1 t={t} />;
  if (t < S.p4) return <P3 t={t} />;
  if (t < S.p5) return <P4 t={t} />;
  if (t < S.p6) return <P5 t={t} />;
  if (t < S.p8) {
    if (t < S.p7) return <P6 t={t} />;
    const a = interpolate(t, [S.p7, S.p7 + DISSOLVE], [0, 1], clamp);
    return (
      <AbsoluteFill>
        {a < 1 ? <P6 t={t} /> : null}
        <AbsoluteFill style={{ opacity: a }}><P7 t={t} /></AbsoluteFill>
      </AbsoluteFill>
    );
  }
  if (t < S.p9) return <P8 t={t} />;
  if (t < S.p10) return <P9 t={t} />;
  return null;
};

export const DC02_Pilot: React.FC = () => {
  useFonts();
  const frame = useCurrentFrame();
  const t = frame / FPS;
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <Shot t={t} />
      {/* round 2: a faint moving grain over everything breaks up the banding the judge saw in the soft glows */}
      <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0, mixBlendMode: 'overlay', opacity: 0.05, pointerEvents: 'none' }}>
        <filter id="pgGrain" x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={1} seed={frame % 97} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width={GW} height={GH} filter="url(#pgGrain)" />
      </svg>
      <Sequence from={Math.round(S.p10 * FPS)} durationInFrames={Math.round((S.black - S.p10) * FPS)} name="NASA MESSENGER departing (PIA11412)">
        <P10 />
      </Sequence>
    </AbsoluteFill>
  );
};

