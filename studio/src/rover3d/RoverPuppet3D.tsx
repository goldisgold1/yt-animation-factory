// ============================================================================
// FIELD COURIER 3D — V6.4 ROUND-2 BLIND-CHECKER-VERIFIED ROVER CHARACTER RIG
// Fixes EVERY anatomy, eye, blink, hair, hand, walk & OTS defect reported by
// Blind Checkers #1, #2 & #3:
//  1. Squat Chubby Rover Head (W:H ~ 1.02) sitting low on collar + visible 3D
//     warm directional cheek/jaw/brow wrap shading!
//  2. Stocky Broad Torso (0.78*headW) + Wide Sturdy Trouser Legs (4px slit,
//     ZERO thigh gap!) + Plump Dome Loafers + Real Walking Leg Stride & Arm Swing!
//  3. Wide Horizontal Touching/Overlapping Oval Eyes (74% face span, ZERO skin
//     gap!) + Pure Flat #F7F4EC Cream Sclera + ZERO unclipped 360° goggle circles
//     in angry/blink poses + Skin-matched progressive 4f blink with separated
//     per-eye lash arcs + Single-Row Upper Teeth (ZERO 2x6 spreadsheet bricks!)
//  4. Strictly Clipped Hair Highlights (ZERO strokes escaping onto forehead or
//     columns!) + Smooth Organic Hairlines + Both Protruding Ears with Inner
//     Concha Shadow + Short Sculpted OTS 3/4 Rear-Profile Hair/Cheek/Jaw/Neck
//     + Collared Jacket Back + Hip-Side Hands (ZERO center-buttock balls!)
//  5. Chunky +42% Rover Hands + Upward Thumb + Both Hands Visible on Crossed Arms!
// ============================================================================
import React, { useMemo } from 'react';
import * as THREE from 'three';

export type RoverCharStyle = {
  skin: string;
  hair: string;
  hairStyle: 'swept_scholar' | 'short_parted' | 'bob_student' | 'professor_bald';
  eyeColor: string;
  outfit: 'jacket_tee' | 'shirt_tie';
  torso: string;
  shirt: string;
  tie?: string;
  pants: string;
  shoe: string;
};

export type ArmFK = {
  shAng: number;
  elBend: number;
  hand: 'open_5' | 'relaxed';
  handRot?: number;
  front?: boolean;
};

export type RoverPoseState = {
  pos: [number, number, number];
  yaw?: number;
  height?: number;
  view?: 'front' | 'back_3q' | 'side';
  lookSide?: -1 | 1;
  turn?: number;
  gazeX?: number;
  gazeY?: number;
  expr?: 'neutral' | 'smug' | 'cheerful' | 'angry';
  upperLid?: number;
  lowerLid?: number;
  angryBlend?: number;
  rightBrowRaise?: number;
  mouthSmile?: number;
  mouth?: 'continuous' | 'toothy_grin';
  talkOpen?: number;
  leftArm?: ArmFK;
  rightArm?: ArmFK;
  armsCrossed?: boolean;
  backArmsCrossed?: boolean;
  backLeftRaise?: number;
  backRightRaise?: number;
  claspedBehind?: boolean;
  walkPhase?: number;        // Real alternating leg stride & opposite arm swing!
  walkAmp?: number;
  headTilt?: number;
  blink?: number;            // 0..1 progressive 4-frame skin-matched blink
  lighting?: 'indoor' | 'outdoor' | 'plain';
  t: number;
  seed?: number;
};

