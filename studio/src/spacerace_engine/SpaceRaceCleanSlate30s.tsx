import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { SHOTS } from './tokens';
import { Shot1ArchivalPodium } from './Shot1ArchivalPodium';
import { Shot2MoonTerminator3D } from './Shot2MoonTerminator3D';
import { Shot3BlenderCrater3D } from './Shot3BlenderCrater3D';
import { Shot4BlueprintTacticalMap } from './Shot4BlueprintTacticalMap';
import { Shot5ArchivalConfOutro } from './Shot5ArchivalConfOutro';

/**
 * Authentic horizontal VHS scanline glitch burst (matches @TheSpaceRaceYT Moon Hole 0:24-0:25).
 * Deterministic slice offsets + faint RGB static flicker lasting exactly 8 frames (~0.33s).
 */
const VhsGlitchBurst: React.FC<{ start: number; end: number }> = ({ start, end }) => {
  const frame = useCurrentFrame();
  if (frame < start || frame > end) return null;

  const progress = (frame - start) / Math.max(1, end - start);
  const intensity = Math.sin(progress * Math.PI); // peaks cleanly right on the cut frame

  const bands = Array.from({ length: 14 }).map((_, i) => {
    const seed = Math.sin((frame + 17) * 91.7 + i * 37.3) * 43758.5453;
    const r = seed - Math.floor(seed);
    const seed2 = Math.sin((frame + 5) * 43.1 + i * 71.9) * 19384.221;
    const r2 = seed2 - Math.floor(seed2);
    return {
      top: i * 78 + (r * 24 - 12),
      height: 12 + r2 * 44,
      shift: (r - 0.5) * 110 * intensity,
      alpha: (0.18 + r2 * 0.42) * intensity,
      tint: i % 3 === 0 ? 'rgba(90, 215, 255, 0.28)' : i % 3 === 1 ? 'rgba(255, 255, 255, 0.36)' : 'rgba(255, 70, 120, 0.22)',
    };
  });

  return (
    <AbsoluteFill style={{ pointerEvents: 'none', overflow: 'hidden', mixBlendMode: 'screen' }}>
      {bands.map((b, idx) => (
        <div
          key={idx}
          style={{
            position: 'absolute',
            left: -60,
            right: -60,
            top: b.top,
            height: b.height,
            transform: `translateX(${b.shift}px)`,
            background: `repeating-linear-gradient(90deg, ${b.tint} 0px, ${b.tint} 6px, rgba(0,0,0,0) 6px, rgba(0,0,0,0) 14px)`,
            opacity: b.alpha,
          }}
        />
      ))}
      {/* Horizontal scanline tear flash */}
      <AbsoluteFill
        style={{
          backgroundImage:
            'repeating-linear-gradient(0deg, rgba(255,255,255,0.22) 0px, rgba(255,255,255,0.22) 2px, transparent 2px, transparent 6px)',
          opacity: intensity * 0.55,
        }}
      />
    </AbsoluteFill>
  );
};

/**
 * 100% Clean-Slate @TheSpaceRaceYT 30-Second Match Test (720 frames @ 24fps, 1920x1080).
 * ZERO imports from Carter v3 or any prior style codebase!
 */
export const SpaceRaceCleanSlate30s: React.FC = () => {
  const frame = useCurrentFrame();
  const inVhs1 = frame >= SHOTS.vhs1Start && frame <= SHOTS.vhs1End;
  const inVhs2 = frame >= SHOTS.vhs2Start && frame <= SHOTS.vhs2End;
  const inVhs = inVhs1 || inVhs2;

  // Real analog horizontal VHS tracking jitter + brief RGB contrast spike right on the cut frames!
  const jitterX = inVhs ? Math.sin(frame * 37.3) * 26 : 0;
  const skewX = inVhs ? Math.cos(frame * 29.1) * 3.8 : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000', overflow: 'hidden' }}>
      <AbsoluteFill
        style={{
          transform: inVhs ? `translateX(${jitterX}px) skewX(${skewX}deg) scale(1.03)` : undefined,
          filter: inVhs ? 'contrast(1.35) saturate(1.45) brightness(1.12)' : undefined,
        }}
      >
        <Sequence from={SHOTS.shot1Start} durationInFrames={SHOTS.shot1End - SHOTS.shot1Start}>
          <Shot1ArchivalPodium />
        </Sequence>
        <Sequence from={SHOTS.shot2Start} durationInFrames={SHOTS.shot2End - SHOTS.shot2Start}>
          <Shot2MoonTerminator3D />
        </Sequence>
        <Sequence from={SHOTS.shot3Start} durationInFrames={SHOTS.shot3End - SHOTS.shot3Start}>
          <Shot3BlenderCrater3D />
        </Sequence>
        <Sequence from={SHOTS.shot4Start} durationInFrames={SHOTS.shot4End - SHOTS.shot4Start}>
          <Shot4BlueprintTacticalMap />
        </Sequence>
        <Sequence from={SHOTS.shot5Start} durationInFrames={SHOTS.shot5End - SHOTS.shot5Start}>
          <Shot5ArchivalConfOutro />
        </Sequence>
      </AbsoluteFill>

      <VhsGlitchBurst start={SHOTS.vhs1Start} end={SHOTS.vhs1End} />
      <VhsGlitchBurst start={SHOTS.vhs2Start} end={SHOTS.vhs2End} />

      <Audio src={staticFile('spacerace_assets/audio/match_test_30s_master.wav')} />
    </AbsoluteFill>
  );
};
