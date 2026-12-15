// Sentence-locked Step-5 V2D timing table for DC-01 (Ganymede) - ALL 22 scenes <= 17.50s, 0 back-to-back 2D!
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
  'DC01-2D-01-PlanetScale': { start_s: 72.51, dur_s: 10.65, render_s: 12.2 },
  'DC01-2D-02-DensityGauge': { start_s: 89.36, dur_s: 7.88, render_s: 9.5 },
  'DC01-2D-03-LaplaceOrbit': { start_s: 106.06, dur_s: 17.14, render_s: 18.8 },
  'DC01-2D-04-TerrainMosaic': { start_s: 168.94, dur_s: 14.90, render_s: 16.5 },
  'DC01-2D-05A-FurrowBullseye': { start_s: 207.05, dur_s: 12.07, render_s: 13.8 },
  'DC01-2D-05B-ImpactorScale': { start_s: 225.02, dur_s: 14.58, render_s: 16.2 },
  'DC01-2D-05C-Archive1979-1996': { start_s: 254.85, dur_s: 14.03, render_s: 15.6 },
  'DC01-2D-06A-Nature1996Paper': { start_s: 310.41, dur_s: 14.46, render_s: 16.2 },
  'DC01-2D-06B-PlasmaWaveLive': { start_s: 332.95, dur_s: 11.73, render_s: 13.4 },
  'DC01-2D-07A-IronSnowCore': { start_s: 370.37, dur_s: 10.83, render_s: 12.5 },
  'DC01-2D-07B-PolarAuroraMechanism': { start_s: 394.73, dur_s: 10.43, render_s: 12.0 },
  'DC01-2D-08A-Aurora6DegModel': { start_s: 427.74, dur_s: 13.14, render_s: 14.8 },
  'DC01-2D-08B-Aurora2DegBrake': { start_s: 451.23, dur_s: 12.55, render_s: 14.2 },
  'DC01-2D-08C-OceanDepth100km': { start_s: 484.89, dur_s: 12.69, render_s: 14.3 },
  'DC01-2D-09-OceanVolumeBars': { start_s: 506.46, dur_s: 14.39, render_s: 16.0 },
  'DC01-2D-10A-Pressure15kAtm': { start_s: 533.38, dur_s: 15.31, render_s: 17.0 },
  'DC01-2D-10B-SinkingIceTank': { start_s: 553.20, dur_s: 10.03, render_s: 11.7 },
  'DC01-2D-10C-Vance2014Paper': { start_s: 572.91, dur_s: 11.36, render_s: 13.0 },
  'DC01-2D-11A-SaltBrineFlip': { start_s: 590.35, dur_s: 12.38, render_s: 14.0 },
  'DC01-2D-11B-ClubSandwichCutaway': { start_s: 609.66, dur_s: 15.42, render_s: 17.0 },
  'DC01-2D-11C-JiramSaltsHighlight': { start_s: 663.38, dur_s: 15.64, render_s: 17.3 },
  'DC01-2D-12-JuiceScoreboard': { start_s: 729.13, dur_s: 15.27, render_s: 17.0 },
} as const;
