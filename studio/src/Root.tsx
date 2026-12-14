import React from 'react';
import { Composition } from 'remotion';
import { SpaceRaceCleanSlate30s } from './spacerace_engine/SpaceRaceCleanSlate30s';
import { EditorialGallery10 } from './spacerace_engine/editorial/EditorialGallery10';
import { SPACERACE_CONFIG } from './spacerace_engine/tokens';

export const Root: React.FC = () => (
  <>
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
