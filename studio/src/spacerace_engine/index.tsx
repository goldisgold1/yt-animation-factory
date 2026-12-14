import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { SpaceRaceCleanSlate30s } from './SpaceRaceCleanSlate30s';
import { EditorialGallery10 } from './editorial/EditorialGallery10';
import { Step4A_2D01_Still } from './vector_explainer/V2D01_OrbitalSystem';
import { Step4B_2D01_Motion30s, DEFAULT_2D01_TIMING } from './vector_explainer/V2D01_Step4B_Motion';
import { SPACERACE_CONFIG } from './tokens';

const SpaceRaceRoot: React.FC = () => (
  <>
    <Composition
      id="Step4A-2D01-Still"
      component={Step4A_2D01_Still}
      durationInFrames={1}
      fps={24}
      width={1920}
      height={1080}
    />
    <Composition
      id="Step4B-2D01-Motion30s"
      component={Step4B_2D01_Motion30s}
      durationInFrames={720}
      fps={24}
      width={1920}
      height={1080}
      defaultProps={{ timing: DEFAULT_2D01_TIMING }}
    />
    <Composition
      id="SpaceRaceCleanSlate30s"
      component={SpaceRaceCleanSlate30s}
      durationInFrames={SPACERACE_CONFIG.durationInFrames}
      fps={SPACERACE_CONFIG.fps}
      width={SPACERACE_CONFIG.width}
      height={SPACERACE_CONFIG.height}
    />
    <Composition
      id="EditorialGallery10"
      component={EditorialGallery10}
      durationInFrames={960}
      fps={SPACERACE_CONFIG.fps}
      width={SPACERACE_CONFIG.width}
      height={SPACERACE_CONFIG.height}
    />
  </>
);

registerRoot(SpaceRaceRoot);
