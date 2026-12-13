import React from 'react';
import { Sequence } from 'remotion';
import {
  T1_OrbitalSimulator,
  T2_PurpleScaleAndPhysics,
  T3_TacticalTopoMap,
  T4_ConcentricCutawayPiP,
  T5_ThreeTierAndBadges,
} from './TemplatesGroupA';
import {
  T6_PaperRedHighlightSweep,
  T7_FiveNationScoreboard,
  T8_NasaPhotoYellowMask,
  T9_LiveTelemetryHUD,
  T10_VintagePaperHistorical,
} from './TemplatesGroupB';

/**
 * 10-Template Clean-Slate 2D Editorial Gallery (96 frames = 4s per template, Hero Still = offset +60).
 * Covers 100% of @TheSpaceRaceYT's 22-video 2D visual grammar across all 4 editorial canvases.
 * ZERO imports from Carter v3!
 */
export const EditorialGallery10: React.FC = () => {
  const templates: React.FC[] = [
    T1_OrbitalSimulator,
    T2_PurpleScaleAndPhysics,
    T3_TacticalTopoMap,
    T4_ConcentricCutawayPiP,
    T5_ThreeTierAndBadges,
    T6_PaperRedHighlightSweep,
    T7_FiveNationScoreboard,
    T8_NasaPhotoYellowMask,
    T9_LiveTelemetryHUD,
    T10_VintagePaperHistorical,
  ];

  return (
    <>
      {templates.map((Comp, idx) => (
        <Sequence key={idx} from={idx * 96} durationInFrames={96}>
          <Comp />
        </Sequence>
      ))}
    </>
  );
};
