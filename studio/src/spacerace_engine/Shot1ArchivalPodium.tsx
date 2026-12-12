import React from 'react';
import { AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { SHOTS } from './tokens';

/**
 * Shot 1 (0:00 - 4.4s): Authentic Public Domain NASA Administrator footage
 * with subtle CRT horizontal scanline overlay and gentle documentary push-in.
 * Zero on-screen text clutter (matches @TheSpaceRaceYT Moon Hole 0:00-0:05).
 */
export const Shot1ArchivalPodium: React.FC = () => {
  const frame = useCurrentFrame();
  if (frame > SHOTS.shot1End) return null;

  const fadeIn = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: 'clamp' });
  const pushScale = interpolate(frame, [0, SHOTS.shot1End], [1.0, 1.04], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000', opacity: fadeIn, overflow: 'hidden' }}>
      <div
        style={{
          width: '100%',
          height: '100%',
          transform: `scale(${pushScale})`,
          transformOrigin: '50% 42%',
          filter: 'contrast(1.06) saturate(0.86) brightness(0.92)',
        }}
      >
        <OffthreadVideo
          src={staticFile('spacerace_assets/nasa_admin_nelson_1080p.mp4')}
          muted
          style={{ width: '100%', height: '100%', objectFit: 'cover' }}
        />
      </div>

      {/* Subtle authentic CRT broadcast scanlines + soft vignette */}
      <AbsoluteFill
        style={{
          backgroundImage:
            'repeating-linear-gradient(0deg, rgba(0,0,0,0.22) 0px, rgba(0,0,0,0.22) 1px, transparent 1px, transparent 4px)',
          pointerEvents: 'none',
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 48%, rgba(0,0,0,0.58) 100%)',
          pointerEvents: 'none',
        }}
      />
    </AbsoluteFill>
  );
};
