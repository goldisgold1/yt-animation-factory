import React from 'react';
import { Composition } from 'remotion';
import { RoverProofVideo } from './rover3d/RoverProofVideo';

export const Root: React.FC = () => (
  <>
    <Composition
      id="RoverProof"
      component={RoverProofVideo}
      durationInFrames={304}
      fps={24}
      width={1920}
      height={1080}
    />
    <Composition
      id="RoverProof960"
      component={RoverProofVideo}
      durationInFrames={304}
      fps={24}
      width={960}
      height={540}
    />
  </>
);
