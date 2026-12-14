import React from 'react';
import { AbsoluteFill, interpolate, Sequence, useCurrentFrame } from 'remotion';
import { BrandThemeId } from '../tokens';
import { V2D02_ThrustWeightGauge } from './V2D02_SizeAndPhysics';
import { V2D03_CutawayPiP } from './V2D03_CutawayAndHardware';
import { V2D04_TacticalSurfaceMap } from './V2D04_TacticalSurfaceMap';
import { V2D05_SpotlightScoreboard } from './V2D05_SpotlightScoreboard';
import {
  RgbGlitchWhipOverlay,
  V2D06_PaperHighlighter,
  V2D07_PhotoHighlightAndLowerThird,
  V2D08_VintageEraPaper,
} from './V2D06_07_08_EditorialAndTransitions';

/**
 * Whole-Channel Layer 2 Complete Motion Showcase (42.0s = 1008 frames @ 24fps):
 * Demonstrates ALL 7 remaining Whole-Channel Layer 2 systems in living motion (2D-03, 2D-04, 2D-05, 2D-02C, 2D-06, 2D-07, 2D-08),
 * linked smoothly by all 3 measured @TheSpaceRaceYT whole-channel transitions (CrossDissolve, RgbGlitchWhip, DipToBlack)!
 */
export const WholeChannel_Layer2_MotionReel36s: React.FC<{ theme?: BrandThemeId }> = ({
  theme = 'spacerace_benchmark',
}) => {
  const frame = useCurrentFrame();

  const cross1 = interpolate(frame, [138, 150], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const glitch1 = interpolate(frame, [285, 291], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const cross2 = interpolate(frame, [426, 438], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const glitch2 = interpolate(frame, [573, 579], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const cross3 = interpolate(frame, [714, 726], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const dipBlack = interpolate(frame, [857, 864, 871], [0, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: '#02060D' }}>
      {/* 1. 2D-03 Cutaway + Icon Link + Archival PiP (0-6s) */}
      <Sequence from={0} durationInFrames={150}>
        <V2D03_CutawayPiP theme={theme} />
      </Sequence>

      {/* 2. 2D-04 Tactical Lunar South Pole Map (6-12s, CrossDissolve) */}
      <Sequence from={138} durationInFrames={150}>
        <AbsoluteFill style={{ opacity: cross1 }}>
          <V2D04_TacticalSurfaceMap theme={theme} />
        </AbsoluteFill>
      </Sequence>

      {/* 3. 2D-05 5-Nation Spotlight Scoreboard (12-18s, RgbGlitchWhip) */}
      <Sequence from={288} durationInFrames={150}>
        <V2D05_SpotlightScoreboard activeRowIndex={4} theme={theme} />
      </Sequence>

      {/* 4. 2D-02C Live Animated Thrust vs Weight Gauge + Pad & Mechazilla (18-24s, CrossDissolve) */}
      <Sequence from={426} durationInFrames={150}>
        <AbsoluteFill style={{ opacity: cross2 }}>
          <V2D02_ThrustWeightGauge thrustPct={0.86} weightPct={0.42} animated={true} theme={theme} />
        </AbsoluteFill>
      </Sequence>

      {/* 5. 2D-06 Real Science Paper Red-Highlighter (24-30s, RgbGlitchWhip) */}
      <Sequence from={576} durationInFrames={150}>
        <V2D06_PaperHighlighter theme={theme} />
      </Sequence>

      {/* 6. 2D-07 NASA Photo Hard-Clipped Sputnik Planitia + Texas + 3-Tier Lower-Third (30-36s, CrossDissolve) */}
      <Sequence from={714} durationInFrames={150}>
        <AbsoluteFill style={{ opacity: cross3 }}>
          <V2D07_PhotoHighlightAndLowerThird theme={theme} />
        </AbsoluteFill>
      </Sequence>

      {/* 7. 2D-08 Vintage Textured Era Paper Archive (36-42s, DipToBlack) */}
      <Sequence from={864} durationInFrames={144}>
        <V2D08_VintageEraPaper theme={theme} />
      </Sequence>

      <RgbGlitchWhipOverlay progress={glitch1} />
      <RgbGlitchWhipOverlay progress={glitch2} />
      {dipBlack > 0.01 && <AbsoluteFill style={{ backgroundColor: '#000000', opacity: dipBlack, pointerEvents: 'none' }} />}
    </AbsoluteFill>
  );
};
