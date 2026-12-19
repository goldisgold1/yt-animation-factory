import React from 'react';
import { Composition } from 'remotion';
import { MT2D_PlutoKuiper } from './match_tests/MT2D_PlutoKuiper';
import { MT3D_JupiterReveal } from './match_tests/MT3D_JupiterReveal';
import { MTArch_ArtemisPress } from './match_tests/MTArch_ArtemisPress';
import { DC02_MercuryHero, DC02_HERO_DEFAULTS } from './episodes/dc02_mercury/DC02_MercuryHero';
import { DC02_Pilot, DC02_PILOT_FPS, DC02_PILOT_FRAMES } from './episodes/dc02_mercury/DC02_Pilot';
import { DC_Episode, DC_EPISODE_DEFAULTS, EPISODE_FPS, dcEpisodeMetadata } from './shots/Episode';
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
  DC01_2D_01_PlanetScale,
  DC01_2D_02_DensityGauge,
  DC01_2D_03_LaplaceOrbit,
  DC01_2D_04_TerrainMosaic,
  DC01_2D_05A_FurrowBullseye,
  DC01_2D_05B_ImpactorScale,
  DC01_2D_05C_Archive1979_1996,
  DC01_2D_06A_Nature1996Paper,
  DC01_2D_06B_PlasmaWaveLive,
  DC01_2D_07A_IronSnowCore,
  DC01_2D_07B_PolarAuroraMechanism,
  DC01_2D_08A_Aurora6DegModel,
  DC01_2D_08B_Aurora2DegBrake,
  DC01_2D_08C_OceanDepth100km,
  DC01_2D_09_OceanVolumeBars,
  DC01_2D_10A_Pressure15kAtm,
  DC01_2D_10B_SinkingIceTank,
  DC01_2D_10C_Vance2014Paper,
  DC01_2D_11A_SaltBrineFlip,
  DC01_2D_11B_ClubSandwichCutaway,
  DC01_2D_11C_JiramSaltsHighlight,
  DC01_2D_12_JuiceScoreboard,
} from './episodes/dc01_ganymede/DC01_Ganymede2D';
import { DC01_WORD_CUES } from './episodes/dc01_ganymede/dc01WordCues';

const f24 = (id: keyof typeof DC01_WORD_CUES) => Math.round(DC01_WORD_CUES[id].render_s * 24);

export const SpaceRaceRoot: React.FC = () => (
  <>
    <Composition id="MT2D-PlutoKuiper" component={MT2D_PlutoKuiper} durationInFrames={192} fps={24} width={1920} height={1080} />
    <Composition id="MT3D-JupiterReveal" component={MT3D_JupiterReveal} durationInFrames={192} fps={24} width={1920} height={1080} />
    <Composition id="MTArch-ArtemisPress" component={MTArch_ArtemisPress} durationInFrames={360} fps={24} width={1920} height={1080} />
    <Composition id="DC02-MercuryHero" component={DC02_MercuryHero} durationInFrames={1} fps={24} width={1280} height={720} defaultProps={DC02_HERO_DEFAULTS} />
    <Composition id="DC02-Pilot" component={DC02_Pilot} durationInFrames={DC02_PILOT_FRAMES} fps={DC02_PILOT_FPS} width={1920} height={1080} />
    {/* Any episode from a shot list: --props=props/<episode>.shots.json (see SHOT-LIST-FORMAT.md) */}
    <Composition id="DC-Episode" component={DC_Episode} durationInFrames={72} fps={EPISODE_FPS} width={1920} height={1080}
      defaultProps={DC_EPISODE_DEFAULTS} calculateMetadata={dcEpisodeMetadata} />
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
    {/* Episode #1 (DC-01 v5 Step-5 V2D Engine: 22 Crisp <=17.5s Word-Synced Compositions) */}
    <Composition id="DC01-2D-01-PlanetScale" component={DC01_2D_01_PlanetScale} durationInFrames={f24('DC01-2D-01-PlanetScale')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-02-DensityGauge" component={DC01_2D_02_DensityGauge} durationInFrames={f24('DC01-2D-02-DensityGauge')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-03-LaplaceOrbit" component={DC01_2D_03_LaplaceOrbit} durationInFrames={f24('DC01-2D-03-LaplaceOrbit')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-04-TerrainMosaic" component={DC01_2D_04_TerrainMosaic} durationInFrames={f24('DC01-2D-04-TerrainMosaic')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-05A-FurrowBullseye" component={DC01_2D_05A_FurrowBullseye} durationInFrames={f24('DC01-2D-05A-FurrowBullseye')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-05B-ImpactorScale" component={DC01_2D_05B_ImpactorScale} durationInFrames={f24('DC01-2D-05B-ImpactorScale')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-05C-Archive1979-1996" component={DC01_2D_05C_Archive1979_1996} durationInFrames={f24('DC01-2D-05C-Archive1979-1996')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-06A-Nature1996Paper" component={DC01_2D_06A_Nature1996Paper} durationInFrames={f24('DC01-2D-06A-Nature1996Paper')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-06B-PlasmaWaveLive" component={DC01_2D_06B_PlasmaWaveLive} durationInFrames={f24('DC01-2D-06B-PlasmaWaveLive')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-07A-IronSnowCore" component={DC01_2D_07A_IronSnowCore} durationInFrames={f24('DC01-2D-07A-IronSnowCore')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-07B-PolarAuroraMechanism" component={DC01_2D_07B_PolarAuroraMechanism} durationInFrames={f24('DC01-2D-07B-PolarAuroraMechanism')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-08A-Aurora6DegModel" component={DC01_2D_08A_Aurora6DegModel} durationInFrames={f24('DC01-2D-08A-Aurora6DegModel')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-08B-Aurora2DegBrake" component={DC01_2D_08B_Aurora2DegBrake} durationInFrames={f24('DC01-2D-08B-Aurora2DegBrake')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-08C-OceanDepth100km" component={DC01_2D_08C_OceanDepth100km} durationInFrames={f24('DC01-2D-08C-OceanDepth100km')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-09-OceanVolumeBars" component={DC01_2D_09_OceanVolumeBars} durationInFrames={f24('DC01-2D-09-OceanVolumeBars')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-10A-Pressure15kAtm" component={DC01_2D_10A_Pressure15kAtm} durationInFrames={f24('DC01-2D-10A-Pressure15kAtm')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-10B-SinkingIceTank" component={DC01_2D_10B_SinkingIceTank} durationInFrames={f24('DC01-2D-10B-SinkingIceTank')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-10C-Vance2014Paper" component={DC01_2D_10C_Vance2014Paper} durationInFrames={f24('DC01-2D-10C-Vance2014Paper')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-11A-SaltBrineFlip" component={DC01_2D_11A_SaltBrineFlip} durationInFrames={f24('DC01-2D-11A-SaltBrineFlip')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-11B-ClubSandwichCutaway" component={DC01_2D_11B_ClubSandwichCutaway} durationInFrames={f24('DC01-2D-11B-ClubSandwichCutaway')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-11C-JiramSaltsHighlight" component={DC01_2D_11C_JiramSaltsHighlight} durationInFrames={f24('DC01-2D-11C-JiramSaltsHighlight')} fps={24} width={1920} height={1080} />
    <Composition id="DC01-2D-12-JuiceScoreboard" component={DC01_2D_12_JuiceScoreboard} durationInFrames={f24('DC01-2D-12-JuiceScoreboard')} fps={24} width={1920} height={1080} />
  </>
);
