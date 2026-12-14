export const SPACERACE_CONFIG = {
  width: 1920,
  height: 1080,
  fps: 24,
  durationInFrames: 720, // Exact 30.00 seconds @ 24fps cinema cadence
} as const;

export const SPACERACE_PALETTE = {
  spaceBlack: '#000000',
  blueprintNavy: '#030D22',
  blueprintNavyEdge: '#010612',
  blueprintGrid: 'rgba(110, 148, 210, 0.12)',
  editorialYellow: '#E8EA4F',
  crimsonHighlight: '#C81D4E',
  pinRed: '#E62248',
  stampBg: '#E6E8EB',
  stampInk: '#091529',
  reticleBlue: '#3A5894',
  contourIndigo: '#303C8A',
  contourTeal: '#287A88',
  contourEmerald: '#3AA062',
  contourOlive: '#7DA84A',
} as const;

// Exact 24fps frame boundaries synced to ElevenLabs Marcus K sentence pauses
export const SHOTS = {
  shot1Start: 0,     // 0.00s - 4.40s: Public Domain NASA Administrator + scanlines
  shot1End: 118,     // overlaps smoothly underneath expanding Circular Iris Wipe
  irisStart: 100,    // 4.17s: Circular Iris Wipe expands from center over podium
  irisEnd: 122,      // 5.08s: Iris completely reveals 3D Moon Terminator
  shot2Start: 100,   // 4.17s - 11.75s: Real 3D NASA Moon Terminator orbit + push-in
  shot2End: 286,
  dissolveStart: 266,// 11.08s: Dark shadow dissolve into Blender 5.2 Shackleton Crater
  dissolveEnd: 286,  // 11.92s
  shot3Start: 274,   // 11.42s - 20.38s: Real Blender 5.2 .glb Shackleton Crater emerging out of darkness
  shot3End: 488,
  vhs1Start: 485,    // 20.21s - 20.50s: Analog VHS tracking tear directly across incoming Shot 4 (ZERO dark gap!)
  vhs1End: 492,
  shot4Start: 486,   // 20.25s - 24.46s: 3D-lit Deep-Navy Tactical Moon Map
  shot4End: 588,
  vhs2Start: 583,    // 24.29s - 24.58s: Analog VHS tracking tear directly across incoming Shot 5
  vhs2End: 590,
  shot5Start: 585,   // 24.38s - 30.00s: Public Domain NASA Deputy Admin Pam Melroy + scanlines
  shot5End: 720,
} as const;

export function easeOutCubic(t: number): number {
  const c = Math.max(0, Math.min(1, t));
  return 1 - Math.pow(1 - c, 3);
}

export function easeInOutCubic(t: number): number {
  const c = Math.max(0, Math.min(1, t));
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
}

export type BrandThemeId = 'dizzy_cosmos' | 'spacerace_benchmark';

export const ENGINE_THEMES = {
  dizzy_cosmos: {
    spaceVoid: '#03050A',
    blueprintNavy: '#06132B',
    blueprintGrid: 'rgba(88, 166, 255, 0.36)',
    scaleStageSky: '#1E38E8',
    scaleStageFloor: '#12229E',
    signalPrimary: '#FFB800',
    signalSecondary: '#18E0FF',
    dangerCrimson: '#FF2A54',
    vintagePaper: '#EAE4D7',
    vintageInk: '#181512',
    pureWhite: '#FFFFFF',
    darkCardBg: 'rgba(6, 19, 43, 0.94)',
    highlightFill: 'rgba(255, 184, 0, 0.24)',
    paperHighlightRgba: 'rgba(255, 42, 84, 0.34)',
    blockTallMain: '#1E46E8',
    blockTallSide: '#102694',
    blockTallTop: '#5E82FF',
    blockTallStroke: '#0A1A66',
    blockWideStroke: '#A87400',
    blockWideSide: '#C68C00',
    blockWideTop: '#FFE066',
  },
  spacerace_benchmark: {
    spaceVoid: '#04060A',
    blueprintNavy: '#04162E',
    blueprintGrid: 'rgba(102, 158, 232, 0.42)',
    scaleStageSky: '#722AF6',
    scaleStageFloor: '#4E2ABA',
    signalPrimary: '#EFEA1C',
    signalSecondary: '#35D6FF',
    dangerCrimson: '#F51946',
    vintagePaper: '#E6E2D8',
    vintageInk: '#1E1C18',
    pureWhite: '#FFFFFF',
    darkCardBg: 'rgba(11, 24, 48, 0.94)',
    highlightFill: 'rgba(239, 234, 28, 0.24)',
    paperHighlightRgba: 'rgba(226, 28, 62, 0.34)',
    blockTallMain: '#723BF6',
    blockTallSide: '#4118A8',
    blockTallTop: '#9970FF',
    blockTallStroke: '#321088',
    blockWideStroke: '#8C8808',
    blockWideSide: '#B8B210',
    blockWideTop: '#FFF978',
  },
} as const;

export type EngineTheme = (typeof ENGINE_THEMES)[BrandThemeId];
export const DEFAULT_BRAND_THEME: BrandThemeId = 'dizzy_cosmos';

export function getEngineTheme(theme: BrandThemeId = 'spacerace_benchmark'): EngineTheme {
  return ENGINE_THEMES[theme];
}
