import React from 'react';
import { Composition } from 'remotion';
import { RoverProofVideo } from './rover3d/RoverProofVideo';
import { DizzyProofVideo } from './dizzy_cosmos_3d/DizzyProofVideo';
import { DizzyAssetShowcase } from './dizzy_cosmos_3d/assets/DizzyAssetShowcase';
import { Dc01GapAndThumbs } from './dizzy_cosmos_3d/assets/Dc01GapAndThumbs';
import { Dc01StressTestVideo } from './dizzy_cosmos_3d/Dc01StressTestVideo';
import { Dc01FullEpisode } from './dizzy_cosmos_3d/Dc01FullEpisode';
import { DC01_TIMELINE } from './dizzy_cosmos_3d/dc01Timeline';
import { DIZZY_LAYOUT } from './dizzy_cosmos_3d/palette';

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
    <Composition
      id="DizzyProof"
      component={DizzyProofVideo}
      durationInFrames={DIZZY_LAYOUT.durationInFrames}
      fps={DIZZY_LAYOUT.fps}
      width={DIZZY_LAYOUT.width}
      height={DIZZY_LAYOUT.height}
      defaultProps={{ mode: 'full' as const }}
    />
    <Composition
      id="DizzyProof960"
      component={DizzyProofVideo}
      durationInFrames={DIZZY_LAYOUT.durationInFrames}
      fps={DIZZY_LAYOUT.fps}
      width={960}
      height={540}
      defaultProps={{ mode: 'full' as const }}
    />
    <Composition
      id="DizzyAssetShowcase"
      component={DizzyAssetShowcase}
      durationInFrames={12}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="Dc01GapAndThumbs"
      component={Dc01GapAndThumbs}
      durationInFrames={6}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="Dc01StressTest"
      component={Dc01StressTestVideo}
      durationInFrames={1090}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="Dc01FullEpisode"
      component={Dc01FullEpisode}
      durationInFrames={DC01_TIMELINE.totalFrames}
      fps={DC01_TIMELINE.fps}
      width={DC01_TIMELINE.width}
      height={DC01_TIMELINE.height}
    />
  </>
);
