// Locked forensic palette & measured layout constants for Dizzy Cosmos (niche/dizzy-cosmos)
// V5 Midpoint Lock — calibrated across 3 independent blind checker rounds against Carter Studios 8z1WR4b0hJY

export const DIZZY_PALETTE = {
  // Pure Jet-Black Space Void
  bg: '#000000',

  // Horizontal axis hairline (crisp perceptible cyan-slate right of orb: luma ~17.8)
  axisLineRgb: '115, 146, 154',

  // Quantum Cyan (crisp surgical ribbon + vivid cyan inner orb disc)
  photonCoreWhite: '#FFFFFF',
  photonCoreTint: '#9CF4FF',
  photonCyanRich: '#3DE8FE',
  photonCyanMid: '#2CCCE4',
  photonCyanDeep: '#1CA4BC',
  photonCyanText: '#8EEBF8',
  photonHaloRgb: '28, 206, 232',

  // Time Gold / Warm Amber (zero-blue warm amber outer bloom + pale-gold hot rim)
  goldHubCenter: '#FFFFE0',
  goldCoreWarm: '#FFFA9E',
  goldRingOuter: '#F4CE5E',
  goldRingCore: '#FFFDAA',
  goldTickMajor: '#F6DA84',
  goldTickMinor: '#F8DF94',
  goldText: '#F5DA9A',
  goldTetherRgb: '148, 132, 110',
  goldGlowRgb: '248, 180, 38', // Champagne-gold outer glow (matches Carter warm B~8-10)

  // Crisp Science White (headlines & statements — balanced luminous OLED halo)
  whiteText: '#EEF3F7',
  whiteGlowRgb: '210, 234, 252',

  // Negation Dusty Coral-Rose (balanced 14px dusty rose glow + crisp 3.5px pale-pink core)
  coralCore: '#FFC6D3',
  coralMid: '#D86C86',
  coralGlowRgb: '222, 82, 108',

  // Background Warp Star-Streaks (exact Carter cool ice-cyan-silver lift: +11 G/B over R)
  streakPalette: [
    '156, 206, 208',
    '142, 190, 192',
    '130, 174, 176',
    '170, 218, 220',
  ],

  // Recessive Deep-Space Spiral Galaxies (75% steel-blue/indigo, 25% muted rose/teal)
  galaxyHues: [
    { name: 'steelBlue', coreRgb: '98, 148, 242', armRgb: '108, 138, 214' },
    { name: 'indigoViolet', coreRgb: '132, 114, 238', armRgb: '126, 112, 204' },
    { name: 'softMagenta', coreRgb: '196, 94, 162', armRgb: '172, 92, 146' },
    { name: 'mutedTeal', coreRgb: '78, 192, 208', armRgb: '74, 164, 180' },
  ],
} as const;

export const DIZZY_LAYOUT = {
  width: 1920,
  height: 1080,
  fps: 30,
  durationInFrames: 396, // 13.2s exact clean silence tail after "no time whatsoever."
  photonX: 600,
  photonY: 658,
  clockX: 600,
  clockY: 434,
  clockRadius: 101,
  topHeadlineX: 960,
  topHeadlineY: 151,
  rightColX: 1330,
} as const;
