import React from 'react';
import { Composition } from 'remotion';
import { RoverProofVideo } from './rover3d/RoverProofVideo';
import { DizzyProofVideo } from './dizzy_cosmos_3d/DizzyProofVideo';
import { DizzyAssetShowcase } from './dizzy_cosmos_3d/assets/DizzyAssetShowcase';
import { Dc01GapAndThumbs } from './dizzy_cosmos_3d/assets/Dc01GapAndThumbs';
import { Dc01StressTestVideo } from './dizzy_cosmos_3d/Dc01StressTestVideo';
import { Dc01FullEpisode } from './dizzy_cosmos_3d/Dc01FullEpisode';
import { Dc01HardestStillV3 } from './dizzy_cosmos_3d/Dc01HardestStillV3';
import { Dc01MatchTestV3 } from './dizzy_cosmos_3d/Dc01MatchTestV3';
import { Dc01FullEpisodeV3, Dc01V3StillShowcase } from './dizzy_cosmos_3d/v3/Dc01FullEpisodeV3';
import { SpaceRaceMatchTestV4 } from './dizzy_cosmos_3d/v3/SpaceRaceMatchTestV4';
import { SpaceRaceCleanSlate30s } from './spacerace_engine/SpaceRaceCleanSlate30s';
import { SPACERACE_CONFIG } from './spacerace_engine/tokens';
import { DC01_V3_META } from './dizzy_cosmos_3d/v3/dc01TimelineV3';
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
    <Composition
      id="Dc01HardestStillV3"
      component={Dc01HardestStillV3}
      durationInFrames={90}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="Dc01MatchTestV3"
      component={Dc01MatchTestV3}
      durationInFrames={420}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="Dc01V3StillShowcase"
      component={Dc01V3StillShowcase}
      durationInFrames={12}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="Dc01FullEpisodeV3"
      component={Dc01FullEpisodeV3}
      durationInFrames={DC01_V3_META.totalFrames}
      fps={DC01_V3_META.fps}
      width={DC01_V3_META.width}
      height={DC01_V3_META.height}
    />
    <Composition
      id="SpaceRaceMatchTestV4"
      component={SpaceRaceMatchTestV4}
      durationInFrames={240}
      fps={30}
      width={1920}
      height={1080}
    />
    <Composition
      id="SpaceRaceCleanSlate30s"
      component={SpaceRaceCleanSlate30s}
      durationInFrames={SPACERACE_CONFIG.durationInFrames}
      fps={SPACERACE_CONFIG.fps}
      width={SPACERACE_CONFIG.width}
      height={SPACERACE_CONFIG.height}
    />
  </>
);
