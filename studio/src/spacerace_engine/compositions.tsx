import React from 'react';
import { Composition } from 'remotion';
import { Step4A_2D01_Still } from './vector_explainer/V2D01_OrbitalSystem';
import { Step4B_2D01_Motion30s, DEFAULT_2D01_TIMING } from './vector_explainer/V2D01_Step4B_Motion';
import {
  Step4A_2D02_Still,
  Step4A_2D02C_Still,
  Step4B_2D02_Size18s,
  Step4B_2D02_Physics4s,
  DEFAULT_2D02_TIMING,
} from './vector_explainer/V2D02_SizeAndPhysics';
import { Step4A_2D03_Still } from './vector_explainer/V2D03_CutawayAndHardware';
import { Step4A_2D04_Still } from './vector_explainer/V2D04_TacticalSurfaceMap';
import { Step4A_2D05_Still } from './vector_explainer/V2D05_SpotlightScoreboard';
import {
  Step4A_2D06_Still,
  Step4A_2D07_Still,
  Step4A_2D08_Still,
} from './vector_explainer/V2D06_07_08_EditorialAndTransitions';
import { WholeChannel_Layer2_MotionReel36s } from './vector_explainer/WholeChannelLayer2Showcase';
import {
  DC01_2D_01_PlanetScale24s,
  DC01_2D_02_MassDensitySplit22s,
  DC01_2D_03_LaplaceResonance26s,
  DC01_2D_04_TerrainSplit24s,
  DC01_2D_05_ImpactFurrowMap26s,
  DC01_2D_06_Galileo1996WorldShift28s,
  DC01_2D_07_IronSnowDynamo22s,
  DC01_2D_08_AuroraRocking26s,
  DC01_2D_09_OceanVolumeBars22s,
  DC01_2D_10_SinkingIcePhase24s,
  DC01_2D_11_ClubSandwichCutaway26s,
  DC01_2D_12_JuiceMissionTimeline24s,
} from './episodes/dc01_ganymede/DC01_Ganymede2D';

export const SpaceRaceRoot: React.FC = () => (
  <>
    <Composition id="Step4A-2D01-Still" component={Step4A_2D01_Still} durationInFrames={1} fps={24} width={1920} height={1080} />
    <Composition id="Step4B-2D01-Motion30s" component={Step4B_2D01_Motion30s} durationInFrames={720} fps={24} width={1920} height={1080} defaultProps={{ timing: DEFAULT_2D01_TIMING, theme: 'spacerace_benchmark' }} />
    <Composition id="Step4A-2D02-Still" component={Step4A_2D02_Still} durationInFrames={1} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D02C-Still" component={Step4A_2D02C_Still} durationInFrames={1} fps={24} width={1920} height={1080} />
    <Composition id="Step4B-2D02-Size18s" component={Step4B_2D02_Size18s} durationInFrames={444} fps={24} width={1920} height={1080} defaultProps={{ timing: DEFAULT_2D02_TIMING }} />
    <Composition id="Step4B-2D02-Physics4s" component={Step4B_2D02_Physics4s} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D03-Still" component={Step4A_2D03_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D04-Still" component={Step4A_2D04_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D05-Still" component={Step4A_2D05_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D06-Still" component={Step4A_2D06_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D07-Still" component={Step4A_2D07_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D08-Still" component={Step4A_2D08_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="WholeChannel-Layer2-MotionReel36s" component={WholeChannel_Layer2_MotionReel36s} durationInFrames={1008} fps={24} width={1920} height={1080} defaultProps={{ theme: 'spacerace_benchmark' }} />
    <Composition id="DizzyCosmos-BrandSkin-Layer2-42s" component={WholeChannel_Layer2_MotionReel36s} durationInFrames={1008} fps={24} width={1920} height={1080} defaultProps={{ theme: 'dizzy_cosmos' }} />
    {/* Episode #1 (DC-01 v2 Market-Exact: 12 Unique Word-Synced 2D Vector Compositions = 294s / 40.9%) */}
    <Composition id="DC01-2D-01-PlanetScale24s" component={DC01_2D_01_PlanetScale24s} durationInFrames={576} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-02-MassDensitySplit22s" component={DC01_2D_02_MassDensitySplit22s} durationInFrames={528} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-03-LaplaceResonance26s" component={DC01_2D_03_LaplaceResonance26s} durationInFrames={624} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-04-TerrainSplit24s" component={DC01_2D_04_TerrainSplit24s} durationInFrames={576} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-05-ImpactFurrowMap26s" component={DC01_2D_05_ImpactFurrowMap26s} durationInFrames={624} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-06-Galileo1996WorldShift28s" component={DC01_2D_06_Galileo1996WorldShift28s} durationInFrames={672} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-07-IronSnowDynamo22s" component={DC01_2D_07_IronSnowDynamo22s} durationInFrames={528} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-08-AuroraRocking26s" component={DC01_2D_08_AuroraRocking26s} durationInFrames={624} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-09-OceanVolumeBars22s" component={DC01_2D_09_OceanVolumeBars22s} durationInFrames={528} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-10-SinkingIcePhase24s" component={DC01_2D_10_SinkingIcePhase24s} durationInFrames={576} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-11-ClubSandwichCutaway26s" component={DC01_2D_11_ClubSandwichCutaway26s} durationInFrames={624} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-12-JuiceMissionTimeline24s" component={DC01_2D_12_JuiceMissionTimeline24s} durationInFrames={576} fps={24} width={1920} height={1080} />
  </>
);