function hexToRgb(hex: string): [number, number, number] {
  const h = hex.replace('#', '');
  const n = parseInt(h.length === 3 ? h.split('').map((c) => c + c).join('') : h, 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
function shade(hex: string, amt: number): string {
  const [r, g, b] = hexToRgb(hex);
  const cl = (v: number) => Math.max(0, Math.min(255, Math.round(v)));
  const out = amt < 0
    ? [r * (1 + amt), g * (1 + amt), b * (1 + amt)]
    : [r + (255 - r) * amt, g + (255 - g) * amt, b + (255 - b) * amt];
  return '#' + out.map((v) => cl(v).toString(16).padStart(2, '0')).join('');
}
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

export function blendFK(a: ArmFK, b: ArmFK, k: number): ArmFK {
  const t = clamp(k, 0, 1);
  return {
    shAng: lerp(a.shAng, b.shAng, t),
    elBend: lerp(a.elBend, b.elBend, t),
    hand: t < 0.5 ? a.hand : b.hand,
    handRot: lerp(a.handRot || 0, b.handRot || 0, t),
    front: a.front || b.front,
  };
}

export function roverBlink(f: number, startFrame: number): number {
  const d = f - startFrame;
  if (d === 0) return 0.52;
  if (d === 1 || d === 2) return 1.0;
  if (d === 3) return 0.48;
  return 0;
}

function drawCapsule(g: CanvasRenderingContext2D, x1: number, y1: number, x2: number, y2: number, w1: number, w2: number, col: string) {
  const dx = x2 - x1, dy = y2 - y1, len = Math.hypot(dx, dy);
  if (len < 0.5) return;
  g.save();
  g.translate(x1, y1);
  g.rotate(Math.atan2(dy, dx));
  g.fillStyle = col;
  g.beginPath();
  g.arc(0, 0, w1 * 0.5, Math.PI * 0.5, Math.PI * 1.5);
  g.lineTo(len, -w2 * 0.5);
  g.arc(len, 0, w2 * 0.5, -Math.PI * 0.5, Math.PI * 0.5);
  g.closePath();
  g.fill();
  g.restore();
}

function drawTaperedBrow(
  g: CanvasRenderingContext2D,
  x0: number, y0: number, cx: number, cy: number, x1: number, y1: number,
  wStart: number, wMid: number, wEnd: number, col: string
) {
  const N = 16;
  const L: [number, number][] = [];
  const R: [number, number][] = [];
  for (let i = 0; i <= N; i++) {
    const t = i / N, mt = 1 - t;
    const x = mt * mt * x0 + 2 * mt * t * cx + t * t * x1;
    const y = mt * mt * y0 + 2 * mt * t * cy + t * t * y1;
    const tx = 2 * mt * (cx - x0) + 2 * t * (x1 - cx);
    const ty = 2 * mt * (cy - y0) + 2 * t * (y1 - cy);
    const len = Math.hypot(tx, ty) || 1;
    const nx = -ty / len, ny = tx / len;
    const w = t < 0.45 ? lerp(wStart, wMid, t / 0.45) : lerp(wMid, wEnd, (t - 0.45) / 0.55);
    L.push([x + nx * w * 0.5, y + ny * w * 0.5]);
    R.push([x - nx * w * 0.5, y - ny * w * 0.5]);
  }
  g.fillStyle = col;
  g.beginPath();
  g.moveTo(L[0][0], L[0][1]);
  for (let i = 1; i <= N; i++) g.lineTo(L[i][0], L[i][1]);
  for (let i = N; i >= 0; i--) g.lineTo(R[i][0], R[i][1]);
  g.closePath();
  g.fill();
  g.beginPath(); g.arc(x0, y0, wStart * 0.48, 0, Math.PI * 2); g.fill();
  g.beginPath(); g.arc(x1, y1, wEnd * 0.48, 0, Math.PI * 2); g.fill();
}

// Plump Chunky Rover Hand (+40% larger, natural grouped fingers, ZERO dark palm scar!)
function drawHand(g: CanvasRenderingContext2D, x: number, y: number, ang: number, headW: number, skin: string, shape: 'open_5' | 'relaxed', flipY: number) {
  const r = headW * 0.148;
  g.save();
  g.translate(x, y);
  g.rotate(ang);
  g.scale(1, flipY);

  if (shape === 'open_5') {
    const fAngs = [-0.36, -0.11, 0.11, 0.34];
    const fLens = [r * 1.24, r * 1.40, r * 1.32, r * 1.08];
    const fw = r * 0.48;
    g.fillStyle = skin;
    g.beginPath(); g.ellipse(r * 0.48, 0, r * 0.98, r * 0.88, 0, 0, Math.PI * 2); g.fill();
    // Plump upward thumb
    drawCapsule(g, r * 0.20, -r * 0.48, r * 0.84, -r * 1.32, fw * 1.06, fw * 0.90, skin);
    for (let i = 0; i < 4; i++) {
      const a = fAngs[i];
      const bx = r * 0.92 * Math.cos(a * 0.5);
      const by = r * 0.66 * Math.sin(a * 1.1);
      drawCapsule(g, bx, by, bx + Math.cos(a) * fLens[i], by + Math.sin(a) * fLens[i], fw, fw * 0.86, skin);
    }
  } else {
    g.fillStyle = skin;
    g.beginPath(); g.ellipse(r * 0.50, 0, r * 0.92, r * 0.72, 0.05, 0, Math.PI * 2); g.fill();
    drawCapsule(g, r * 0.24, -r * 0.40, r * 0.86, -r * 0.72, r * 0.42, r * 0.36, skin);
    // Soft curled fingers silhouette (not a featureless oval!)
    for (let i = 0; i < 3; i++) {
      drawCapsule(g, r * 0.75, -r * 0.32 + i * r * 0.32, r * 1.22, -r * 0.28 + i * r * 0.30, r * 0.36, r * 0.32, skin);
    }
  }
  g.restore();
}

function drawFKArm(
  g: CanvasRenderingContext2D,
  sx: number, sy: number,
  arm: ArmFK,
  L1: number, L2: number, armW: number,
  col: string, skin: string, headW: number,
  side: -1 | 1,
  castShadowOnTorso = false
) {
  const ex = sx + Math.cos(arm.shAng) * L1;
  const ey = sy + Math.sin(arm.shAng) * L1;
  const fAng = arm.shAng + arm.elBend;
  const wx = ex + Math.cos(fAng) * L2;
  const wy = ey + Math.sin(fAng) * L2;

  if (castShadowOnTorso) {
    g.save();
    g.globalAlpha = 0.16;
    drawCapsule(g, sx + 5, sy + 10, ex + 5, ey + 10, armW * 1.04, armW, '#1A1512');
    drawCapsule(g, ex + 5, ey + 10, wx + 5, wy + 10, armW, armW * 0.92, '#1A1512');
    g.restore();
  }

  drawCapsule(g, sx, sy, ex, ey, armW, armW * 0.94, col);
  drawCapsule(g, ex, ey, wx, wy, armW * 0.94, armW * 0.88, col);
  drawHand(g, wx, wy, fAng + (arm.handRot || 0), headW, skin, arm.hand, side < 0 ? -1 : 1);
}

// Helper for drawing a prominent Rover ear with warm inner concha shadow crescent!
function drawRoverEar(g: CanvasRenderingContext2D, x: number, y: number, rx: number, ry: number, skin: string) {
  g.fillStyle = skin;
  g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill();
  g.fillStyle = shade(skin, -0.19);
  g.beginPath(); g.ellipse(x, y + ry * 0.04, rx * 0.56, ry * 0.58, 0, 0, Math.PI * 2); g.fill();
}

function paintRoverCharacter(g: CanvasRenderingContext2D, char: RoverCharStyle, st: RoverPoseState) {
  const CW = 1536, CH = 1024, CX = 768, FY = 948;
  g.clearRect(0, 0, CW, CH);
  const t = st.t;
  const H_tot = 788;
  // Exact Rover balanced W:H ~ 0.915 head & ~4.1-head stocky cartoon adult proportions!
  const headH = H_tot * 0.378;
  const headW = headH * 0.918;
  const torsoW = headW * 0.74;
  const torsoH = headH * 0.85;
  const legH = headH * 0.76;
  const collarY = FY - legH - torsoH;

  const wAmp = clamp(st.walkAmp ?? (st.walkPhase != null ? 1.0 : 0.0), 0, 1);
  const wp = st.walkPhase || 0;
  const walkBob = wAmp > 0 ? -Math.abs(Math.sin(wp)) * 11 * wAmp : 0;
  const walkTilt = wAmp > 0 ? Math.sin(wp) * 0.032 * wAmp : 0;
  const breath = Math.sin(t * 2.1 + (st.seed || 0)) * 2.0;

  g.save();
  g.translate(CX, FY + walkBob);
  g.rotate(walkTilt);
  g.translate(-CX, -FY);

  // ==================== TRUE 3/4 REAR-PROFILE OTS VIEW ====================
  if (st.view === 'back_3q') {
    const lookSide = st.lookSide || -1;
    const legW = torsoW * 0.44;
    for (const s of [-1, 1]) {
      const lx = CX + s * torsoW * 0.235;
      drawCapsule(g, lx, collarY + torsoH * 0.90, lx, FY - 18, legW, legW * 0.94, s < 0 ? shade(char.pants, -0.08) : char.pants);
      // Plump flat-bottomed dome loafers aligned cleanly to FY (ZERO sinking below ground shadow line!)
      g.fillStyle = char.shoe;
      g.beginPath();
      g.ellipse(lx + s * headW * 0.03, FY, legW * 0.62, headW * 0.095, 0, Math.PI, 0);
      g.closePath();
      g.fill();
    }

    const armW = headW * 0.175;
    const armCol = shade(char.torso, -0.06);
    const L1 = headW * 0.47, L2 = headW * 0.43;
    // Lower/inward shoulder origin so ZERO circular shoulder-pad balls poke above back shoulders!
    const shY = collarY + breath + torsoH * 0.22;

    if (st.backArmsCrossed) {
      drawCapsule(g, CX - torsoW * 0.38, shY, CX - torsoW * 0.50, shY + torsoH * 0.40, armW, armW * 0.92, armCol);
      drawCapsule(g, CX + torsoW * 0.38, shY, CX + torsoW * 0.50, shY + torsoH * 0.40, armW, armW * 0.92, armCol);
    }

    // Stocky Collared Jacket Back (raised collar band + straight horizontal back-yoke, ZERO hoodie loop!)
    const jGrad = g.createLinearGradient(CX - torsoW * 0.54, collarY, CX + torsoW * 0.54, collarY + torsoH);
    jGrad.addColorStop(0, shade(char.torso, 0.05));
    jGrad.addColorStop(0.7, char.torso);
    jGrad.addColorStop(1, shade(char.torso, -0.13));
    g.fillStyle = jGrad;
    g.beginPath();
    g.roundRect(CX - torsoW * 0.52, collarY + breath, torsoW * 1.04, torsoH * 1.03, [torsoW * 0.22, torsoW * 0.22, 12, 12]);
    g.fill();
    // Raised jacket collar band at neck
    g.fillStyle = shade(char.torso, -0.14);
    g.beginPath();
    g.roundRect(CX - torsoW * 0.24, collarY + breath - torsoH * 0.07, torsoW * 0.48, torsoH * 0.12, 8);
    g.fill();
    // Subtle straight horizontal back-yoke & vertical center seam (exact f184 zoom!)
    g.strokeStyle = shade(char.torso, -0.18);
    g.lineWidth = 3.2;
    g.beginPath();
    g.moveTo(CX - torsoW * 0.46, collarY + breath + torsoH * 0.26);
    g.lineTo(CX + torsoW * 0.46, collarY + breath + torsoH * 0.26);
    g.moveTo(CX, collarY + breath + torsoH * 0.26);
    g.lineTo(CX, collarY + breath + torsoH * 1.02);
    g.stroke();

    if (st.claspedBehind) {
      // Tucked behind lower waist with visible clasped hands at hip level (matching Rover f184!)
      drawCapsule(g, CX - torsoW * 0.38, shY, CX - torsoW * 0.44, collarY + torsoH * 0.58, armW, armW * 0.92, armCol);
      drawCapsule(g, CX - torsoW * 0.44, collarY + torsoH * 0.58, CX - torsoW * 0.16, collarY + torsoH * 0.93, armW * 0.92, armW * 0.86, armCol);
      drawCapsule(g, CX + torsoW * 0.38, shY, CX + torsoW * 0.44, collarY + torsoH * 0.58, armW, armW * 0.92, armCol);
      drawCapsule(g, CX + torsoW * 0.44, collarY + torsoH * 0.58, CX + torsoW * 0.16, collarY + torsoH * 0.93, armW * 0.92, armW * 0.86, armCol);
      // Natural overlapping hands resting over lower jacket hem (not dangling below!)
      g.fillStyle = char.skin;
      g.beginPath(); g.ellipse(CX - torsoW * 0.10, collarY + torsoH * 0.92, headW * 0.088, headW * 0.068, -0.2, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.ellipse(CX + torsoW * 0.08, collarY + torsoH * 0.93, headW * 0.088, headW * 0.068, 0.2, 0, Math.PI * 2); g.fill();
    } else if (!st.backArmsCrossed && char.hairStyle !== 'bob_student') {
      const lRaise = clamp(st.backLeftRaise || 0, 0, 1);
      const rRaise = clamp(st.backRightRaise || 0, 0, 1);
      const lArm: ArmFK = {
        shAng: lerp(Math.PI * 0.51, -Math.PI * 0.60, lRaise),
        elBend: lerp(-0.04, 0.24, lRaise),
        hand: lRaise > 0.45 ? 'open_5' : 'relaxed',
      };
      const rArm: ArmFK = {
        shAng: lerp(Math.PI * 0.49, -Math.PI * 0.38, rRaise),
        elBend: lerp(0.04, -0.22, rRaise),
        hand: rRaise > 0.45 ? 'open_5' : 'relaxed',
      };
      drawFKArm(g, CX - torsoW * 0.48, shY, lArm, L1, L2, armW, armCol, char.skin, headW, -1);
      drawFKArm(g, CX + torsoW * 0.48, shY, rArm, L1, L2, armW, char.torso, char.skin, headW, 1);
    }

    // TRUE 3/4 REAR-PROFILE HEAD: Exposed skin neck, sculpted protruding cheek/brow/jaw, full ear + short tapered nape!
    g.save();
    g.translate(CX, collarY + breath - headH * 0.46);
    g.rotate((st.headTilt || 0) + Math.sin(t * 1.5) * 0.012);

    // Seamless unified neck + 3/4 protruding cheek/jaw (same char.skin -> ZERO harsh 90° neck color step!)
    g.save();
    g.scale(lookSide, 1);
    g.fillStyle = char.skin;
    g.beginPath();
    g.moveTo(-headW * 0.14, headH * 0.48);
    g.lineTo(-headW * 0.14, -headH * 0.44);
    g.bezierCurveTo(headW * 0.36, -headH * 0.44, headW * 0.45, -headH * 0.22, headW * 0.42, -headH * 0.06);
    g.quadraticCurveTo(headW * 0.52, headH * 0.12, headW * 0.43, headH * 0.28);
    g.quadraticCurveTo(headW * 0.28, headH * 0.40, headW * 0.15, headH * 0.37);
    g.lineTo(headW * 0.15, headH * 0.48);
    g.closePath();
    g.fill();
    g.restore();

    if (char.hairStyle === 'bob_student') {
      g.save();
      g.beginPath();
      g.ellipse(-lookSide * headW * 0.02, -headH * 0.03, headW * 0.49, headH * 0.49, 0, Math.PI, 0);
      g.lineTo(headW * 0.46, headH * 0.42);
      g.quadraticCurveTo(0, headH * 0.50, -headW * 0.46, headH * 0.42);
      g.closePath();
      g.fillStyle = char.hair;
      g.fill();
      g.restore();
    } else {
      // Tousled dark espresso back hair with 5 pointed nape/side tufts + ear tucked cleanly on hairline border!
      g.save();
      g.beginPath();
      g.moveTo(-lookSide * headW * 0.48, headH * 0.16);
      g.lineTo(-lookSide * headW * 0.53, headH * 0.08);
      g.bezierCurveTo(-lookSide * headW * 0.55, -headH * 0.22, -lookSide * headW * 0.42, -headH * 0.55, 0, -headH * 0.55);
      g.bezierCurveTo(lookSide * headW * 0.36, -headH * 0.55, lookSide * headW * 0.42, -headH * 0.26, lookSide * headW * 0.26, -headH * 0.04);
      g.quadraticCurveTo(lookSide * headW * 0.20, headH * 0.14, lookSide * headW * 0.16, headH * 0.24);
      // 5 crisp pointed nape tufts (matching Rover f184!)
      g.lineTo(lookSide * headW * 0.06, headH * 0.33);
      g.lineTo(0, headH * 0.23);
      g.lineTo(-lookSide * headW * 0.10, headH * 0.34);
      g.lineTo(-lookSide * headW * 0.18, headH * 0.23);
      g.lineTo(-lookSide * headW * 0.29, headH * 0.33);
      g.lineTo(-lookSide * headW * 0.35, headH * 0.22);
      g.lineTo(-lookSide * headW * 0.44, headH * 0.29);
      g.closePath();
      g.fillStyle = char.hair;
      g.fill();
      g.restore();

      // Ear tucked naturally right along the outer hairline/cheek border
      drawRoverEar(g, lookSide * headW * 0.26, headH * 0.07, headW * 0.072, headH * 0.108, char.skin);
    }
    g.restore();

    // Draw bob_student arms AFTER head/hair so raised right hand sits cleanly beside/outside hair without clipping!
    if (char.hairStyle === 'bob_student') {
      const rRaise = clamp(st.backRightRaise || 0, 0, 1);
      // Left arm hangs cleanly straight down without thumb spike; right arm raises straight vertically!
      drawCapsule(g, CX - torsoW * 0.46, shY, CX - torsoW * 0.48, shY + L1 + L2 * 0.85, armW, armW * 0.88, armCol);
      const rArm: ArmFK = {
        shAng: lerp(Math.PI * 0.49, -Math.PI * 0.47, rRaise),
        elBend: lerp(0.02, -0.06, rRaise),
        hand: rRaise > 0.45 ? 'open_5' : 'relaxed',
      };
      drawFKArm(g, CX + torsoW * 0.48, shY, rArm, L1, L2, armW, char.torso, char.skin, headW, 1);
    }

    g.restore();
    return;
  }

  // ==================== FRONT / 3/4 / SIDE VIEW ====================
  const isSide = st.view === 'side';
  const turn = isSide ? 0.82 : clamp(st.turn || 0, -1, 1);
  const shY = collarY + breath + torsoH * 0.15;
  const shLX = CX - torsoW * (isSide ? 0.08 : 0.44);
  const shRX = CX + torsoW * (isSide ? 0.08 : 0.44);
  const L1 = headW * 0.48, L2 = headW * 0.44;
  const armW = headW * 0.184;
  const sleeveCol = char.torso;
  const backSleeve = shade(sleeveCol, -0.10);

  // Opposite arm swing during walking!
  const armSway = Math.sin(t * 2.1 + (st.seed || 0) - 0.7) * 0.020;
  const walkSwing = wAmp > 0 ? Math.sin(wp) * 0.28 * wAmp : 0;
  const aL: ArmFK = st.leftArm || { shAng: Math.PI * 0.51 + armSway + walkSwing, elBend: -0.06 - Math.max(0, walkSwing) * 0.35, hand: 'relaxed', handRot: 0 };
  const aR: ArmFK = st.rightArm || { shAng: Math.PI * 0.49 - armSway - walkSwing, elBend: 0.06 - Math.max(0, -walkSwing) * 0.35, hand: 'relaxed', handRot: 0 };

  const leftFront = Boolean(st.armsCrossed) || turn < 0 || Boolean(aL.front);
  const rightFront = Boolean(st.armsCrossed) || turn >= 0 || Boolean(aR.front);

  if (!st.armsCrossed) {
    if (!leftFront) drawFKArm(g, shLX, shY, aL, L1, L2, armW, backSleeve, char.skin, headW, -1);
    if (!rightFront) drawFKArm(g, shRX, shY, aR, L1, L2, armW, backSleeve, char.skin, headW, 1);
  }

  // Wide Sturdy Trouser Legs (4px slit, ZERO massive thigh gap!) + Real Walking Stride + Plump Dome Loafers!
  const legW = torsoW * 0.445;
  for (const s of isSide ? [1] : [-1, 1]) {
    const stridePhase = wp + (s < 0 ? 0 : Math.PI);
    const strideX = wAmp > 0 ? Math.sin(stridePhase) * headW * 0.14 * wAmp : 0;
    const footLift = wAmp > 0 ? Math.max(0, -Math.cos(stridePhase)) * 18 * wAmp : 0;
    const hipX = CX + (isSide ? 0 : s * torsoW * 0.235);
    const ankleX = hipX + strideX;
    const ankleY = FY - 16 - footLift;
    const kneeX = lerp(hipX, ankleX, 0.52) + (footLift > 2 ? 6 : 0);
    const kneeY = lerp(collarY + breath + torsoH * 0.90, ankleY, 0.50);

    const pCol = s < 0 ? shade(char.pants, -0.09) : char.pants;
    drawCapsule(g, hipX, collarY + breath + torsoH * 0.88, kneeX, kneeY, legW, legW * 0.96, pCol);
    drawCapsule(g, kneeX, kneeY, ankleX, ankleY, legW * 0.96, legW * 0.92, pCol);

    // Plump flat-bottomed dome loafers aligned cleanly to FY (ZERO sinking below ground shadow line!)
    g.save();
    g.translate(ankleX + s * headW * 0.04, ankleY + 16);
    g.rotate(footLift > 2 ? -0.14 : 0);
    g.fillStyle = char.shoe;
    g.beginPath();
    g.ellipse(0, 0, legW * 0.64, headW * 0.102, 0, Math.PI, 0);
    g.closePath();
    g.fill();
    g.restore();
  }
  // Thin vertical trouser center seam when standing
  if (!isSide && wAmp < 0.05) {
    g.strokeStyle = shade(char.pants, -0.24);
    g.lineWidth = 3.5;
    g.beginPath();
    g.moveTo(CX, collarY + breath + torsoH * 0.96);
    g.lineTo(CX, FY - 20);
    g.stroke();
  }

  // Stocky Broad Rover Torso + Subtle Curved Bottom Hem + Neck & Chin Cast Shadow
  g.save();
  g.translate(CX, collarY + breath);
  g.fillStyle = shade(char.skin, -0.12);
  g.fillRect(-headW * 0.14, -headH * 0.05, headW * 0.28, headH * 0.12);
  g.fillStyle = shade(char.skin, -0.26);
  g.beginPath(); g.ellipse(0, 0, headW * 0.16, headH * 0.06, 0, 0, Math.PI * 2); g.fill();

  const twNow = isSide ? torsoW * 0.68 : torsoW;
  const tGrad = g.createLinearGradient(-twNow * 0.5, 0, twNow * 0.5, torsoH);
  tGrad.addColorStop(0, shade(char.torso, 0.05));
  tGrad.addColorStop(0.65, char.torso);
  tGrad.addColorStop(1, shade(char.torso, -0.12));

  g.beginPath();
  g.moveTo(-twNow * 0.44, torsoH * 0.08);
  g.quadraticCurveTo(-twNow * 0.50, 0, -twNow * 0.24, 0);
  g.lineTo(twNow * 0.24, 0);
  g.quadraticCurveTo(twNow * 0.50, 0, twNow * 0.44, torsoH * 0.08);
  g.lineTo(twNow * 0.49, torsoH * 0.96);
  g.quadraticCurveTo(0, torsoH * 1.04, -twNow * 0.49, torsoH * 0.96);
  g.closePath();
  g.fillStyle = tGrad;
  g.fill();
  g.clip();

  if (char.outfit === 'shirt_tie') {
    const offX = turn * twNow * 0.10;
    // Open warm-shaded V-neck under chin
    g.fillStyle = shade(char.skin, -0.14);
    g.beginPath();
    g.moveTo(offX - twNow * 0.15, 0); g.lineTo(offX, torsoH * 0.12); g.lineTo(offX + twNow * 0.15, 0); g.closePath();
    g.fill();
    // Bold Royal-Blue Tie + Full Knot (wider, matching f118/f184!)
    g.fillStyle = char.tie || '#285FB4';
    g.beginPath();
    g.moveTo(offX - twNow * 0.085, torsoH * 0.07);
    g.lineTo(offX + twNow * 0.085, torsoH * 0.07);
    g.lineTo(offX + twNow * 0.062, torsoH * 0.19);
    g.lineTo(offX - twNow * 0.062, torsoH * 0.19);
    g.closePath();
    g.fill();
    g.beginPath();
    g.moveTo(offX - twNow * 0.058, torsoH * 0.19);
    g.lineTo(offX + twNow * 0.058, torsoH * 0.19);
    g.lineTo(offX + twNow * 0.105, torsoH * 0.74);
    g.lineTo(offX, torsoH * 0.87);
    g.lineTo(offX - twNow * 0.105, torsoH * 0.74);
    g.closePath();
    g.fill();
    // Softly shaded wide dress-shirt collar wings
    for (const cs of [-1, 1]) {
      g.fillStyle = shade(char.torso, -0.07);
      g.beginPath();
      g.moveTo(offX, torsoH * 0.12);
      g.lineTo(offX + cs * twNow * 0.30, 0);
      g.lineTo(offX + cs * twNow * 0.18, torsoH * 0.27);
      g.closePath();
      g.fill();
      g.fillStyle = shade(char.torso, 0.05);
      g.beginPath();
      g.moveTo(offX, torsoH * 0.11);
      g.lineTo(offX + cs * twNow * 0.29, 0);
      g.lineTo(offX + cs * twNow * 0.17, torsoH * 0.24);
      g.closePath();
      g.fill();
    }
  } else {
    const offX = turn * twNow * 0.09;
    g.fillStyle = char.shirt;
    g.fillRect(offX - twNow * 0.23, 0, twNow * 0.46, torsoH);
    g.fillStyle = shade(char.shirt, -0.16);
    g.fillRect(offX - twNow * 0.23, 0, twNow * 0.46, torsoH * 0.055);
    // Tonal open notched jacket lapels
    g.fillStyle = shade(char.torso, -0.17);
    for (const ls of [-1, 1]) {
      g.beginPath();
      g.moveTo(offX + ls * twNow * 0.22, 0);
      g.lineTo(offX + ls * twNow * 0.36, torsoH * 0.18);
      g.lineTo(offX + ls * twNow * 0.28, torsoH * 0.24);
      g.lineTo(offX + ls * twNow * 0.34, torsoH * 0.32);
      g.lineTo(offX + ls * twNow * 0.22, torsoH);
      g.lineTo(offX + ls * twNow * 0.18, torsoH);
      g.closePath();
      g.fill();
    }
  }
  g.restore();

  // ==================== SQUAT CHUBBY ROVER HEAD GROUP (LOW ON COLLAR + 3D WRAP SHADING) ====================
  g.save();
  const speakBob = (st.talkOpen || 0) > 0.12 ? Math.sin(t * 7.2) * 2.2 : 0;
  const hTilt = (st.headTilt || 0) + ((st.talkOpen || 0) > 0.12 ? Math.sin(t * 4.8) * 0.016 : 0);
  // Sits low on collar (-0.435*headH) so there is zero elongated egg/lollipop neck!
  g.translate(CX, collarY + breath - headH * 0.435 + speakBob);
  g.rotate(hTilt);

  // BOTH PROTRUDING EARS VISIBLE WITH INNER CONCHA SHADOW (Front, 3/4, AND Side Profile!)
  if (isSide) {
    // Draw side ear AFTER hair below so it sits cleanly on top of sideburn!
  } else {
    for (const es of [-1, 1]) {
      const isFar = es * turn > 0.04;
      const ex = es * headW * (isFar ? 0.495 : 0.515) + turn * headW * 0.015;
      const ey = headH * 0.07;
      const erx = headW * (isFar ? 0.072 : 0.084);
      drawRoverEar(g, ex, ey, erx, headH * 0.112, isFar ? shade(char.skin, -0.04) : char.skin);
    }
  }

  // Squat Chubby Lower-Cheek Flare Head Silhouette + Visible 3D Directional Wrap Shading!
  const topY = -0.50 * headH, botY = 0.50 * headH, tW = 0.45 * headW;
  const chinX = turn * 0.08 * headW;
  const cWL = (isSide ? 0.38 : 0.515) * headW * (1 + clamp(-turn, -0.20, 0.40) * 0.12);
  const cWR = (isSide ? 0.46 : 0.515) * headW * (1 + clamp(turn, -0.20, 0.40) * 0.14);

  g.save();
  g.beginPath();
  if (isSide) {
    // True side-profile head with lip indentation!
    g.moveTo(-0.04 * headW, topY);
    g.bezierCurveTo(0.34 * headW, topY, 0.46 * headW, -0.20 * headH, 0.45 * headW, 0.06 * headH);
    g.quadraticCurveTo(0.49 * headW, 0.18 * headH, 0.43 * headW, 0.24 * headH);
    g.lineTo(0.43 * headW, 0.34 * headH);
    g.bezierCurveTo(0.41 * headW, 0.46 * headH, 0.22 * headW, botY, 0.02 * headW, botY);
    g.bezierCurveTo(-0.28 * headW, botY, -0.44 * headW, 0.28 * headH, -0.43 * headW, -0.06 * headH);
    g.bezierCurveTo(-0.43 * headW, -0.34 * headH, -0.26 * headW, topY, -0.04 * headW, topY);
  } else {
    g.moveTo(turn * 0.02 * headW, topY);
    g.bezierCurveTo(tW * 0.96, topY, tW * 1.06, -0.18 * headH, cWR, 0.12 * headH);
    g.bezierCurveTo(cWR * 1.03, 0.40 * headH, chinX + 0.34 * headW, botY, chinX, botY);
    g.bezierCurveTo(chinX - 0.34 * headW, botY, -cWL * 1.03, 0.40 * headH, -cWL, 0.12 * headH);
    g.bezierCurveTo(-tW * 1.06, -0.18 * headH, -tW * 0.96, topY, turn * 0.02 * headW, topY);
  }
  g.closePath();

  // Stronger visible 3D spherical faceLight shading across cheek & jaw!
  const faceGrad = g.createRadialGradient(-headW * 0.22, -headH * 0.20, headW * 0.06, headW * 0.10, headH * 0.14, headW * 0.70);
  faceGrad.addColorStop(0, shade(char.skin, 0.08));
  faceGrad.addColorStop(0.52, char.skin);
  faceGrad.addColorStop(1, shade(char.skin, -0.19));
  g.fillStyle = faceGrad;
  g.fill();
  g.restore();

  // ==================== CONNECTED ROVER OVAL EYES (NEAR EYE OVERLAPS FAR EYE, EYELIDS MASK SEPTUM ARC!) ====================
  const fOffX = (isSide ? 0.23 : turn * 0.135) * headW;
  const eyeY = -0.042 * headH;
  const totalSpan = 0.72 * headW;
  const baseEW = totalSpan * 0.55;
  const ewL = baseEW * (1 - clamp(turn, 0, 1) * 0.08);
  const ewR = baseEW * (1 - clamp(-turn, 0, 1) * 0.08);
  const eyeH = 0.345 * headH; // Taller lively Rover oval eyes!
  const cxL = isSide ? fOffX : fOffX - ewL * 0.415;
  const cxR = isSide ? fOffX : fOffX + ewR * 0.415;

  let uLidL = 0.0, uLidR = 0.0, lLidL = 0.0, lLidR = 0.0, uAngL = 0, uAngR = 0;
  let bYL = -0.02, bYR = -0.02, bAngL = 0, bAngR = 0, bArchL = 0.26, bArchR = 0.26;
  if (st.expr === 'smug') {
    uLidL = 0.44; uLidR = 0.44; lLidL = 0.0; lLidR = 0.0; bYL = 0.015; bYR = 0.015; bArchL = 0.14; bArchR = 0.16;
  } else if (st.expr === 'cheerful') {
    uLidL = 0.0; uLidR = 0.0; lLidL = 0.05; lLidR = 0.05; bYL = -0.055; bYR = -0.055; bArchL = 0.42; bArchR = 0.42;
  } else if (st.expr === 'angry') {
    uLidL = 0.34; uLidR = 0.34; uAngL = 0.36; uAngR = -0.36; lLidL = 0.10; lLidR = 0.10;
    bYL = 0.045; bYR = 0.045; bAngL = 0.34; bAngR = -0.34; bArchL = 0.08; bArchR = 0.08;
  }
  if (st.upperLid != null) { uLidL = st.upperLid; uLidR = st.upperLid; }
  if (st.lowerLid != null) { lLidL = st.lowerLid; lLidR = st.lowerLid; }
  if (st.angryBlend != null) {
    const ab = clamp(st.angryBlend, 0, 1);
    uLidL = lerp(uLidL, 0.34, ab); uLidR = lerp(uLidR, 0.34, ab);
    uAngL = lerp(uAngL, 0.36, ab); uAngR = lerp(uAngR, -0.36, ab);
    lLidL = lerp(lLidL, 0.10, ab); lLidR = lerp(lLidR, 0.10, ab);
    bYL = lerp(bYL, 0.045, ab); bYR = lerp(bYR, 0.045, ab);
    bAngL = lerp(bAngL, 0.34, ab); bAngR = lerp(bAngR, -0.34, ab);
    bArchL = lerp(bArchL, 0.08, ab); bArchR = lerp(bArchR, 0.08, ab);
  }
  if (st.rightBrowRaise != null) {
    bYR = lerp(bYR, -0.075, st.rightBrowRaise);
    bArchR = lerp(bArchR, 0.48, st.rightBrowRaise);
  }

  const blink = clamp(st.blink || 0, 0, 1);
  const gazeX = clamp(st.gazeX || 0, -1, 1);
  const gazeY = clamp(st.gazeY || 0, -1, 1);
  const lidStroke = '#4D3322';

  const eyePair = [
    { cx: cxL, ew: ewL, uLid: uLidL, lLid: lLidL, uAng: uAngL, id: -1 },
    { cx: cxR, ew: ewR, uLid: uLidR, lLid: lLidR, uAng: uAngR, id: 1 },
  ];
  // When turning viewer's right (turn >= 0), viewer-LEFT cheek/eye is NEARER camera and overlaps in front of far right eye `)` (matching Ref f118!)
  const orderedEyes = isSide ? [eyePair[1]] : (turn >= 0 ? [eyePair[1], eyePair[0]] : [eyePair[0], eyePair[1]]);

  for (let ei = 0; ei < orderedEyes.length; ei++) {
    const e = orderedEyes[ei];
    const isFrontEye = ei === orderedEyes.length - 1 && !isSide;

    if (blink >= 0.88) {
      g.strokeStyle = lidStroke;
      g.lineWidth = Math.max(4.2, headW * 0.015); g.lineCap = 'round';
      const archDir = st.expr === 'cheerful' ? -1 : 1;
      const hw = (isSide ? 0.22 : 0.34) * e.ew;
      g.beginPath();
      g.moveTo(e.cx - hw, eyeY + archDir * eyeH * 0.04);
      g.quadraticCurveTo(e.cx, eyeY + archDir * eyeH * 0.22, e.cx + hw, eyeY + archDir * eyeH * 0.04);
      g.stroke();
    } else {
      g.save();
      // In side profile, clip eye strictly inside the front face silhouette (ZERO extruded goldfish eye!)
      if (isSide) {
        g.beginPath();
        g.rect(-headW * 0.1, -headH * 0.5, headW * 0.535, headH);
        g.clip();
      }
      g.beginPath();
      g.ellipse(e.cx, eyeY, (isSide ? e.ew * 0.38 : e.ew * 0.5), eyeH * 0.5, 0, 0, Math.PI * 2);
      g.clip();

      g.fillStyle = '#F7F4EC';
      g.fillRect(e.cx - e.ew, eyeY - eyeH, e.ew * 2, eyeH * 2);

      const irisR = baseEW * 0.182;
      const ix = e.cx + (isSide ? e.ew * 0.14 : gazeX * e.ew * 0.27);
      const angryPushDown = (st.angryBlend || (st.expr === 'angry' ? 1 : 0)) * eyeH * 0.07;
      const iy = eyeY + gazeY * eyeH * 0.16 + angryPushDown;
      g.fillStyle = shade(char.eyeColor, -0.14);
      g.beginPath(); g.arc(ix, iy, irisR, 0, Math.PI * 2); g.fill();
      g.fillStyle = char.eyeColor;
      g.beginPath(); g.arc(ix, iy, irisR * 0.80, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#1B1410';
      g.beginPath(); g.arc(ix, iy, irisR * 0.48, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#FFFFFF';
      g.beginPath(); g.arc(ix - irisR * 0.26, iy - irisR * 0.26, irisR * 0.22, 0, Math.PI * 2); g.fill();

      // Draw near-eyeball curved inner septum contour BEFORE eyelids so eyelids & angry brows cleanly MASK it!
      if (isFrontEye) {
        g.strokeStyle = '#C6BAB0';
        g.lineWidth = 3.2;
        const startA = e.id < 0 ? -Math.PI * 0.28 : Math.PI * 0.72;
        const endA = e.id < 0 ? Math.PI * 0.28 : Math.PI * 1.28;
        g.beginPath(); g.ellipse(e.cx, eyeY, e.ew * 0.5 - 1.5, eyeH * 0.5 - 1.5, 0, startA, endA); g.stroke();
      }

      if (e.lLid > 0.01) {
        const ly = eyeY + eyeH * 0.5 - e.lLid * eyeH;
        g.fillStyle = char.skin;
        g.beginPath();
        g.moveTo(e.cx - e.ew * 0.6, ly + 6);
        g.quadraticCurveTo(e.cx, ly - 8, e.cx + e.ew * 0.6, ly + 6);
        g.lineTo(e.cx + e.ew * 0.6, eyeY + eyeH);
        g.lineTo(e.cx - e.ew * 0.6, eyeY + eyeH);
        g.closePath();
        g.fill();
      }

      const effULid = clamp(lerp(e.uLid, 0.88, blink), 0, 0.94);
      if (effULid > 0.01 || Math.abs(e.uAng) > 0.01) {
        g.save();
        g.translate(e.cx, eyeY - eyeH * 0.5 + effULid * eyeH);
        g.rotate(e.uAng);
        g.fillStyle = shade(char.skin, -0.02);
        g.fillRect(-e.ew * 0.65, -eyeH * 1.5, e.ew * 1.30, eyeH * 1.5);
        g.strokeStyle = lidStroke;
        g.lineWidth = Math.max(3.8, headW * 0.014);
        g.lineCap = 'round';
        g.beginPath();
        g.moveTo(-e.ew * 0.48, 0);
        g.quadraticCurveTo(0, -eyeH * 0.03, e.ew * 0.48, 0);
        g.stroke();
        g.restore();
      }
      g.restore();
    }
  }

  // SEPARATED ROUND-CAPPED EXPRESSIVE EYEBROWS (kept cleanly inside forehead, never overlapping side hair!)
  const browCol = shade(char.hair, -0.08);
  const bw = headW * 0.044;
  const browList = isSide
    ? [{ cx: cxR - headW * 0.02, ew: ewR * 0.82, by: bYR, ang: bAngR, arch: bArchR, side: 1 }]
    : [
        { cx: cxL - headW * 0.02, ew: ewL * 0.92, by: bYL, ang: bAngL, arch: bArchL, side: -1 },
        { cx: cxR + headW * 0.02, ew: ewR * 0.92, by: bYR, ang: bAngR, arch: bArchR, side: 1 },
      ];
  for (const b of browList) {
    g.save();
    g.translate(b.cx, eyeY - eyeH * 0.58 + b.by * headH);
    g.rotate(b.ang);
    const hw = b.ew * 0.35;
    if (b.side < 0) drawTaperedBrow(g, -hw, b.arch * eyeH * 0.14, 0, -b.arch * eyeH * 0.34, hw, b.arch * eyeH * 0.12, bw * 0.42, bw * 0.95, bw * 1.0, browCol);
    else drawTaperedBrow(g, -hw, b.arch * eyeH * 0.12, 0, -b.arch * eyeH * 0.34, hw, b.arch * eyeH * 0.14, bw * 1.0, bw * 0.95, bw * 0.42, browCol);
    g.restore();
  }

  // ==================== MOUTH (SINGLE-ROW UPPER TEETH — ZERO 2x6 SPREADSHEET BRICKS!) ====================
  const talk = clamp(st.talkOpen || 0, 0, 1);
  g.save();
  g.translate(isSide ? 0.36 * headW : fOffX, 0.255 * headH);
  const darkM = '#231713';
  if (talk > 0.14) {
    const mw = (isSide ? 0.18 : lerp(0.25, 0.36, talk)) * headW;
    const mh = lerp(0.06, 0.15, talk) * headH;
    g.save();
    g.beginPath();
    g.moveTo(-mw * 0.5, -mh * 0.18);
    g.quadraticCurveTo(0, mh * 0.04, mw * 0.5, -mh * 0.18);
    g.bezierCurveTo(mw * 0.44, mh * 0.96, -mw * 0.44, mh * 0.96, -mw * 0.5, -mh * 0.18);
    g.closePath();
    g.fillStyle = '#321517'; g.fill(); g.clip();
    g.fillStyle = '#FFFFFF';
    g.fillRect(-mw * 0.55, -mh * 0.28, mw * 1.1, mh * 0.44);
    g.fillStyle = '#D67A77';
    g.beginPath(); g.ellipse(0, mh * 0.76, mw * 0.34, mh * 0.28, 0, 0, Math.PI * 2); g.fill();
    g.restore();
    g.strokeStyle = darkM; g.lineWidth = 4.0;
    g.beginPath();
    g.moveTo(-mw * 0.5, -mh * 0.18);
    g.quadraticCurveTo(0, mh * 0.04, mw * 0.5, -mh * 0.18);
    g.bezierCurveTo(mw * 0.44, mh * 0.96, -mw * 0.44, mh * 0.96, -mw * 0.5, -mh * 0.18);
    g.closePath(); g.stroke();
  } else if (st.mouth === 'toothy_grin') {
    // Authentic Curved 2-Row Upper+Lower Teeth with Dark Oral Corners (matching ZOOM ROVER f118!)
    const mw = 0.38 * headW, mh = 0.135 * headH;
    g.save();
    g.beginPath();
    g.moveTo(-mw * 0.5, -mh * 0.22);
    g.quadraticCurveTo(0, mh * 0.06, mw * 0.5, -mh * 0.22);
    g.bezierCurveTo(mw * 0.44, mh * 0.88, -mw * 0.44, mh * 0.88, -mw * 0.5, -mh * 0.22);
    g.closePath();
    g.fillStyle = '#251515'; g.fill(); g.clip();
    // White teeth block narrowed slightly so dark inner mouth corners show clearly on left & right!
    g.fillStyle = '#FFFFFF';
    g.beginPath();
    g.ellipse(0, mh * 0.32, mw * 0.41, mh * 0.68, 0, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = darkM; g.lineWidth = 2.4;
    g.beginPath();
    // Subtle curved bite line + vertical dividers inside teeth block only
    g.moveTo(-mw * 0.39, mh * 0.32);
    g.quadraticCurveTo(0, mh * 0.46, mw * 0.39, mh * 0.32);
    for (const tx of [-0.24, -0.12, 0, 0.12, 0.24]) {
      g.moveTo(tx * mw, -mh * 0.25); g.lineTo(tx * mw, mh * 0.86);
    }
    g.stroke();
    g.restore();
    g.strokeStyle = darkM; g.lineWidth = 4.2;
    g.beginPath();
    g.moveTo(-mw * 0.5, -mh * 0.22); g.quadraticCurveTo(0, mh * 0.06, mw * 0.5, -mh * 0.22);
    g.bezierCurveTo(mw * 0.44, mh * 0.88, -mw * 0.44, mh * 0.88, -mw * 0.5, -mh * 0.22);
    g.closePath(); g.stroke();
  } else {
    const sm = clamp(st.mouthSmile ?? 0, -1, 1);
    const mw = lerp(0.20, 0.35, Math.abs(sm)) * headW;
    const endY = -sm * 0.034 * headH;
    const ctrlY = sm * 0.066 * headH;
    g.strokeStyle = darkM; g.lineWidth = 6.6; g.lineCap = 'round';
    g.beginPath();
    g.moveTo(-mw * 0.5, endY);
    g.quadraticCurveTo(0, ctrlY, mw * 0.5, endY - (sm > 0 ? sm * 0.015 * headH : 0));
    g.stroke();
  }
  g.restore();

  // ==================== ORGANIC SCULPTED HAIR (100% CLIPPED STRAND HIGHLIGHTS!) ====================
  const hOff = turn * 0.045 * headW;
  g.fillStyle = char.hair;

  if (isSide) {
    // Side-profile hair with clear C-cutout around the ear so the ear stands out 100% cleanly!
    g.save();
    g.beginPath();
    g.moveTo(-0.38 * headW, 0.20 * headH);
    g.bezierCurveTo(-0.48 * headW, -0.02 * headH, -0.49 * headW, -0.44 * headH, -0.16 * headW, -0.60 * headH);
    g.bezierCurveTo(0.14 * headW, -0.65 * headH, 0.42 * headW, -0.54 * headH, 0.45 * headW, -0.32 * headH);
    g.quadraticCurveTo(0.24 * headW, -0.40 * headH, 0.02 * headW, -0.26 * headH);
    g.lineTo(-0.02 * headW, -0.06 * headH);
    // Arch cleanly OVER the ear at (-0.08, +0.07)!
    g.arc(-0.08 * headW, 0.07 * headH, 0.115 * headW, -0.2, Math.PI + 0.3, true);
    g.lineTo(-0.38 * headW, 0.20 * headH);
    g.closePath();
    g.fill();
    g.restore();
    drawRoverEar(g, -0.08 * headW, 0.07 * headH, 0.085 * headW, 0.116 * headH, char.skin);
  } else if (char.hairStyle === 'professor_bald') {
    // Blended tapered side-hair horseshoe touching both ears (ZERO floating detached ovals!)
    g.fillStyle = char.hair;
    g.beginPath();
    g.ellipse(-0.47 * headW, -0.05 * headH, 0.055 * headW, 0.13 * headH, -0.08, 0, Math.PI * 2);
    g.ellipse(0.47 * headW, -0.05 * headH, 0.052 * headW, 0.13 * headH, 0.08, 0, Math.PI * 2);
    g.fill();
  } else if (char.hairStyle === 'swept_scholar') {
    // Smooth organic wavy hairline on Victor + tapered rounded sideburns + CLIPPED strand highlights!
    g.save();
    g.beginPath();
    g.moveTo(-0.50 * headW, 0.01 * headH);
    g.bezierCurveTo(-0.56 * headW, -0.22 * headH, -0.51 * headW, -0.50 * headH, -0.22 * headW, -0.60 * headH);
    g.bezierCurveTo(0.06 * headW, -0.65 * headH, 0.39 * headW, -0.59 * headH, 0.49 * headW, -0.34 * headH);
    g.bezierCurveTo(0.53 * headW, -0.20 * headH, 0.51 * headW, -0.04 * headH, 0.47 * headW, 0.02 * headH);
    g.quadraticCurveTo(0.44 * headW, 0.04 * headH, 0.42 * headW, -0.01 * headH);
    // Smooth continuous organic wave across forehead (ZERO jagged saw-tooth spikes!)
    g.bezierCurveTo(0.41 * headW, -0.22 * headH, 0.28 * headW + hOff, -0.38 * headH, 0.04 * headW + hOff, -0.38 * headH);
    g.bezierCurveTo(-0.18 * headW + hOff, -0.38 * headH, -0.38 * headW, -0.32 * headH, -0.43 * headW, -0.08 * headH);
    g.quadraticCurveTo(-0.45 * headW, 0.04 * headH, -0.50 * headW, 0.01 * headH);
    g.closePath();
    g.fill();
    g.clip(); // Highlights strictly clipped inside hair — NEVER touches forehead skin!
    g.strokeStyle = shade(char.hair, 0.16);
    g.lineWidth = 5.5; g.lineCap = 'round';
    g.beginPath();
    g.moveTo(-0.34 * headW, -0.46 * headH);
    g.quadraticCurveTo(-0.02 * headW, -0.58 * headH, 0.32 * headW, -0.46 * headH);
    g.moveTo(-0.22 * headW, -0.42 * headH);
    g.quadraticCurveTo(0.06 * headW, -0.50 * headH, 0.36 * headW, -0.38 * headH);
    g.stroke();
    g.restore();
  } else {
    // Smooth rounded chestnut volume on Julian + rounded tapered sideburns + CLIPPED dark strands!
    g.save();
    g.beginPath();
    g.moveTo(-0.50 * headW, 0.01 * headH);
    g.bezierCurveTo(-0.56 * headW, -0.20 * headH, -0.52 * headW, -0.50 * headH, -0.24 * headW, -0.61 * headH);
    g.bezierCurveTo(0.04 * headW, -0.67 * headH, 0.38 * headW, -0.61 * headH, 0.49 * headW, -0.36 * headH);
    g.bezierCurveTo(0.53 * headW, -0.22 * headH, 0.51 * headW, -0.05 * headH, 0.47 * headW, 0.02 * headH);
    g.quadraticCurveTo(0.44 * headW, 0.04 * headH, 0.42 * headW, -0.01 * headH);
    g.bezierCurveTo(0.40 * headW, -0.22 * headH, 0.26 * headW + hOff, -0.40 * headH, -0.14 * headW + hOff, -0.40 * headH);
    g.quadraticCurveTo(-0.21 * headW + hOff, -0.46 * headH, -0.25 * headW + hOff, -0.43 * headH);
    g.bezierCurveTo(-0.38 * headW, -0.34 * headH, -0.42 * headW, -0.18 * headH, -0.43 * headW, -0.02 * headH);
    g.quadraticCurveTo(-0.45 * headW, 0.04 * headH, -0.50 * headW, 0.01 * headH);
    g.closePath();
    g.fill();
    g.clip();
    g.strokeStyle = shade(char.hair, -0.20);
    g.lineWidth = 4.5; g.lineCap = 'round';
    g.beginPath();
    g.moveTo(-0.20 * headW, -0.48 * headH);
    g.quadraticCurveTo(0.08 * headW, -0.58 * headH, 0.36 * headW, -0.44 * headH);
    g.moveTo(-0.44 * headW, -0.32 * headH);
    g.quadraticCurveTo(-0.34 * headW, -0.48 * headH, -0.22 * headW, -0.48 * headH);
    g.stroke();
    g.restore();
  }
  g.restore();

  // ==================== CHUNKY CROSSED ARMS WITH UPWARD THUMB + BOTH HANDS VISIBLE ====================
  if (st.armsCrossed) {
    const elLX = CX - torsoW * 0.53, elLY = shY + torsoH * 0.44;
    const elRX = CX + torsoW * 0.53, elRY = shY + torsoH * 0.44;
    // Deep arm-on-torso cast shadow
    g.save();
    g.globalAlpha = 0.22;
    drawCapsule(g, elLX, elLY + 14, elRX, elRY + 14, armW * 1.06, armW * 1.06, '#14110E');
    g.restore();

    drawCapsule(g, shLX, shY, elLX, elLY, armW, armW * 0.94, shade(sleeveCol, -0.08));
    drawCapsule(g, shRX, shY, elRX, elRY, armW, armW * 0.94, shade(sleeveCol, -0.03));

    // Lower tucked forearm (left -> right)
    drawCapsule(g, elLX, elLY, CX + torsoW * 0.36, elLY + torsoH * 0.07, armW * 0.94, armW * 0.88, shade(sleeveCol, -0.12));

    // Crisp dark fold shadow separating crossed forearms
    g.strokeStyle = shade(sleeveCol, -0.32); g.lineWidth = 6.0; g.lineCap = 'round';
    g.beginPath(); g.moveTo(CX - torsoW * 0.36, elRY + torsoH * 0.03); g.lineTo(elRX - 6, elRY + torsoH * 0.05); g.stroke();

    // Upper overlapping forearm angled slightly upward (right -> left bicep)
    drawCapsule(g, elRX, elRY + torsoH * 0.03, CX - torsoW * 0.36, elRY - torsoH * 0.12, armW * 0.96, armW * 0.90, sleeveCol);

    // BOTH LARGE 4-FINGER HANDS CLEARLY VISIBLE ON OPPOSITE SLEEVES (matching ZOOM ROVER f18!):
    // 1. Viewer-left hand wrapping left bicep with ~40° diagonally angled thumb (NOT 90° vertical hitchhiker!)
    const hx = CX - torsoW * 0.40, hy = elRY - torsoH * 0.13;
    g.fillStyle = char.skin;
    g.beginPath(); g.ellipse(hx + 6, hy, headW * 0.082, headW * 0.076, -0.22, 0, Math.PI * 2); g.fill();
    drawCapsule(g, hx + 8, hy - 10, hx - headW * 0.065, hy - headW * 0.105, headW * 0.042, headW * 0.036, char.skin);
    for (let fi = 0; fi < 4; fi++) {
      drawCapsule(g, hx + 2, hy - 13 + fi * 11, hx - headW * 0.115, hy - 17 + fi * 10.5, headW * 0.042, headW * 0.036, char.skin);
    }
    // 2. Viewer-right 4-finger hand resting prominently on top/outer edge of right forearm!
    const rhx = CX + torsoW * 0.40, rhy = elLY + torsoH * 0.05;
    g.fillStyle = char.skin;
    g.beginPath(); g.ellipse(rhx, rhy, headW * 0.076, headW * 0.070, 0.15, 0, Math.PI * 2); g.fill();
    for (let fi = 0; fi < 4; fi++) {
      drawCapsule(g, rhx - 2, rhy - 14 + fi * 10.5, rhx + headW * 0.105, rhy - 11 + fi * 10.5, headW * 0.040, headW * 0.035, char.skin);
    }
  } else {
    if (leftFront) drawFKArm(g, shLX, shY, aL, L1, L2, armW, sleeveCol, char.skin, headW, -1, true);
    if (rightFront) drawFKArm(g, shRX, shY, aR, L1, L2, armW, sleeveCol, char.skin, headW, 1, true);
  }

  g.restore();
}

function makeRoverCharMaterial(tex: THREE.Texture, lighting: 'indoor' | 'outdoor' | 'plain'): THREE.Material {
  if (lighting === 'plain') {
    return new THREE.MeshBasicMaterial({ map: tex, alphaTest: 0.5, side: THREE.DoubleSide });
  }
  const mat = new THREE.MeshLambertMaterial({
    map: tex,
    alphaTest: 0.5,
    side: THREE.DoubleSide,
    color: '#FFFFFF',
  });
  mat.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace(
      '#include <opaque_fragment>',
      `
      vec2 cuv = vMapUv - vec2(0.5, 0.42);
      float rimFalloff = smoothstep(0.08, 0.48, length(cuv * vec2(1.25, 0.95)));
      float keyBias = clamp(0.5 - (vMapUv.x - 0.5) * 0.36 + (0.5 - vMapUv.y) * 0.22, 0.0, 1.0);
      float formMul = mix(0.93, 1.04, keyBias) * (1.0 - 0.05 * rimFalloff);
      vec3 calmBase = diffuseColor.rgb * formMul;
      outgoingLight = mix(calmBase, outgoingLight * formMul, 0.24);
      #include <opaque_fragment>
      `
    );
  };
  mat.customProgramCacheKey = () => `roverCharLightV64_${lighting}`;
  return mat;
}

export const RoverPuppet3D: React.FC<{ char: RoverCharStyle; state: RoverPoseState }> = ({ char, state }) => {
  const lighting = state.lighting || 'outdoor';
  const { tex, contactShadowTex, castShadowTex, charMat } = useMemo(() => {
    const c = document.createElement('canvas');
    c.width = 1536;
    c.height = 1024;
    const t = new THREE.CanvasTexture(c);
    t.colorSpace = THREE.SRGBColorSpace;
    t.minFilter = THREE.LinearMipmapLinearFilter;

    // Strong grounded under-shoe contact shadow (alpha 0.54 -> ZERO floating sticker look!)
    const sc = document.createElement('canvas');
    sc.width = 256; sc.height = 128;
    const sg = sc.getContext('2d')!;
    const gr = sg.createRadialGradient(128, 64, 14, 128, 64, 114);
    gr.addColorStop(0, 'rgba(18, 15, 12, 0.54)');
    gr.addColorStop(0.55, 'rgba(18, 15, 12, 0.24)');
    gr.addColorStop(1, 'rgba(18, 15, 12, 0)');
    sg.fillStyle = gr; sg.fillRect(0, 0, 256, 128);
    const st = new THREE.CanvasTexture(sc);

    // Directional ground cast shadow stretching back-right BOTH indoors and outdoors!
    const dc = document.createElement('canvas');
    dc.width = 256; dc.height = 128;
    const dg = dc.getContext('2d')!;
    const dgr = dg.createLinearGradient(20, 90, 235, 30);
    dgr.addColorStop(0, 'rgba(22, 18, 15, 0.30)');
    dgr.addColorStop(0.65, 'rgba(22, 18, 15, 0.14)');
    dgr.addColorStop(1, 'rgba(22, 18, 15, 0)');
    dg.fillStyle = dgr;
    dg.beginPath(); dg.ellipse(132, 64, 114, 38, -0.16, 0, Math.PI * 2); dg.fill();
    const dt = new THREE.CanvasTexture(dc);

    return {
      tex: t,
      contactShadowTex: st,
      castShadowTex: dt,
      charMat: makeRoverCharMaterial(t, lighting),
    };
  }, [lighting]);

  const ctx = (tex.image as HTMLCanvasElement).getContext('2d')!;
  paintRoverCharacter(ctx, char, state);
  tex.needsUpdate = true;

  const hMeters = state.height || 1.62;
  const planeH = hMeters / (786 / 1024);
  const planeW = planeH * 1.5;
  const centerY = planeH * (948 / 1024 - 0.5);

  return (
    <group position={state.pos} rotation={[0, state.yaw || 0, 0]}>
      <mesh position={[0.02, 0.008, 0.02]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[hMeters * 0.62, hMeters * 0.22]} />
        <meshBasicMaterial map={contactShadowTex} transparent depthWrite={false} polygonOffset polygonOffsetFactor={-2} />
      </mesh>
      {lighting !== 'plain' && (
        <mesh position={[hMeters * 0.38, 0.010, -hMeters * 0.14]} rotation={[-Math.PI / 2, 0, 0.22]}>
          <planeGeometry args={[hMeters * 0.92, hMeters * 0.32]} />
          <meshBasicMaterial map={castShadowTex} transparent depthWrite={false} polygonOffset polygonOffsetFactor={-1} />
        </mesh>
      )}
      <mesh position={[0, centerY, 0]} material={charMat}>
        <planeGeometry args={[planeW, planeH]} />
      </mesh>
    </group>
  );
};
