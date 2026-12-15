import React from 'react';
import {
  V2D01_OrbitalSystemScene,
  V2D02_LiveScaleRulerScene,
  V2D02B_DualGaugeCompareScene,
  V2D03_CutawayPiPScene,
  V2D04_TacticalMosaicScene,
  V2D05_StarryScoreboardScene,
  V2D06_FloatingPaperScene,
  V2D08_VintageArchiveScene,
} from '../../vector_explainer/EpisodePrimitives';
import { DC01_WORD_CUES, NASA_PLASMA_ENV_120 } from './dc01WordCues';

export const DC01_2D_01_PlanetScale: React.FC = () => (
  <V2D02_LiveScaleRulerScene
    activeDurS={DC01_WORD_CUES['DC01-2D-01-PlanetScale'].dur_s}
    title="DIAMETER COMPARISON"
    unitSuffix="KM"
    initialMaxVal={4400}
    finalMaxVal={6200}
    items={[
      { id: 'pluto', name: 'PLUTO', valueLabel: '2,377 KM', valueNum: 2377, x: 380, tex: 'spacerace_assets/textures/nasa_pluto_sputnik_t8.jpg', color: '#B4C0D8', enterP: 0.08 },
      { id: 'moon', name: "EARTH'S MOON", valueLabel: '3,475 KM', valueNum: 3475, x: 750, tex: 'spacerace_assets/textures/nasa_lroc_color_2k.jpg', color: '#D0D8E4', enterP: 0.28 },
      { id: 'mercury', name: 'MERCURY', valueLabel: '4,879 KM', valueNum: 4879, x: 1165, tex: 'spacerace_assets/textures/planet_t1_mercury.png', color: '#C0C5CE', enterP: 0.48 },
      { id: 'ganymede', name: 'GANYMEDE', valueLabel: '5,268 KM', valueNum: 5268, x: 1585, tex: 'spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg', color: '#FFB800', enterP: 0.64, isHero: true },
    ]}
    punchline="+389 KM WIDER THAN MERCURY"
    caliperP={0.76}
  />
);

export const DC01_2D_02_DensityGauge: React.FC = () => (
  <V2D02B_DualGaugeCompareScene
    activeDurS={DC01_WORD_CUES['DC01-2D-02-DensityGauge'].dur_s}
    title="THE DENSITY PARADOX"
    subtitle="8% WIDER DIAMETER  |  ONLY 45% OF MERCURY'S MASS"
    columns={[
      { id: 'merc', label: 'MERCURY', subLabel: 'DENSE IRON & SILICATE CORE', valueLabel: '5.43 G/CM3', fillRatio: 0.94, color: '#FF7A18', tex: 'spacerace_assets/textures/planet_t1_mercury.png', enterP: 0.05 },
      { id: 'gan', label: 'GANYMEDE', subLabel: 'NEARLY 50% WATER & ICE', valueLabel: '1.94 G/CM3', fillRatio: 0.42, color: '#18E0FF', tex: 'spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg', enterP: 0.34 },
    ]}
    calloutText="HOW DID A FROZEN WORLD KEEP AN ENGINE ALIVE FOR 4.5 BILLION YEARS?"
  />
);

export const DC01_2D_03_LaplaceOrbit: React.FC = () => (
  <V2D01_OrbitalSystemScene
    activeDurS={DC01_WORD_CUES['DC01-2D-03-LaplaceOrbit'].dur_s}
    title="1 : 2 : 4 LAPLACE RESONANCE"
    subtitle="CLOCKWORK GRAVITATIONAL LOCK AROUND JUPITER"
    centerName="JUPITER"
    centerTex="spacerace_assets/textures/planet_t1_jupiter.png"
    bodies={[
      { id: 'io', name: 'IO', ratioLabel: '4 LAPS', periodLabel: '1.769 EARTH DAYS', radiusPx: 155, speedMult: 4.0, dotR: 13, color: '#FFB800', enterP: 0.44 },
      { id: 'europa', name: 'EUROPA', ratioLabel: '2 LAPS', periodLabel: '3.551 EARTH DAYS', radiusPx: 255, speedMult: 2.0, dotR: 15, color: '#18E0FF', enterP: 0.25 },
      { id: 'ganymede', name: 'GANYMEDE', ratioLabel: '1 LAP', periodLabel: '7.155 EARTH DAYS', radiusPx: 365, speedMult: 1.0, dotR: 20, color: '#FFFFFF', enterP: 0.06 },
    ]}
    footnoteValue="1.07 MILLION KM"
    footnoteLabel="GANYMEDE ORBITAL RADIUS FROM JUPITER"
  />
);

