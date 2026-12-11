import { DIZZY_PALETTE } from './palette';

export function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function clamp01(v: number): number {
  return Math.max(0, Math.min(1, v));
}

export function easeInOutQuad(t: number): number {
  const x = clamp01(t);
  return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2;
}

export function easeInOutCubic(t: number): number {
  const x = clamp01(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
}

export function carterCounterCurve(t: number): number {
  const x = clamp01(t);
  return 0.7 * easeInOutCubic(x) + 0.3 * easeInOutQuad(x);
}

export function smoothstep(edge0: number, edge1: number, x: number): number {
  const t = clamp01((x - edge0) / (edge1 - edge0));
  return t * t * (3 - 2 * t);
}

export interface StarStreak {
  x0: number;
  y: number;
  length: number;
  thickness: number;
  speed: number;
  opacity: number;
  colorRgb: string;
}

export function generateStarStreaks(count = 315, seed = 42081): StarStreak[] {
  const rng = mulberry32(seed);
  const streaks: StarStreak[] = [];
  for (let i = 0; i < count; i++) {
    // Exact balanced Carter depth tiers (~147 visible horizontal runs, exact bright tier match)
    const u = rng();
    let depth: number;
    let thickness: number;
    let opacity: number;
    let length: number;
    let speed: number;

    if (u < 0.44) {
      depth = rng() * 0.35;
      thickness = 1.05;
      opacity = 0.12 + depth * 0.30;
      length = 30 + rng() * 38;
      speed = 26 + depth * 26;
    } else if (u < 0.80) {
      depth = 0.35 + rng() * 0.4;
      thickness = 1.4;
      opacity = 0.28 + (depth - 0.35) * 0.58;
      length = 40 + rng() * 42;
      speed = 40 + (depth - 0.35) * 32;
    } else {
      depth = 0.75 + rng() * 0.25;
      thickness = 1.85;
      opacity = 0.56 + (depth - 0.75) * 1.15;
      length = 52 + rng() * 44;
      speed = 52 + (depth - 0.75) * 30;
    }

    const colorIdx = Math.floor(rng() * DIZZY_PALETTE.streakPalette.length);
    streaks.push({
      x0: rng() * 2140,
      y: 6 + rng() * 1068,
      length,
      thickness,
      speed,
      opacity: Math.min(0.84, opacity),
      colorRgb: DIZZY_PALETTE.streakPalette[colorIdx],
    });
  }
  return streaks;
}

export function drawWarpStarStreaks(
  ctx: CanvasRenderingContext2D,
  streaks: StarStreak[],
  frame: number,
  width = 1920,
  alphaScale = 1
): void {
  if (alphaScale <= 0) return;
  const wrapSpan = width + 220;
  ctx.save();
  for (let i = 0; i < streaks.length; i++) {
    const s = streaks[i];
    const rawX = (s.x0 - frame * s.speed) % wrapSpan;
    const x = rawX < -120 ? rawX + wrapSpan : rawX;
    if (x > width + 20 || x + s.length < -20) continue;

    const a = s.opacity * alphaScale;
    const grad = ctx.createLinearGradient(x, s.y, x + s.length, s.y);
    grad.addColorStop(0, `rgba(${s.colorRgb}, 0)`);
    grad.addColorStop(0.08, `rgba(${s.colorRgb}, ${a.toFixed(3)})`);
    grad.addColorStop(0.92, `rgba(${s.colorRgb}, ${a.toFixed(3)})`);
    grad.addColorStop(1, `rgba(${s.colorRgb}, 0)`);

    ctx.fillStyle = grad;
    ctx.fillRect(x, s.y - s.thickness * 0.5, s.length, s.thickness);
  }
  ctx.restore();
}

export interface SpiralGalaxy {
  x0: number;
  y: number;
  scale: number;
  tiltAngle: number;
  aspectY: number;
  speed: number;
  spinRate: number;
  hueIndex: number;
  armTightness: number;
  opacity: number;
}

export function generateSpiralGalaxies(seed = 93107): SpiralGalaxy[] {
  // Recessive steel-blue/indigo-dominant galaxy stream (75% steel-blue/indigo, 25% soft magenta/teal):
  // - Wave 1 (5 spirals) sweeps richly across f=270..320 (clean dark upper-left, clear of "universe" at f=285)
  // - Natural quieter cosmic gap at f=365..382 (only 2-3 whisper-faint receding wisps at f=375!)
  // - Wave 2 (3 fresh subtle spirals) enters smoothly from the right across f=380..395 (continuous motion!)
  const presets: Array<[number, number, number, number, number, number, number]> = [
    // Wave 1 — peaks richly at f=285 (relFrame=47, dx ~ 820px)
    [1380, 855, 1.18, 12, 0.54, 17.5, 1],   // indigo-violet sweeping lower-left at f=285 (x~558)
    [2010, 685, 1.12, 72, 0.52, 17.2, 2],   // soft magenta mid-right at f=285 (x~1202)
    [2340, 650, 1.16, 84, 0.50, 17.0, 1],   // indigo-violet right at f=285 (x~1540)
    [2310, 935, 1.24, 16, 0.55, 17.8, 0],   // large steel-blue bottom-right at f=285 (x~1473)
    [2580, 165, 1.18, -10, 0.54, 18.2, 0],  // steel-blue top-right at f=285 (x~1725)
    [2590, 370, 1.02, -20, 0.56, 16.8, 3],  // muted teal well right of "universe" at f=285 (x~1800)
    // Wave 2 — sparse serene gap at f=375 (~2 subtle spirals, matching Carter's 1,723 px!), fresh wave streaming in by f=395!
    [3880, 865, 1.06, 18, 0.55, 17.4, 0],   // subtle steel-blue lower-mid-right at f=375 (x~1496) -> lower-mid f=395
    [4290, 205, 1.08, -12, 0.54, 17.8, 0],  // steel-blue entering far top-right at f=375 (x~1851) -> upper-right f=395
    [4490, 790, 1.04, -32, 0.54, 17.6, 1],  // indigo-violet entering right edge f=382..395 (x~1726)
  ];
  const rng = mulberry32(seed);
  return presets.map(([x0, y, scale, tiltDeg, aspectY, speed, hueIndex]) => ({
    x0,
    y,
    scale,
    tiltAngle: (tiltDeg * Math.PI) / 180,
    aspectY,
    speed,
    spinRate: (rng() > 0.5 ? 1 : -1) * (0.003 + rng() * 0.0035),
    hueIndex,
    armTightness: 0.42 + rng() * 0.03,
    opacity: 0.78 + rng() * 0.14,
  }));
}

export function drawLogarithmicSpiralGalaxies(
  ctx: CanvasRenderingContext2D,
  galaxies: SpiralGalaxy[],
  frame: number,
  enterFrame = 238,
  fadeFrames = 26, // gentler initial ramp-in matching REF at f=249!
  width = 1920
): void {
  if (frame < enterFrame) return;
  const globalAlpha = smoothstep(enterFrame, enterFrame + fadeFrames, frame);
  if (globalAlpha <= 0.001) return;

  const relFrame = frame - enterFrame;
  const wrapSpan = 4850; // continuous streaming with natural quiet gap at f=375 and fresh wave by f=395!

  ctx.save();
  for (let i = 0; i < galaxies.length; i++) {
    const g = galaxies[i];
    const hue = DIZZY_PALETTE.galaxyHues[g.hueIndex % DIZZY_PALETTE.galaxyHues.length];
    const rawX = (g.x0 - relFrame * g.speed) % wrapSpan;
    const gx = rawX < -240 ? rawX + wrapSpan : rawX;
    if (gx < -220 || gx > width + 220) continue;

    // Gentle softening around climax hold (f=360..385) keeps f=375 serene without ever disappearing!
    const climaxSoften = 1 - 0.36 * smoothstep(352, 375, frame) * (1 - 0.55 * smoothstep(378, 395, frame));
    const a = g.opacity * globalAlpha * climaxSoften;

    ctx.save();
    ctx.translate(gx, g.y);

    // 1. Broad, softly diffused misty core (no harsh pinpoint spike: p99 luma ~155-165 matching Carter!)
    const coreR = 58 * g.scale;
    const coreGrad = ctx.createRadialGradient(0, 0, 0, 0, 0, coreR);
    coreGrad.addColorStop(0.0, `rgba(225, 238, 252, ${(0.76 * a).toFixed(3)})`);
    coreGrad.addColorStop(0.16, `rgba(${hue.coreRgb}, ${(0.62 * a).toFixed(3)})`);
    coreGrad.addColorStop(0.42, `rgba(${hue.coreRgb}, ${(0.26 * a).toFixed(3)})`);
    coreGrad.addColorStop(0.72, `rgba(${hue.coreRgb}, ${(0.08 * a).toFixed(3)})`);
    coreGrad.addColorStop(1.0, `rgba(${hue.coreRgb}, 0)`);
    ctx.fillStyle = coreGrad;
    ctx.beginPath();
    ctx.arc(0, 0, coreR, 0, Math.PI * 2);
    ctx.fill();

    // 2. Whisper-faint, wide sweeping continuous spiral arcs (zero beading, zero harsh bright pinwheels!)
    ctx.save();
    ctx.rotate(g.tiltAngle);
    ctx.scale(1, g.aspectY);
    ctx.rotate(relFrame * g.spinRate);

    const steps = 80;
    const maxTheta = Math.PI * 1.98;
    const rBase = 15.2 * g.scale;
    const maxR = rBase * Math.exp(g.armTightness * maxTheta);

    const auraGrad = ctx.createRadialGradient(0, 0, rBase * 0.4, 0, 0, maxR * 1.05);
    auraGrad.addColorStop(0.0, `rgba(${hue.coreRgb}, ${(0.24 * a).toFixed(3)})`);
    auraGrad.addColorStop(0.45, `rgba(${hue.armRgb}, ${(0.10 * a).toFixed(3)})`);
    auraGrad.addColorStop(0.85, `rgba(${hue.armRgb}, ${(0.03 * a).toFixed(3)})`);
    auraGrad.addColorStop(1.0, `rgba(${hue.armRgb}, 0)`);

    const wireGrad = ctx.createRadialGradient(0, 0, rBase * 0.3, 0, 0, maxR * 1.04);
    wireGrad.addColorStop(0.0, `rgba(224, 236, 250, ${(0.56 * a).toFixed(3)})`);
    wireGrad.addColorStop(0.28, `rgba(${hue.armRgb}, ${(0.48 * a).toFixed(3)})`);
    wireGrad.addColorStop(0.72, `rgba(${hue.armRgb}, ${(0.32 * a).toFixed(3)})`);
    wireGrad.addColorStop(0.94, `rgba(${hue.armRgb}, ${(0.12 * a).toFixed(3)})`);
    wireGrad.addColorStop(1.0, `rgba(${hue.armRgb}, 0)`);

    for (let arm = 0; arm < 2; arm++) {
      const offset = arm * Math.PI;
      ctx.beginPath();
      for (let s = 0; s <= steps; s++) {
        const u = s / steps;
        const th = u * maxTheta;
        const r = rBase * Math.exp(g.armTightness * th) * (0.14 + 0.86 * Math.pow(u, 0.34));
        const px = Math.cos(th + offset) * r;
        const py = Math.sin(th + offset) * r;
        if (s === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }

      ctx.strokeStyle = auraGrad;
      ctx.lineWidth = 4.6 * g.scale;
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.stroke();

      ctx.strokeStyle = wireGrad;
      ctx.lineWidth = 1.45 * g.scale;
      ctx.stroke();
    }

    ctx.restore();
    ctx.restore();
  }
  ctx.restore();
}

export function drawHorizontalAxis(
  ctx: CanvasRenderingContext2D,
  y: number,
  photonX: number,
  width = 1920
): void {
  ctx.save();
  const grad = ctx.createLinearGradient(0, y, width, y);
  grad.addColorStop(0, `rgba(${DIZZY_PALETTE.axisLineRgb}, 0.22)`);
  grad.addColorStop(Math.max(0.01, (photonX + 10) / width), `rgba(${DIZZY_PALETTE.axisLineRgb}, 0.46)`);
  grad.addColorStop(Math.min(0.99, (photonX + 260) / width), `rgba(${DIZZY_PALETTE.axisLineRgb}, 0.38)`);
  grad.addColorStop(1, `rgba(${DIZZY_PALETTE.axisLineRgb}, 0.28)`);
  ctx.strokeStyle = grad;
  ctx.lineWidth = 1.3;
  ctx.beginPath();
  ctx.moveTo(0, y);
  ctx.lineTo(width, y);
  ctx.stroke();
  ctx.restore();
}

export function drawPhotonBeam(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  frame: number,
  alpha = 1
): void {
  if (alpha <= 0) return;
  const pulse = 1 + 0.014 * Math.sin(frame * 0.22);

  ctx.save();
  ctx.globalAlpha = alpha;

  // 1. Wide faint diffuse outer teal veil (~34px >20 lum mist fading cleanly to ~0 at x=0!)
  const veilGrad = ctx.createLinearGradient(0, y, x, y);
  veilGrad.addColorStop(0.0, 'rgba(26, 152, 178, 0.01)');
  veilGrad.addColorStop(0.18, 'rgba(32, 174, 200, 0.06)');
  veilGrad.addColorStop(0.55, 'rgba(42, 200, 228, 0.16)');
  veilGrad.addColorStop(0.92, 'rgba(54, 222, 246, 0.28)');
  veilGrad.addColorStop(1.0, 'rgba(68, 236, 255, 0.34)');
  ctx.save();
  ctx.filter = 'blur(8px)';
  ctx.fillStyle = veilGrad;
  ctx.fillRect(0, y - 16, x, 32);
  ctx.restore();

  // 2. Crisp tapered cyan ribbon (smooth exponential decay to L~34 at x=0, matching Carter 35.3 / 65.3 / 86.1!)
  const midGrad = ctx.createLinearGradient(0, y, x, y);
  midGrad.addColorStop(0.0, 'rgba(28, 162, 188, 0.04)');
  midGrad.addColorStop(0.12, 'rgba(36, 186, 212, 0.14)');
  midGrad.addColorStop(0.32, 'rgba(44, 206, 232, 0.34)');
  midGrad.addColorStop(0.62, 'rgba(54, 222, 248, 0.68)');
  midGrad.addColorStop(0.88, 'rgba(62, 234, 255, 0.94)');
  midGrad.addColorStop(1.0, '#DDFEFF');
  ctx.save();
  ctx.filter = 'blur(1.4px)';
  ctx.fillStyle = midGrad;
  ctx.fillRect(0, y - 5.6, x, 11.2);
  ctx.restore();

  // 3. Sharp inner tapered filament core (narrows smoothly toward left edge like Carter's needle filament!)
  const coreGrad = ctx.createLinearGradient(0, y, x, y);
  coreGrad.addColorStop(0.0, 'rgba(38, 184, 210, 0.03)');
  coreGrad.addColorStop(0.24, 'rgba(48, 208, 234, 0.24)');
  coreGrad.addColorStop(0.58, 'rgba(58, 228, 252, 0.66)');
  coreGrad.addColorStop(0.88, 'rgba(72, 238, 255, 0.94)');
  coreGrad.addColorStop(0.98, 'rgba(182, 252, 255, 0.98)');
  coreGrad.addColorStop(1.0, '#FFFFFF');
  ctx.fillStyle = coreGrad;
  ctx.beginPath();
  ctx.moveTo(0, y - 1.2);
  ctx.lineTo(x, y - 3.8);
  ctx.lineTo(x, y + 3.8);
  ctx.lineTo(0, y + 1.2);
  ctx.closePath();
  ctx.fill();

  // 4. Photon Orb: larger bright-cyan inner disc (r>=150 ~17px) + tighter deep-cyan outer mist (r>=30 ~36px)
  const outerHaloR = 54 * pulse;
  const halo1 = ctx.createRadialGradient(x, y, 0, x, y, outerHaloR);
  halo1.addColorStop(0.0, 'rgba(130, 245, 255, 0.92)');
  halo1.addColorStop(0.32, `rgba(${DIZZY_PALETTE.photonHaloRgb}, 0.68)`);
  halo1.addColorStop(0.60, `rgba(${DIZZY_PALETTE.photonHaloRgb}, 0.24)`);
  halo1.addColorStop(0.84, `rgba(${DIZZY_PALETTE.photonHaloRgb}, 0.06)`);
  halo1.addColorStop(1.0, `rgba(${DIZZY_PALETTE.photonHaloRgb}, 0)`);
  ctx.fillStyle = halo1;
  ctx.beginPath();
  ctx.arc(x, y, outerHaloR, 0, Math.PI * 2);
  ctx.fill();

  const innerHaloR = 23 * pulse;
  const halo2 = ctx.createRadialGradient(x, y, 0, x, y, innerHaloR);
  halo2.addColorStop(0.0, '#FFFFFF');
  halo2.addColorStop(0.24, '#ECFEFF');
  halo2.addColorStop(0.52, 'rgba(76, 238, 255, 0.94)');
  halo2.addColorStop(0.82, 'rgba(38, 212, 236, 0.56)');
  halo2.addColorStop(1.0, 'rgba(28, 206, 232, 0)');
  ctx.fillStyle = halo2;
  ctx.beginPath();
  ctx.arc(x, y, innerHaloR, 0, Math.PI * 2);
  ctx.fill();

  ctx.restore();
}

export function drawMinimalistGoldClock(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  radius: number,
  photonY: number,
  alpha: number
): void {
  if (alpha <= 0.001) return;

  ctx.save();
  ctx.globalAlpha = alpha;

  // 1. Delicate bronze-gold tether (~118 luma matching Carter's [119,105,90])
  const tetherTop = cy + radius + 5;
  const tetherBot = photonY - 14;
  const tetherGrad = ctx.createLinearGradient(cx, tetherTop, cx, tetherBot);
  tetherGrad.addColorStop(0.0, `rgba(${DIZZY_PALETTE.goldTetherRgb}, 0.22)`);
  tetherGrad.addColorStop(0.06, `rgba(${DIZZY_PALETTE.goldTetherRgb}, 0.84)`);
  tetherGrad.addColorStop(0.78, `rgba(${DIZZY_PALETTE.goldTetherRgb}, 0.80)`);
  tetherGrad.addColorStop(1.0, 'rgba(130, 198, 212, 0.44)');
  ctx.strokeStyle = tetherGrad;
  ctx.lineWidth = 1.65;
  ctx.beginPath();
  ctx.moveTo(cx, tetherTop);
  ctx.lineTo(cx, tetherBot);
  ctx.stroke();

  // 2. Tighter champagne-gold outer ring (shadowBlur 12 cuts excess outer halo width ~22%)
  ctx.save();
  ctx.shadowColor = `rgba(${DIZZY_PALETTE.goldGlowRgb}, 0.80)`;
  ctx.shadowBlur = 12;
  ctx.strokeStyle = DIZZY_PALETTE.goldRingOuter;
  ctx.lineWidth = 2.7;
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.stroke();
  ctx.shadowBlur = 3;
  ctx.strokeStyle = DIZZY_PALETTE.goldRingCore;
  ctx.lineWidth = 1.75;
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();

  // 3. Twelve radial inner ticks (exact 10px minor / 19px major, warm ~216 peak luma)
  ctx.save();
  ctx.lineCap = 'round';
  ctx.shadowColor = `rgba(${DIZZY_PALETTE.goldGlowRgb}, 0.55)`;
  ctx.shadowBlur = 4;
  for (let i = 0; i < 12; i++) {
    if (i === 0) continue;
    const angle = (i * Math.PI) / 6 - Math.PI / 2;
    const isMajor = i % 3 === 0;
    const rOut = radius - 3;
    const rIn = isMajor ? radius - 21.0 : radius - 13.0;
    ctx.strokeStyle = isMajor ? DIZZY_PALETTE.goldTickMajor : DIZZY_PALETTE.goldTickMinor;
    ctx.lineWidth = isMajor ? 1.9 : 1.6;
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(angle) * rIn, cy + Math.sin(angle) * rIn);
    ctx.lineTo(cx + Math.cos(angle) * rOut, cy + Math.sin(angle) * rOut);
    ctx.stroke();
  }
  ctx.restore();

  // 4. Compact balanced warm golden hub bloom (fw50 ~14px / fw10 ~34px — zero hazy puff ball!)
  const handGlow = ctx.createRadialGradient(cx, cy, 0, cx, cy, 22);
  handGlow.addColorStop(0.0, 'rgba(255, 250, 195, 0.82)');
  handGlow.addColorStop(0.32, 'rgba(250, 206, 92, 0.50)');
  handGlow.addColorStop(0.64, 'rgba(245, 168, 0, 0.18)');
  handGlow.addColorStop(1.0, 'rgba(245, 168, 0, 0)');
  ctx.fillStyle = handGlow;
  ctx.beginPath();
  ctx.arc(cx, cy, 22, 0, Math.PI * 2);
  ctx.fill();

  // 5. Sleek warm-gold vertical baton hand (fw50 ~4px, smooth top taper)
  const handTopY = cy - radius + 8;
  const handOuterGrad = ctx.createLinearGradient(cx, cy, cx, handTopY);
  handOuterGrad.addColorStop(0.0, '#FBD05E');
  handOuterGrad.addColorStop(0.84, '#F5C448');
  handOuterGrad.addColorStop(0.94, 'rgba(245, 190, 62, 0.65)');
  handOuterGrad.addColorStop(1.0, 'rgba(245, 178, 25, 0.16)');

  const handCoreGrad = ctx.createLinearGradient(cx, cy, cx, handTopY + 2);
  handCoreGrad.addColorStop(0.0, DIZZY_PALETTE.goldHubCenter);
  handCoreGrad.addColorStop(0.76, DIZZY_PALETTE.goldCoreWarm);
  handCoreGrad.addColorStop(0.92, 'rgba(255, 245, 155, 0.65)');
  handCoreGrad.addColorStop(1.0, 'rgba(255, 232, 120, 0.14)');

  ctx.save();
  ctx.shadowColor = `rgba(${DIZZY_PALETTE.goldGlowRgb}, 0.90)`;
  ctx.shadowBlur = 13;
  ctx.fillStyle = handOuterGrad;
  ctx.beginPath();
  ctx.moveTo(cx - 2.9, cy);
  ctx.lineTo(cx - 1.35, handTopY);
  ctx.lineTo(cx + 1.35, handTopY);
  ctx.lineTo(cx + 2.9, cy);
  ctx.closePath();
  ctx.fill();

  ctx.shadowBlur = 4;
  ctx.fillStyle = handCoreGrad;
  ctx.beginPath();
  ctx.moveTo(cx - 1.65, cy);
  ctx.lineTo(cx - 0.8, handTopY + 2);
  ctx.lineTo(cx + 0.8, handTopY + 2);
  ctx.lineTo(cx + 1.65, cy);
  ctx.closePath();
  ctx.fill();
  ctx.restore();

  // 6. Clean luminous center hub dot (r=5.2px)
  ctx.save();
  ctx.shadowColor = `rgba(${DIZZY_PALETTE.goldGlowRgb}, 0.92)`;
  ctx.shadowBlur = 11;
  ctx.fillStyle = DIZZY_PALETTE.goldHubCenter;
  ctx.beginPath();
  ctx.arc(cx, cy, 5.2, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  ctx.restore();
}

export interface KineticTextOpts {
  text: string;
  cx: number;
  cy: number;
  fontSize: number;
  fontWeight?: number;
  color: string;
  glowRgb: string;
  glowBlur?: number;
  glowAlpha?: number;
  alpha: number;
  revealProgress?: number;
  letterSpacingPx?: number;
}

export function drawKineticText(
  ctx: CanvasRenderingContext2D,
  opts: KineticTextOpts
): { left: number; right: number; width: number } {
  const {
    text,
    cx,
    cy,
    fontSize,
    fontWeight = 500,
    color,
    glowRgb,
    glowBlur = 16,
    glowAlpha = 0.48,
    alpha,
    revealProgress = 1,
    letterSpacingPx = 1.8,
  } = opts;

  ctx.save();
  const fontFamily = '"Inter", "Plus Jakarta Sans", "Segoe UI", sans-serif';
  ctx.font = `${fontWeight} ${fontSize}px ${fontFamily}`;
  if ('letterSpacing' in ctx) {
    (ctx as CanvasRenderingContext2D & { letterSpacing: string }).letterSpacing = `${letterSpacingPx}px`;
  }
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';

  const fullW = ctx.measureText(text).width;
  const startX = cx - fullW * 0.5;

  if (alpha <= 0.001 || revealProgress <= 0.001) {
    ctx.restore();
    return { left: startX, right: startX + fullW, width: fullW };
  }

  // Whole-word reveal (never chops a word mid-letter like an LLM streaming terminal)
  const words = text.split(' ');
  const shownWords =
    revealProgress >= 0.999
      ? words.length
      : Math.max(0, Math.min(words.length, Math.ceil(words.length * revealProgress)));
  if (shownWords <= 0) {
    ctx.restore();
    return { left: startX, right: startX + fullW, width: fullW };
  }
  const visibleText = words.slice(0, shownWords).join(' ');

  ctx.globalAlpha = alpha;
  ctx.fillStyle = color;

  // Dead-center OLED text bloom (matches Carter's 1.60-1.85 halo/core ratio without V3's fuzziness!)
  // Pass 1: Soft atmospheric outer halo
  ctx.shadowColor = `rgba(${glowRgb}, ${glowAlpha})`;
  ctx.shadowBlur = glowBlur;
  ctx.fillText(visibleText, startX, cy);

  // Pass 2: Tight secondary luminous edge glow
  ctx.shadowColor = `rgba(${glowRgb}, ${(glowAlpha * 0.62).toFixed(3)})`;
  ctx.shadowBlur = glowBlur * 0.36;
  ctx.fillText(visibleText, startX, cy);

  // Pass 3: Razor-crisp core letterforms
  ctx.shadowBlur = 0;
  ctx.fillText(visibleText, startX, cy);

  ctx.restore();
  return { left: startX, right: startX + fullW, width: fullW };
}

export function drawAnimatedStrikethrough(
  ctx: CanvasRenderingContext2D,
  xStart: number,
  xEnd: number,
  y: number,
  progress: number,
  alpha: number
): void {
  if (alpha <= 0.001 || progress <= 0.001) return;
  const curEnd = xStart + (xEnd - xStart) * clamp01(progress);
  const len = curEnd - xStart;
  if (len <= 2) return;

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.lineCap = 'round';

  const makeGrad = (midColor: string) => {
    const g = ctx.createLinearGradient(xStart, y, curEnd, y);
    g.addColorStop(0.0, `rgba(${DIZZY_PALETTE.coralGlowRgb}, 0)`);
    g.addColorStop(0.025, midColor);
    g.addColorStop(0.975, midColor);
    g.addColorStop(1.0, `rgba(${DIZZY_PALETTE.coralGlowRgb}, 0)`);
    return g;
  };

  // Pass 1: Balanced 14px dusty rose outer halo (exact midpoint between V3 neon and V4 starved!)
  ctx.save();
  ctx.shadowColor = `rgba(${DIZZY_PALETTE.coralGlowRgb}, 0.88)`;
  ctx.shadowBlur = 16;
  ctx.strokeStyle = makeGrad(`rgba(${DIZZY_PALETTE.coralGlowRgb}, 0.72)`);
  ctx.lineWidth = 4.2;
  ctx.beginPath();
  ctx.moveTo(xStart, y);
  ctx.lineTo(curEnd, y);
  ctx.stroke();
  ctx.restore();

  // Pass 2: Mid dusty coral-rose ribbon
  ctx.save();
  ctx.shadowColor = `rgba(${DIZZY_PALETTE.coralGlowRgb}, 0.82)`;
  ctx.shadowBlur = 7;
  ctx.strokeStyle = makeGrad(DIZZY_PALETTE.coralMid);
  ctx.lineWidth = 3.2;
  ctx.beginPath();
  ctx.moveTo(xStart, y);
  ctx.lineTo(curEnd, y);
  ctx.stroke();
  ctx.restore();

  // Pass 3: Razor 2.1px hot pale coral-pink center (matches Carter crisp 2px core)
  ctx.strokeStyle = makeGrad(DIZZY_PALETTE.coralCore);
  ctx.lineWidth = 2.1;
  ctx.beginPath();
  ctx.moveTo(xStart, y);
  ctx.lineTo(curEnd, y);
  ctx.stroke();

  ctx.restore();
}
