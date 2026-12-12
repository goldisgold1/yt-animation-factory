import React from 'react';
import { AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { SHOTS } from './tokens';

/**
 * Shot 5 (24.42s - 30.00s): Rendered inside <Sequence from={SHOTS.shot5Start}> so local frame starts at 0!
 * Authentic Public Domain NASA 1080p Orion + Crescent Moon + Earth footage with subtle CRT scanlines.
 */
export const Shot5ArchivalConfOutro: React.FC = () => {
  const local = useCurrentFrame();
  const total = SHOTS.shot5End - SHOTS.shot5Start;

  const pushScale = interpolate(local, [0, total], [1.0, 1.048], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const endFade = interpolate(local, [total - 16, total], [1, 0.08], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000', opacity: endFade, overflow: 'hidden' }}>
      <div
        style={{
          width: '100%',
          height: '100%',
          transform: `scale(${pushScale})`,
          transformOrigin: '50% 44%',
          filter: 'contrast(1.07) saturate(0.88) brightness(0.93)',
        }}
      >
        <OffthreadVideo
          src={staticFile('spacerace_assets/nasa_moonbase_conf_1080p.mp4')}
          muted
          style={{ width: '100%', height: '100%', objectFit: 'cover' }}
        />
      </div>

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
            'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.56) 100%)',
          pointerEvents: 'none',
        }}
      />
    </AbsoluteFill>
  );
};
