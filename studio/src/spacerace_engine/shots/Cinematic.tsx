/**
 * Cinematic layers for globe shots (owner, 2026-12-17: "cinematic nasa, dune feels", "christopher nolan type of
 * color"): the real Milky Way behind the planet, and the Sun as a light source in frame.
 *
 * Sky: NASA SVS 4851 "Deep Star Maps 2020", galactic projection (public domain), converted from the 4K EXR with a
 * +2 stop exposure and an sRGB curve. Equirectangular, 4096x2048: the Milky Way runs across the middle and the
 * galactic centre sits at (0.5, 0.5). Keep it dim: a camera exposed for a sunlit planet barely sees stars.
 * Flare: a warm core and halo, a faint horizontal streak and two small ghosts toward the frame centre. Screen blend.
 * Deterministic: everything is a function of the props.
 */
import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';

export const NASA_SKY = 'spacerace_assets/textures/nasa_svs4851_starmap_2020_4k_gal.jpg';
const W = 1920;
const H = 1080;
const MAP_W = 4096;
const MAP_H = 2048;

export type SkyProps = {
  u: number; // map x of the frame centre, 0..1 (0.5 = galactic centre)
  v: number; // map y of the frame centre, 0..1
  zoom: number; // 1 = the whole map is 1920 px wide; 2 to 3 reads well behind a planet
  roll: number; // degrees, tilts the Milky Way band
  opacity: number;
  dx: number; // px drift, for slow camera moves
  dy: number;
};

export const NasaSky: React.FC<SkyProps> = ({ u, v, zoom, roll, opacity, dx, dy }) => {
  const s = (zoom * W) / MAP_W;
  const w = MAP_W * s;
  const h = MAP_H * s;
  return (
    <AbsoluteFill style={{ overflow: 'hidden', opacity }}>
      <div style={{ position: 'absolute', left: W / 2, top: H / 2, transform: `rotate(${roll}deg)` }}>
        <Img
          src={staticFile(NASA_SKY)}
          style={{ position: 'absolute', left: -u * w + dx, top: -v * h + dy, width: w, height: h, filter: 'brightness(0.85) contrast(1.15) saturate(0.85)' }}
        />
      </div>
    </AbsoluteFill>
  );
};

// ghosts: off by default (look test r1: lens-ghost rings read as cheap next to the restrained grade)
export type FlareProps = { x: number; y: number; strength: number; size: number; ghosts?: boolean };

export const SunFlare: React.FC<FlareProps> = ({ x, y, strength, size, ghosts = false }) => {
  if (strength <= 0) return null;
  const cx = W / 2;
  const cy = H / 2;
  const ghost = (k: number) => ({ x: x + (cx - x) * k, y: y + (cy - y) * k });
  const g1 = ghost(0.55);
  const g2 = ghost(1.25);
  const id = `fl${Math.round(x)}_${Math.round(y)}`;
  return (
    <svg width={W} height={H} style={{ position: 'absolute', inset: 0, mixBlendMode: 'screen', pointerEvents: 'none' }}>
      <defs>
        <radialGradient id={`${id}-core`}>
          <stop offset="0%" stopColor="#ffffff" stopOpacity={1} />
          <stop offset="18%" stopColor="#fff4e0" stopOpacity={0.95} />
          <stop offset="45%" stopColor="#ffc98a" stopOpacity={0.35} />
          <stop offset="100%" stopColor="#ff9a40" stopOpacity={0} />
        </radialGradient>
        <radialGradient id={`${id}-halo`}>
          <stop offset="0%" stopColor="#ffd9a8" stopOpacity={0.35} />
          <stop offset="50%" stopColor="#c87a3a" stopOpacity={0.1} />
          <stop offset="100%" stopColor="#000000" stopOpacity={0} />
        </radialGradient>
        <linearGradient id={`${id}-streak`} x1="0" x2="1" y1="0" y2="0">
          <stop offset="0%" stopColor="#7fb6ff" stopOpacity={0} />
          <stop offset="50%" stopColor="#d6e8ff" stopOpacity={0.55} />
          <stop offset="100%" stopColor="#7fb6ff" stopOpacity={0} />
        </linearGradient>
        <radialGradient id={`${id}-ghost`}>
          <stop offset="60%" stopColor="#9fd0ff" stopOpacity={0} />
          <stop offset="85%" stopColor="#9fd0ff" stopOpacity={0.12} />
          <stop offset="100%" stopColor="#9fd0ff" stopOpacity={0} />
        </radialGradient>
      </defs>
      <g opacity={strength}>
        <circle cx={x} cy={y} r={size * 9} fill={`url(#${id}-halo)`} />
        <ellipse cx={x} cy={y} rx={size * 14} ry={size * 0.22} fill={`url(#${id}-streak)`} />
        <circle cx={x} cy={y} r={size * 2.2} fill={`url(#${id}-core)`} />
        {ghosts ? (
          <>
            <circle cx={g1.x} cy={g1.y} r={size * 0.9} fill={`url(#${id}-ghost)`} />
            <circle cx={g2.x} cy={g2.y} r={size * 1.6} fill={`url(#${id}-ghost)`} />
          </>
        ) : null}
      </g>
    </svg>
  );
};

/** Darkens the frame edges a little, the way a lens does. */
export const Vignette: React.FC<{ strength: number }> = ({ strength }) =>
  strength > 0 ? (
    <AbsoluteFill style={{ pointerEvents: 'none', background: `radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,${0.55 * strength}) 100%)` }} />
  ) : null;
