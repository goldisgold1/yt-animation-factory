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
