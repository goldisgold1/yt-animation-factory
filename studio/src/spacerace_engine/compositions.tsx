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
  DC01_3D_GanymedeTerminator12s,
  DC01_3D_GanymedeMagnetosphere14s,
  DC01_3D_GanymedeAuroraClose12s,
  DC01_3D_JuiceGanymedeOrbit12s,
} from './episodes/dc01_ganymede/DC01_Ganymede3D';
import {
  DC01_2D_PlanetScale18s,
  DC01_2D_LaplaceResonance18s,
  DC01_2D_GalileoRegioMap16s,
  DC01_2D_Galileo1996WorldShift22s,
  DC01_2D_AuroraRocking18s,
  DC01_2D_OceanVolumeBars15s,
  DC01_2D_ClubSandwichCutaway22s,
  DC01_2D_JuiceScoreboard16s,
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
    {/* Episode #1 (DC-01: Ganymede) Modular 3D & 2D Compositions */}
    <Composition id="DC01-3D-GanymedeTerminator12s" component={DC01_3D_GanymedeTerminator12s} durationInFrames={288} fps={24} width={1920} height={1080} />
    <Composition id="DC01-3D-GanymedeMagnetosphere14s" component={DC01_3D_GanymedeMagnetosphere14s} durationInFrames={336} fps={24} width={1920} height={1080} />
    <Composition id="DC01-3D-GanymedeAuroraClose12s" component={DC01_3D_GanymedeAuroraClose12s} durationInFrames={288} fps={24} width={1920} height={1080} />
    <Composition id="DC01-3D-JuiceGanymedeOrbit12s" component={DC01_3D_JuiceGanymedeOrbit12s} durationInFrames={288} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-PlanetScale18s" component={DC01_2D_PlanetScale18s} durationInFrames={432} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-LaplaceResonance18s" component={DC01_2D_LaplaceResonance18s} durationInFrames={432} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-GalileoRegioMap16s" component={DC01_2D_GalileoRegioMap16s} durationInFrames={384} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-Galileo1996WorldShift22s" component={DC01_2D_Galileo1996WorldShift22s} durationInFrames={528} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-AuroraRocking18s" component={DC01_2D_AuroraRocking18s} durationInFrames={432} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-OceanVolumeBars15s" component={DC01_2D_OceanVolumeBars15s} durationInFrames={360} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-ClubSandwichCutaway22s" component={DC01_2D_ClubSandwichCutaway22s} durationInFrames={528} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-JuiceScoreboard16s" component={DC01_2D_JuiceScoreboard16s} durationInFrames={384} fps={24} width={1920} height={1080} />
  </>
);