export const DC01_2D_04_TerrainMosaic: React.FC = () => (
  <V2D04_TacticalMosaicScene
    activeDurS={DC01_WORD_CUES['DC01-2D-04-TerrainMosaic'].dur_s}
    mosaicImage="spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg"
    title="TWO WORLDS ON ONE CRUST"
    counterBig="35% / 65%"
    counterIdx="CRUST"
    counterSub="DARK CLAY VS GROOVED ICE"
    ringCx={760}
    ringCy={540}
    ringR={230}
    primaryCallout={{ title: 'GALILEO REGIO (35%)', sub: '4-BILLION-YEAR DARK CRATERED CLAY', x: 1030, y: 390 }}
    secondaryCallout={{ title: 'URUK SULCUS (65%)', sub: '700M BRIGHT TECTONIC ICE RIDGES', x: 1030, y: 740 }}
    credit="Mosaic: NASA / JPL-Caltech / USGS Astrogeology"
  />
);

export const DC01_2D_05A_FurrowBullseye: React.FC = () => (
  <V2D04_TacticalMosaicScene
    activeDurS={DC01_WORD_CUES['DC01-2D-05A-FurrowBullseye'].dur_s}
    mosaicImage="spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg"
    title="HIRATA ET AL. (2020)"
    counterBig="7,800 KM"
    counterIdx="SCAR"
    counterSub="CONCENTRIC FURROW BULLSEYE"
    ringCx={880}
    ringCy={565}
    ringR={140}
    concentricRings={[125, 225, 330, 440]}
    primaryCallout={{ title: 'CURVED SURFACE FURROWS', sub: 'TRACED ACROSS OPPOSITE HEMISPHERES', x: 1360, y: 390 }}
    secondaryCallout={{ title: 'SINGLE IMPACT BULLSEYE', sub: 'LARGEST SCAR IN THE SOLAR SYSTEM', x: 1360, y: 740 }}
    credit="Mosaic: NASA / Voyager & Galileo High-Res Global Map"
  />
);

export const DC01_2D_05B_ImpactorScale: React.FC = () => (
  <V2D02_LiveScaleRulerScene
    activeDurS={DC01_WORD_CUES['DC01-2D-05B-ImpactorScale'].dur_s}
    title="ASTEROID IMPACTOR SCALE"
    unitSuffix="KM"
    initialMaxVal={120}
    finalMaxVal={360}
    items={[
      { id: 'chicx', name: 'CHICXULUB', valueLabel: '10 KM (DINOSAURS)', valueNum: 10, x: 560, color: '#9EB4D4', enterP: 0.08 },
      { id: 'gan_imp', name: 'GANYMEDE IMPACTOR', valueLabel: '300 KM WIDE (30X)', valueNum: 300, x: 1260, tex: 'spacerace_assets/textures/planet_t1_mercury.png', color: '#FF2A54', enterP: 0.36, isHero: true },
    ]}
    punchline="30X LARGER · 7,800 KM SCAR"
    caliperP={0.62}
  />
);

export const DC01_2D_05C_Archive1979_1996: React.FC = () => (
  <V2D08_VintageArchiveScene
    activeDurS={DC01_WORD_CUES['DC01-2D-05C-Archive1979-1996'].dur_s}
    title="THE GALILEO ERA ARCHIVE"
    eraRange="1979 - 1996"
    photoSrc="spacerace_assets/dc01_ganymede/pia00342_galileo_spacecraft.jpg"
    photoCaption="NASA / JPL GALILEO ORBITER ARCHIVE"
    milestones={[
      { yr: '1979', title: 'VOYAGER 1 & 2 FLYBYS', sub: 'First close images; scientists assumed a frozen geological museum' },
      { yr: '1989', title: 'GALILEO LAUNCH', sub: 'Six-year gravity-assist journey toward the Jovian system' },
      { yr: '1995', title: 'JUPITER ORBIT INSERTION', sub: 'First spacecraft to enter permanent orbit around Jupiter' },
      { yr: '1996', title: 'JUNE 27 G1 ENCOUNTER', sub: '835 km flyby magnetometer spikes at 750 nanoteslas', isKey: true },
    ]}
  />
);

