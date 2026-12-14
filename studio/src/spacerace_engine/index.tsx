import React from 'react';
import { Composition, registerRoot } from 'remotion';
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

const SpaceRaceRoot: React.FC = () => (
  <>
    <Composition id="Step4A-2D01-Still" component={Step4A_2D01_Still} durationInFrames={1} fps={24} width={1920} height={1080} />
    <Composition id="Step4B-2D01-Motion30s" component={Step4B_2D01_Motion30s} durationInFrames={720} fps={24} width={1920} height={1080} defaultProps={{ timing: DEFAULT_2D01_TIMING }} />
    <Composition id="Step4A-2D02-Still" component={Step4A_2D02_Still} durationInFrames={1} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D02C-Still" component={Step4A_2D02C_Still} durationInFrames={1} fps={24} width={1920} height={1080} />
    <Composition id="Step4B-2D02-Size18s" component={Step4B_2D02_Size18s} durationInFrames={444} fps={24} width={1920} height={1080} defaultProps={{ timing: DEFAULT_2D02_TIMING }} />
    <Composition id="Step4B-2D02-Physics4s" component={Step4B_2D02_Physics4s} durationInFrames={149} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D03-Still" component={Step4A_2D03_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D04-Still" component={Step4A_2D04_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D05-Still" component={Step4A_2D05_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D06-Still" component={Step4A_2D06_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D07-Still" component={Step4A_2D07_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="Step4A-2D08-Still" component={Step4A_2D08_Still} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="WholeChannel-Layer2-MotionReel36s" component={WholeChannel_Layer2_MotionReel36s} durationInFrames={1008} fps={24} width={1920} height={1080} defaultProps={{ theme: 'spacerace_benchmark' }} />
    <Composition id="DizzyCosmos-BrandSkin-Layer2-42s" component={WholeChannel_Layer2_MotionReel36s} durationInFrames={1008} fps={24} width={1920} height={1080} defaultProps={{ theme: 'dizzy_cosmos' }} />
  </>
);

registerRoot(SpaceRaceRoot);
