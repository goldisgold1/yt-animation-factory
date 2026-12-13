import React from 'react';
import { Composition, registerRoot } from 'remotion';
import { SpaceRaceCleanSlate30s } from './SpaceRaceCleanSlate30s';
import { EditorialGallery10 } from './editorial/EditorialGallery10';
import {
  V2_SA_SolarDistanceFreeze,
  V2_SA_JunoThermalScan,
  V2_SA_GalileoMagnetometer,
  V2_SA_EuropaOceanCutaway,
  V2_SB_EuropaVsEarthWater,
  V2_SB_VintagePioneerRadar,
  V2_SB_VolatileSpectra,
  V2_SB_FiveAgencyScramble,
  V2_SC_LunarLanderScale,
  V2_SC_FiveNationScoreboard,
} from './editorial/ProofSlicesV2';
import {
  V3_SA_Distance,
  V3_SA_JunoIR,
  V3_SA_GalileoEuropa,
  V3_SA_TidalFlex,
  V3_SB_WaterScale,
  V3_SB_VintagePioneer,
  V3_SB_Spectra,
  V3_SB_GlobalTrack,
  V3_SC_LunarSouthPole,
  V3_SC_LunarScale,
} from './editorial/ProofSlicesV3Cinema';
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
    <Composition id="V2-SA-SolarDistanceFreeze" component={V2_SA_SolarDistanceFreeze} durationInFrames={120} fps={24} width={1920} height={1080} />
    <Composition id="V2-SA-JunoThermalScan" component={V2_SA_JunoThermalScan} durationInFrames={168} fps={24} width={1920} height={1080} />
    <Composition id="V2-SA-GalileoMagnetometer" component={V2_SA_GalileoMagnetometer} durationInFrames={156} fps={24} width={1920} height={1080} />
    <Composition id="V2-SA-EuropaOceanCutaway" component={V2_SA_EuropaOceanCutaway} durationInFrames={120} fps={24} width={1920} height={1080} />
    <Composition id="V2-SB-EuropaVsEarthWater" component={V2_SB_EuropaVsEarthWater} durationInFrames={120} fps={24} width={1920} height={1080} />
    <Composition id="V2-SB-VintagePioneerRadar" component={V2_SB_VintagePioneerRadar} durationInFrames={132} fps={24} width={1920} height={1080} />
    <Composition id="V2-SB-VolatileSpectra" component={V2_SB_VolatileSpectra} durationInFrames={120} fps={24} width={1920} height={1080} />
    <Composition id="V2-SB-FiveAgencyScramble" component={V2_SB_FiveAgencyScramble} durationInFrames={120} fps={24} width={1920} height={1080} />
    <Composition id="V2-SC-LunarLanderScale" component={V2_SC_LunarLanderScale} durationInFrames={120} fps={24} width={1920} height={1080} />
    <Composition id="V2-SC-FiveNationScoreboard" component={V2_SC_FiveNationScoreboard} durationInFrames={108} fps={24} width={1920} height={1080} />
    <Composition id="V3-SA-Distance" component={V3_SA_Distance} durationInFrames={108} fps={24} width={1920} height={1080} />
    <Composition id="V3-SA-JunoIR" component={V3_SA_JunoIR} durationInFrames={120} fps={24} width={1920} height={1080} />
    <Composition id="V3-SA-GalileoEuropa" component={V3_SA_GalileoEuropa} durationInFrames={156} fps={24} width={1920} height={1080} />
    <Composition id="V3-SA-TidalFlex" component={V3_SA_TidalFlex} durationInFrames={108} fps={24} width={1920} height={1080} />
    <Composition id="V3-SB-WaterScale" component={V3_SB_WaterScale} durationInFrames={150} fps={24} width={1920} height={1080} />
    <Composition id="V3-SB-VintagePioneer" component={V3_SB_VintagePioneer} durationInFrames={120} fps={24} width={1920} height={1080} />
    <Composition id="V3-SB-Spectra" component={V3_SB_Spectra} durationInFrames={108} fps={24} width={1920} height={1080} />
    <Composition id="V3-SB-GlobalTrack" component={V3_SB_GlobalTrack} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="V3-SC-LunarSouthPole" component={V3_SC_LunarSouthPole} durationInFrames={96} fps={24} width={1920} height={1080} />
    <Composition id="V3-SC-LunarScale" component={V3_SC_LunarScale} durationInFrames={96} fps={24} width={1920} height={1080} />
  </>
);

registerRoot(SpaceRaceRoot);