export const DC01_2D_06A_Nature1996Paper: React.FC = () => (
  <V2D06_FloatingPaperScene
    activeDurS={DC01_WORD_CUES['DC01-2D-06A-Nature1996Paper'].dur_s}
    journalHeader="NATURE · VOL. 384 (PP. 535-541)"
    dateLabel="12 DECEMBER 1996"
    paperTitle="Discovery of Ganymede's Intrinsic Magnetosphere & Plasma Waves"
    authors="M. G. Kivelson et al. (UCLA) & D. A. Gurnett et al. (University of Iowa / NASA JPL)"
    leadBefore="During Galileo's June 27, 1996 G1 encounter at 835 km altitude, magnetometers recorded an "
    highlight1="intrinsic equatorial dipole of ~750 nanoteslas (3x Mercury's field)"
    midText=", while the Plasma Wave Subsystem captured "
    highlight2="intense magnetopause radio and plasma waves crashing across the shield"
    trailText=" inside Jupiter's magnetosphere."
    doiFooter="Primary Sources: Nature 384, 535-537 & 537-541 (1996) · Galileo Magnetometer & PWS Teams"
  />
);

export const DC01_2D_06B_PlasmaWaveLive: React.FC = () => (
  <V2D03_CutawayPiPScene
    activeDurS={DC01_WORD_CUES['DC01-2D-06B-PlasmaWaveLive'].dur_s}
    mode="plasma_wave"
    title="GANYMEDE'S MAGNETIC SHIELD"
    subtitle="SHIFTED INTO HUMAN HEARING  |  NASA / UNIV. OF IOWA PWS"
    pipImage="spacerace_assets/dc01_ganymede/pia00716_galileo_ganymede.jpg"
    pipCaption="NASA / JPL / DLR · GALILEO G1 FLYBY"
    iconLeft="PWS"
    iconRight="750 nT"
    iconLabel="MAGNETOPAUSE"
    plasmaEnv={NASA_PLASMA_ENV_120}
    callouts={[
      { title: 'BOW SHOCK CROSSING', sub: 'Charged Jovian plasma slams into Ganymede bubble', color: '#18E0FF', enterP: 0.08 },
      { title: 'WHISTLES & STATIC', sub: 'Real electromagnetic waves recorded at 835 km', color: '#FFB800', enterP: 0.42 },
      { title: 'PLANETARY ENGINE', sub: 'No other moon in the solar system produces this', color: '#FFFFFF', enterP: 0.68 },
    ]}
  />
);

export const DC01_2D_07A_IronSnowCore: React.FC = () => (
  <V2D03_CutawayPiPScene
    activeDurS={DC01_WORD_CUES['DC01-2D-07A-IronSnowCore'].dur_s}
    mode="iron_snow"
    title="THE IRON-SNOW DYNAMO"
    subtitle="700 KM LIQUID IRON & IRON-SULFIDE CORE"
    pipImage="spacerace_assets/dc01_ganymede/pia00716_galileo_ganymede.jpg"
    pipCaption="GALILEO GRAVITY TRACKING · DIFFERENTIATED SHELLS"
    iconLeft="Fe"
    iconRight="750 nT"
    iconLabel="CORE DYNAMO"
    callouts={[
      { title: '700 KM METALLIC CORE', sub: 'Liquid iron and iron-sulfide churning deep underground', color: '#FFB800', enterP: 0.08 },
      { title: 'FALLING IRON SNOW', sub: 'Crystals form near cooler top and sink downward', color: '#FFFFFF', enterP: 0.36 },
      { title: 'ACTIVE MAGNETIC SHIELD', sub: 'Convection drives a permanent planetary dipole', color: '#18E0FF', enterP: 0.64 },
    ]}
  />
);

export const DC01_2D_07B_PolarAuroraMechanism: React.FC = () => (
  <V2D03_CutawayPiPScene
    activeDurS={DC01_WORD_CUES['DC01-2D-07B-PolarAuroraMechanism'].dur_s}
    mode="aurora_rock"
    auroraDeg={4.0}
    title="ULTRAVIOLET POLAR AURORAS"
    subtitle="JUPITER RADIATION BELTS COLLIDING WITH THIN OXYGEN GAS"
    pipImage="spacerace_assets/hubble_jupiter_nasa.jpg"
    pipCaption="NASA / ESA · HUBBLE SPACE TELESCOPE"
    iconLeft="O2"
    iconRight="UV"
    iconLabel="POLAR BELTS"
    callouts={[
      { title: 'NORTH & SOUTH POLES', sub: 'Intrinsic field funnels charged Jovian particles', color: '#18E0FF', enterP: 0.08 },
      { title: 'TWO GLOWING BELTS', sub: 'Faint ultraviolet auroral ovals circle both poles', color: '#FFB800', enterP: 0.38 },
      { title: 'SEEING THROUGH ICE', sub: 'The key to probing 150 km beneath solid crust', color: '#FFFFFF', enterP: 0.66 },
    ]}
  />
);

