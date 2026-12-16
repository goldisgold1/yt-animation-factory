// Sentence-locked Step-5 V2D timing table for DC-01 v7 (Ganymede) - ALL 22 scenes <= 17.50s, 0 back-to-back 2D!
// Progress p is ALWAYS computed against dur_s * 24 (NEVER against render_s tail buffer).

export const NASA_PLASMA_ENV_120: readonly number[] = [
  0.263, 0.274, 0.208, 0.223, 0.224, 0.26, 0.219, 0.223, 0.307, 0.299, 0.206, 0.149,
  0.188, 0.176, 0.178, 0.178, 0.173, 0.221, 0.242, 0.275, 0.229, 0.221, 0.24, 0.316,
  0.277, 0.283, 0.2, 0.321, 0.26, 0.328, 0.267, 0.262, 0.28, 0.323, 0.327, 0.3,
  0.304, 0.281, 0.34, 0.281, 0.375, 0.246, 0.26, 0.341, 0.353, 0.461, 0.332, 0.346,
  0.286, 0.301, 0.359, 0.333, 0.351, 0.365, 0.385, 0.379, 0.35, 0.346, 0.47, 0.421,
  0.379, 0.336, 0.396, 0.463, 0.388, 0.439, 0.501, 0.565, 0.357, 0.377, 0.533, 0.471,
  0.309, 0.265, 0.308, 0.423, 0.536, 0.833, 0.589, 1.0, 0.854, 0.347, 0.237, 0.445,
  0.57, 0.379, 0.48, 0.499, 0.78, 0.277, 0.305, 0.49, 0.666, 0.474, 0.394, 0.92,
  0.612, 0.585, 0.267, 0.502, 0.451, 0.505, 0.469, 0.756, 0.4, 0.678, 0.487, 0.512,
  0.522, 0.414, 0.413, 0.433, 0.626, 0.404, 0.256, 0.376, 0.43, 0.561, 0.39, 0.364,
];

export const DC01_WORD_CUES = {
  'DC01-2D-01-PlanetScale': { start_s: 75.42, dur_s: 10.91, render_s: 13.1 },
  'DC01-2D-02-DensityGauge': { start_s: 94.44, dur_s: 5.98, render_s: 8.2 },
  'DC01-2D-03-LaplaceOrbit': { start_s: 109.59, dur_s: 17.28, render_s: 19.5 },
  'DC01-2D-04-TerrainMosaic': { start_s: 174.89, dur_s: 15.58, render_s: 17.8 },
  'DC01-2D-05A-FurrowBullseye': { start_s: 214.85, dur_s: 13.09, render_s: 15.3 },
  'DC01-2D-05B-ImpactorScale': { start_s: 234.51, dur_s: 14.98, render_s: 17.2 },
  'DC01-2D-05C-Archive1979-1996': { start_s: 265.63, dur_s: 14.74, render_s: 16.9 },
  'DC01-2D-06A-Nature1996Paper': { start_s: 324.19, dur_s: 14.53, render_s: 16.7 },
  'DC01-2D-06B-PlasmaWaveLive': { start_s: 346.81, dur_s: 12.09, render_s: 14.3 },
  'DC01-2D-07A-IronSnowCore': { start_s: 385.55, dur_s: 14.24, render_s: 16.4 },
  'DC01-2D-07B-PolarAuroraMechanism': { start_s: 410.81, dur_s: 11.01, render_s: 13.2 },
  'DC01-2D-08A-Aurora6DegModel': { start_s: 445.15, dur_s: 14.07, render_s: 16.3 },
  'DC01-2D-08B-Aurora2DegBrake': { start_s: 472.24, dur_s: 17.15, render_s: 19.3 },
  'DC01-2D-08C-OceanDepth100km': { start_s: 503.94, dur_s: 13.00, render_s: 15.2 },
  'DC01-2D-09-OceanVolumeBars': { start_s: 525.89, dur_s: 14.85, render_s: 17.1 },
  'DC01-2D-10A-Pressure15kAtm': { start_s: 554.08, dur_s: 16.40, render_s: 18.6 },
  'DC01-2D-10B-SinkingIceTank': { start_s: 575.51, dur_s: 10.93, render_s: 13.1 },
  'DC01-2D-10C-Vance2014Paper': { start_s: 596.45, dur_s: 13.97, render_s: 16.2 },
  'DC01-2D-11A-SaltBrineFlip': { start_s: 614.85, dur_s: 13.07, render_s: 15.3 },
  'DC01-2D-11B-ClubSandwichCutaway': { start_s: 643.23, dur_s: 16.65, render_s: 18.8 },
  'DC01-2D-11C-JiramSaltsHighlight': { start_s: 693.21, dur_s: 16.21, render_s: 18.4 },
  'DC01-2D-12-JuiceScoreboard': { start_s: 763.23, dur_s: 16.37, render_s: 18.6 },
} as const;
