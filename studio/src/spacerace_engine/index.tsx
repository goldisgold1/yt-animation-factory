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
  </>
);

registerRoot(SpaceRaceRoot);