export const DC01_2D_08A_Aurora6DegModel: React.FC = () => (
  <V2D03_CutawayPiPScene
    activeDurS={DC01_WORD_CUES['DC01-2D-08A-Aurora6DegModel'].dur_s}
    mode="aurora_rock"
    auroraDeg={6.0}
    title="SOLID ICE PREDICTION: 6.0 DEG"
    subtitle="JUPITER'S 10-HOUR TILTED MAGNETIC LIGHTHOUSE SWEEP"
    pipImage="spacerace_assets/hubble_jupiter_nasa.jpg"
    pipCaption="SAUR ET AL. (2015) · UNIVERSITY OF COLOGNE"
    iconLeft="10 H"
    iconRight="6.0°"
    iconLabel="SOLID MODEL"
    callouts={[
      { title: '10-DEGREE FIELD TILT', sub: 'Jupiter sweeps magnetic field across Ganymede every 10h', color: '#FFB800', enterP: 0.08 },
      { title: '6.0 DEGREE ROCKING', sub: 'Expected north-south auroral swing if frozen solid', color: '#FF2A54', enterP: 0.38 },
      { title: 'NO CONDUCTIVE BRAKE', sub: 'Solid rock and ice cannot push back against Jupiter', color: '#FFFFFF', enterP: 0.66 },
    ]}
  />
);

export const DC01_2D_08B_Aurora2DegBrake: React.FC = () => (
  <V2D03_CutawayPiPScene
    activeDurS={DC01_WORD_CUES['DC01-2D-08B-Aurora2DegBrake'].dur_s}
    mode="aurora_rock"
    auroraDeg={2.0}
    title="HUBBLE MEASURED: ONLY 2.0 DEG"
    subtitle="BURIED SALTWATER CURRENTS BRAKING JUPITER'S FIELD"
    pipImage="spacerace_assets/dc01_ganymede/pia25015_junocam_close.jpg"
    pipCaption="7-HOUR HUBBLE STIS UV TRACKING (SAUR 2015)"
    iconLeft="6.0°"
    iconRight="2.0°"
    iconLabel="OCEAN BRAKE"
    callouts={[
      { title: 'AURORAS BARELY BUDGED', sub: 'Hubble tracked just 2 degrees of auroral rocking', color: '#18E0FF', enterP: 0.08 },
      { title: 'INDUCED COUNTER-FIELD', sub: 'Salty liquid ocean generates opposing electric currents', color: '#FFB800', enterP: 0.38 },
      { title: 'HIDDEN GLOBAL SEA', sub: 'Only mechanism matching Hubble ultraviolet data', color: '#FFFFFF', enterP: 0.66 },
    ]}
  />
);

export const DC01_2D_08C_OceanDepth100km: React.FC = () => (
  <V2D02_LiveScaleRulerScene
    activeDurS={DC01_WORD_CUES['DC01-2D-08C-OceanDepth100km'].dur_s}
    title="OCEAN DEPTH COMPARISON"
    unitSuffix="KM"
    initialMaxVal={45}
    finalMaxVal={120}
    items={[
      { id: 'mariana', name: 'MARIANA TRENCH', valueLabel: '11 KM DEEP', valueNum: 11, x: 580, color: '#9EB4D4', enterP: 0.10 },
      { id: 'gan_sea', name: 'GANYMEDE OCEAN', valueLabel: '100 KM DEEP', valueNum: 100, x: 1240, color: '#18E0FF', enterP: 0.38, isHero: true },
    ]}
    punchline="10X DEEPER · UNDER 150 KM ICE"
    caliperP={0.64}
  />
);

