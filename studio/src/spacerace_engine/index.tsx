import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { SpaceRaceCleanSlate30s } from './SpaceRaceCleanSlate30s';
import { SPACERACE_CONFIG } from './tokens';

const SpaceRaceRoot: React.FC = () => (
  <Composition
    id="SpaceRaceCleanSlate30s"
    component={SpaceRaceCleanSlate30s}
    durationInFrames={SPACERACE_CONFIG.durationInFrames}
    fps={SPACERACE_CONFIG.fps}
    width={SPACERACE_CONFIG.width}
    height={SPACERACE_CONFIG.height}
  />
);

registerRoot(SpaceRaceRoot);
