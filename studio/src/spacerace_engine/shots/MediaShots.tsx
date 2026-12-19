/**
 * Archival shots, in the approved MTArch look: full-bleed pictures and footage with a plain white credit line
 * touching the top edge.
 * still: an image pushed in toward a focus point; labels may carry pointer lines whose ends move with the picture.
 * clip: a video file, centred, muted (the episode's mix is muxed afterwards). Played inside a Sequence by the episode.
 */
import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, random, staticFile } from 'remotion';
import { GH, GW } from '../episodes/dc02_mercury/MercuryGlobe';
import type { ShotCtx } from './time';
import type { ClipShot as ClipShotSpec, StillShot as StillShotSpec, XY } from './types';
import { Decor, Grain } from './ui';

// v3.2: the one dark space look for every real photo and clip (the side-by-side judges called the clean-room and pad
// photos "blinding" and the film four clashing looks): exposure and whites down, cool shadows and warm highlights,
// a vignette and a fine grain. Opt-in with grade: 'space'.
const SPACE_FILTER = 'brightness(0.74) contrast(1.12) saturate(0.86)';
const SpaceGrade: React.FC<{ ctx: ShotCtx }> = ({ ctx }) => (
  <>
    <AbsoluteFill style={{ backgroundColor: 'rgb(214,224,244)', mixBlendMode: 'multiply' }} />
    <AbsoluteFill style={{ background: 'linear-gradient(135deg, rgba(255,176,96,0.22) 0%, rgba(128,128,128,0) 50%, rgba(28,58,120,0.3) 100%)', mixBlendMode: 'soft-light' }} />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.6) 100%)' }} />
    <Grain frame={ctx.frame} opacity={0.08} />
  </>
);
const gradeFilter = (grade: string | undefined, filter: string | undefined) =>
  [grade === 'space' ? SPACE_FILTER : '', filter ?? ''].join(' ').trim() || undefined;

/** v3.2: a foreground layer of slow dust specks drifting across a photo (seeded; a cheap 2.5D depth cue). */
const Dust: React.FC<{ ctx: ShotCtx; n: number }> = ({ ctx, n }) => {
  const t = ctx.t - ctx.start;
  return (
    <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0 }}>
      {Array.from({ length: n }, (_, i) => {
        const vx = 6 + 22 * random(`du-vx-${i}`);
        const vy = -4 + 8 * random(`du-vy-${i}`);
        const x = (((random(`du-x-${i}`) * GW + vx * t) % GW) + GW) % GW;
        const y = (((random(`du-y-${i}`) * GH + vy * t) % GH) + GH) % GH;
        const r = 0.8 + 2.6 * random(`du-r-${i}`) ** 2;
        return <circle key={i} cx={x} cy={y} r={r} fill="#fff4e0" opacity={0.12 + 0.3 * random(`du-o-${i}`)} />;
      })}
    </svg>
  );
};

const fitBox = (size: XY, fit: StillShotSpec['fit']) => {
  const [iw, ih] = size;
  const byW = { w: GW, h: GW * (ih / iw) };
  const byH = { w: GH * (iw / ih), h: GH };
  const f = fit ?? 'width';
  if (f === 'width') return byW;
  if (f === 'height') return byH;
  const wider = iw / ih > GW / GH;
  if (f === 'contain') return wider ? byW : byH;
  return wider ? byH : byW; // cover
};

export const StillShot: React.FC<{ spec: StillShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const s = ctx.N(spec.push, 1);
  const focus = spec.focus ?? [0.5, 0.5];
  const fx = focus[0] * GW;
  const fy = focus[1] * GH;
  const box = fitBox(spec.size, spec.fit);
  const left = (GW - box.w) / 2;
  const top = (GH - box.h) / 2;
  const rot = ctx.N(spec.motion?.rotate, 0);
  const mdx = ctx.N(spec.motion?.dx, 0);
  const mdy = ctx.N(spec.motion?.dy, 0);
  const ra = (rot * Math.PI) / 180;
  // a point of the picture: scaled and turned about the focus, then drifted (pointers follow the picture)
  const mapPoint = (p: XY): XY => {
    const vx = (p[0] - fx) * s;
    const vy = (p[1] - fy) * s;
    return [fx + vx * Math.cos(ra) - vy * Math.sin(ra) + mdx, fy + vx * Math.sin(ra) + vy * Math.cos(ra) + mdy];
  };
  const moving = !!spec.motion;
  return (
    <AbsoluteFill style={{ backgroundColor: spec.background ?? '#000', overflow: 'hidden' }}>
      <div style={{ position: 'absolute', left, top, width: box.w, height: box.h, transformOrigin: `${fx - left}px ${fy - top}px`,
        transform: moving ? `translate(${mdx}px, ${mdy}px) rotate(${rot}deg) scale(${s})` : `scale(${s})` }}>
        <Img src={staticFile(spec.src)} style={{ width: box.w, height: box.h, filter: gradeFilter(spec.grade, spec.filter) }} />
      </div>
      {spec.grade === 'space' ? <SpaceGrade ctx={ctx} /> : null}
      {spec.motion?.dust ? <Dust ctx={ctx} n={spec.motion.dust} /> : null}
      <Decor ctx={ctx} spec={spec} mapPoint={mapPoint} />
    </AbsoluteFill>
  );
};

export const ClipShot: React.FC<{ spec: ClipShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const w = spec.width ?? GW;
  const h = spec.height ?? GH;
  const from = Math.round((spec.startFromS ?? 0) * ctx.fps);
  // picture v3.1: a small archival clip as a framed inset over a dark, blurred copy of itself (no black void around it)
  const bw = GW * 1.15;
  const bh = (bw * h) / w;
  return (
    <AbsoluteFill style={{ backgroundColor: '#000', overflow: 'hidden' }}>
      {spec.backdrop === 'blur' ? (
        <div style={{ position: 'absolute', left: (GW - bw) / 2, top: (GH - bh) / 2, width: bw, height: bh }}>
          <OffthreadVideo src={staticFile(spec.src)} startFrom={from} playbackRate={spec.playbackRate ?? 1} muted
            style={{ width: bw, height: bh, filter: 'blur(28px) brightness(0.45) saturate(1.2)' }} />
        </div>
      ) : null}
      <div style={{ position: 'absolute', left: (GW - w) / 2, top: (GH - h) / 2, width: w, height: h,
        ...(spec.push !== undefined ? { transform: `scale(${ctx.N(spec.push, 1)})` } : {}),
        ...(spec.frame ? { outline: '6px solid rgba(240,236,224,0.9)', boxShadow: '0 18px 60px rgba(0,0,0,0.75)', overflow: 'hidden' } : {}) }}>
        <OffthreadVideo src={staticFile(spec.src)} startFrom={from} playbackRate={spec.playbackRate ?? 1} muted
          style={{ width: w, height: h, filter: gradeFilter(spec.grade, spec.filter), transform: spec.crop ? `scale(${spec.crop})` : undefined }} />
      </div>
      {spec.grade === 'space' ? <SpaceGrade ctx={ctx} /> : null}
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};