export const DC01_2D_09_OceanVolumeBars: React.FC = () => (
  <V2D02B_DualGaugeCompareScene
    activeDurS={DC01_WORD_CUES['DC01-2D-09-OceanVolumeBars'].dur_s}
    title="LIQUID WATER VOLUME"
    subtitle="ONE MOON HOLDS MORE WATER THAN ALL OF EARTH COMBINED"
    columns={[
      { id: 'earth', label: 'ALL EARTH OCEANS', subLabel: 'OCEANS, LAKES & RIVERS', valueLabel: '1.33B KM3', fillRatio: 0.22, color: '#9EB4D4', tex: 'spacerace_assets/textures/planet_t1_earth.png', enterP: 0.06 },
      { id: 'europa', label: 'EUROPA (EST.)', subLabel: 'SHALLOW GLOBAL SEA', valueLabel: '2.60B KM3', fillRatio: 0.42, color: '#18E0FF', tex: 'spacerace_assets/nasa_galileo_europa_hires.jpg', enterP: 0.32 },
      { id: 'ganymede', label: 'GANYMEDE', subLabel: 'INTERNAL HYDROSPHERE', valueLabel: '6B - 15B KM3', fillRatio: 0.94, color: '#FFB800', tex: 'spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg', enterP: 0.56 },
    ]}
    calloutText="UP TO 10X EARTH'S TOTAL LIQUID WATER SEALED INSIDE ONE MOON"
  />
);

export const DC01_2D_10A_Pressure15kAtm: React.FC = () => (
  <V2D02B_DualGaugeCompareScene
    activeDurS={DC01_WORD_CUES['DC01-2D-10A-Pressure15kAtm'].dur_s}
    title="CRUSHING SEAFLOOR PRESSURE"
    subtitle="WHERE WATER BREAKS EVERYDAY EARTH PHYSICS"
    columns={[
      { id: 'earth_atm', label: 'EARTH SEA LEVEL', subLabel: 'NORMAL ATMOSPHERE', valueLabel: '1 ATM', fillRatio: 0.08, color: '#9EB4D4', enterP: 0.08 },
      { id: 'gan_gpa', label: 'GANYMEDE FLOOR', subLabel: '1.5 GIGAPASCALS', valueLabel: '15,000 ATM', fillRatio: 0.95, color: '#FF2A54', enterP: 0.34 },
    ]}
    calloutText="ABOVE 200 MPa, WATER COLLAPSES INTO EXOTIC HIGH-PRESSURE ICE"
  />
);

export const DC01_2D_10B_SinkingIceTank: React.FC = () => (
  <V2D03_CutawayPiPScene
    activeDurS={DC01_WORD_CUES['DC01-2D-10B-SinkingIceTank'].dur_s}
    mode="sinking_ice"
    title="ICE THAT SINKS LIKE STONE"
    subtitle="EXOTIC CRYSTAL PHASES ABOVE 200 MEGAPASCALS"
    pipImage="spacerace_assets/dc01_ganymede/pia25015_junocam_close.jpg"
    pipCaption="HIGH-PRESSURE WATER PHASE PHYSICS"
    iconLeft=">200"
    iconRight="ICE VI"
    iconLabel="SINKING ICE"
    callouts={[
      { title: 'ICE I FLOATS (0.92)', sub: 'Open hexagonal lattice stays lighter than water', color: '#FFFFFF', enterP: 0.06 },
      { title: 'ICE III, V & VI (1.31)', sub: 'Crushing pressure collapses molecules tightly', color: '#FF2A54', enterP: 0.36 },
      { title: 'SEALS THE SEAFLOOR?', sub: 'Heavier crystals sink straight toward the mantle', color: '#FFB800', enterP: 0.66 },
    ]}
  />
);

export const DC01_2D_10C_Vance2014Paper: React.FC = () => (
  <V2D06_FloatingPaperScene
    activeDurS={DC01_WORD_CUES['DC01-2D-10C-Vance2014Paper'].dur_s}
    journalHeader="PLANETARY & SPACE SCIENCE · VOL. 96"
    dateLabel="JUNE 2014"
    paperTitle="Ganymede's Internal Structure Including Thermodynamics of Salty Oceans"
    authors="S. Vance, M. Bouffard, M. Choukroun, C. Sotin (NASA Jet Propulsion Laboratory)"
    leadBefore="Adding realistic concentrations of "
    highlight1="dissolved magnesium sulfate (MgSO4) salt"
    midText=" increases ocean density and lowers freezing points so "
    highlight2="dense brine sinks downward while Ice III floats upward"
    trailText=", placing warm liquid water directly on silicate rock."
    doiFooter="DOI: 10.1016/j.pss.2014.03.011 · NASA Jet Propulsion Laboratory, Caltech"
  />
);

