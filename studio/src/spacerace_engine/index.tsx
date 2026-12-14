import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { SpaceRaceCleanSlate30s } from './SpaceRaceCleanSlate30s';
import { EditorialGallery10 } from './editorial/EditorialGallery10';
import { SPACERACE_CONFIG } from './tokens';

const SpaceRaceRoot: React.FC = () => (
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

registerRoot(SpaceRaceRoot);