export const DC01_2D_11A_SaltBrineFlip: React.FC = () => (
  <V2D03_CutawayPiPScene
    activeDurS={DC01_WORD_CUES['DC01-2D-11A-SaltBrineFlip'].dur_s}
    mode="brine_convection"
    title="SALT FLIPS THE PHYSICS"
    subtitle="DENSE MAGNESIUM SULFATE BRINE SINKS BELOW ICE III"
    pipImage="spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg"
    pipCaption="VANCE ET AL. (2014) · NASA JPL MODEL"
    iconLeft="MgSO4"
    iconRight="FLIP"
    iconLabel="BUOYANCY"
    callouts={[
      { title: 'FRESHER ICE III RISES', sub: 'Newly frozen crystals reject salt and float upward', color: '#18E0FF', enterP: 0.08 },
      { title: 'HEAVY BRINE SINKS', sub: 'Salt-rich liquid plunges down toward the hot rock', color: '#FFB800', enterP: 0.38 },
      { title: 'STACKED CONVECTION', sub: 'Breaks the sterile frozen-floor barrier completely', color: '#FFFFFF', enterP: 0.66 },
    ]}
  />
);

export const DC01_2D_11B_ClubSandwichCutaway: React.FC = () => (
  <V2D03_CutawayPiPScene
    activeDurS={DC01_WORD_CUES['DC01-2D-11B-ClubSandwichCutaway'].dur_s}
    mode="club_sandwich"
    title='THE "CLUB SANDWICH" INTERIOR'
    subtitle="3 TO 4 STACKED LIQUID OCEANS SEPARATED BY EXOTIC ICE"
    pipImage="spacerace_assets/dc01_ganymede/pia25015_junocam_close.jpg"
    pipCaption="NASA / JPL-CALTECH · JUNOCAM PJ34"
    iconLeft="H2O"
    iconRight="ROCK"
    iconLabel="HABITABLE"
    callouts={[
      { title: 'STACKED LIQUID SEAS', sub: 'Multiple global oceans layered between exotic ice sheets', color: '#18E0FF', enterP: 0.08 },
      { title: 'WARM BOTTOM SEA', sub: 'Deepest brine sits directly on bare silicate rock', color: '#FFB800', enterP: 0.42 },
      { title: '4 HABITABILITY PILLARS', sub: 'Water, geothermal heat, bare rock & magnetic shield', color: '#FFFFFF', enterP: 0.72 },
    ]}
  />
);

export const DC01_2D_11C_JiramSaltsHighlight: React.FC = () => (
  <V2D04_TacticalMosaicScene
    activeDurS={DC01_WORD_CUES['DC01-2D-11C-JiramSaltsHighlight'].dur_s}
    mosaicImage="spacerace_assets/dc01_ganymede/pia25015_junocam_close.jpg"
    title="JIRAM SURFACE CHEMISTRY"
    counterBig="TOSI 2023"
    counterIdx="JIRAM"
    counterSub="HYDRATED SALTS & ORGANICS"
    ringCx={880}
    ringCy={545}
    ringR={255}
    primaryCallout={{ title: 'NaCl & NH4Cl SALTS', sub: 'SHIELDED EQUATORIAL MAGNETIC ZONE', x: 1200, y: 390 }}
    secondaryCallout={{ title: 'FROZEN BRINE REMNANTS', sub: 'PUSHED UP FROM SUBSURFACE OCEAN', x: 1200, y: 740 }}
    credit="Image: NASA / JPL-Caltech / SwRI / MSSS (JunoCam PJ34)"
  />
);

export const DC01_2D_12_JuiceScoreboard: React.FC = () => (
  <V2D05_StarryScoreboardScene
    activeDurS={DC01_WORD_CUES['DC01-2D-12-JuiceScoreboard'].dur_s}
    title="GANYMEDE EXPLORATION RECORD"
    rows={[
      { year: '1979', agency: 'NASA', mission: 'VOYAGER 1 & 2', detail: 'High-speed flyby imaging of grooved terrain', status: 'done', enterP: 0.04 },
      { year: '1996', agency: 'NASA', mission: 'GALILEO (G1)', detail: '835 km flyby · 750 nT magnetosphere & plasma audio', status: 'done', enterP: 0.14 },
      { year: '2021', agency: 'NASA', mission: 'JUNO (PJ34)', detail: '1,038 km flyby · JIRAM salts & Hubble water vapor', status: 'done', enterP: 0.24 },
      { year: '2023', agency: 'ESA', mission: 'JUICE LAUNCH', detail: '6,000 kg orbiter · arrives at Jupiter July 2031', status: 'done', enterP: 0.34 },
      { year: '2034', agency: 'ESA', mission: 'PERMANENT ORBIT', detail: 'First moon orbiter in history (500 km down to 200 km)', status: 'active', enterP: 0.44 },
    ]}
  />
);
