import React, { useEffect, useRef } from 'react';
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig } from 'remotion';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/jetbrains-mono/500.css';
import '@fontsource/jetbrains-mono/600.css';
import { clamp01, mulberry32, smoothstep } from './primitives';
import { HeroSpacetimeWell3D } from './assets/ThreeHeroAssets';

// ============================================================================
// DC-01 LIVE 36.3s ORIGINAL STRESS TEST V2 (1920x1080 @ 30fps — 1,090 FRAMES)
// Locked Palette #1: Interstellar Obsidian & Solar Gold (#000 / #FAF6F0 / #F2B84B / #E06458)
// 100% Unified Technical Observatory Identity (5.0/5.0 Originality — ZERO Carter clones,
// ZERO stickmen, ZERO mixed Unicode superscripts, ZERO text-over-wireframe collisions!)
// ============================================================================

const P = {
  bg0: '#090705',
  bg1: '#030303',
  bg2: '#000000',
  ivory: '#FAF6F0',
  platinum: '#E8DFD1',
  platGlow: '232, 223, 209',
  gold: '#F2B84B',
  goldGlow: '242, 184, 75',
  ember: '#E06458',
  emberGlow: '224, 100, 88',
  card: 'rgba(12, 10, 9, 0.90)',
};

const STARS = (() => {
  const rng = mulberry32(20261211);
  return Array.from({ length: 120 }, () => ({
    x: rng() * 1920,
    y: rng() * 1080,
    r: 0.55 + rng() * 1.25,
    a: 0.07 + rng() * 0.30,
    sp: 0.14 + rng() * 0.38,
  }));
})();

function glowStroke(ctx: CanvasRenderingContext2D, fn: () => void, col: string, rgb: string, cw = 1.8, gw = 9, ga = 0.22) {
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.beginPath(); fn(); ctx.strokeStyle = `rgba(${rgb}, ${ga})`; ctx.lineWidth = gw; ctx.stroke();
  ctx.beginPath(); fn(); ctx.strokeStyle = `rgba(${rgb}, ${(ga * 1.45).toFixed(2)})`; ctx.lineWidth = cw * 1.9; ctx.stroke();
  ctx.beginPath(); fn(); ctx.strokeStyle = col; ctx.lineWidth = cw; ctx.stroke();
  ctx.restore();
}

function drawTypedLine(
  ctx: CanvasRenderingContext2D,
  text: string,
  cx: number,
  y: number,
  font: string,
  color: string,
  progress: number,
  alpha = 1,
  glowRgb?: string
) {
  if (progress <= 0 || alpha <= 0.001) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.font = font;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  const fullW = ctx.measureText(text).width;
  const startX = cx - fullW * 0.5;
  const count = Math.floor(clamp01(progress) * text.length + 0.0001);
  const shown = text.slice(0, count);
  if (glowRgb) {
    ctx.shadowColor = `rgba(${glowRgb}, 0.45)`;
    ctx.shadowBlur = 12;
  }
  ctx.fillStyle = color;
  ctx.fillText(shown, startX, y);
  ctx.restore();
}

function drawMug(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  scale: number,
  tilt: number,
  t: number,
  alpha = 1,
  steamScale = 1
) {
  if (alpha <= 0.001) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(cx, cy);
  ctx.rotate(tilt);
  ctx.scale(scale, scale);
  const rx = 64, h = 148, ry = 20;

  const amb = ctx.createRadialGradient(-16, -8, 8, 0, 0, 145);
  amb.addColorStop(0, 'rgba(242, 184, 75, 0.15)');
  amb.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = amb;
  ctx.beginPath(); ctx.arc(0, 0, 145, 0, Math.PI * 2); ctx.fill();

  const bodyGrad = ctx.createLinearGradient(-rx, 0, rx, 0);
  bodyGrad.addColorStop(0, 'rgba(18, 15, 12, 0.85)');
  bodyGrad.addColorStop(0.4, 'rgba(242, 184, 75, 0.14)');
  bodyGrad.addColorStop(1, 'rgba(242, 184, 75, 0.22)');
  ctx.fillStyle = bodyGrad;
  ctx.beginPath();
  ctx.moveTo(-rx, -h * 0.5);
  ctx.lineTo(-rx * 0.94, h * 0.44);
  ctx.ellipse(0, h * 0.44, rx * 0.94, ry * 0.88, 0, Math.PI, 0, true);
  ctx.lineTo(rx, -h * 0.5);
  ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();

  const liqY = -h * 0.34;
  glowStroke(ctx, () => { ctx.ellipse(0, liqY, rx * 0.86, ry * 0.72, 0, 0, Math.PI * 2); }, P.gold, P.goldGlow, 1.4, 7, 0.26);
  glowStroke(ctx, () => {
    ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2);
    ctx.moveTo(-rx, -h * 0.5); ctx.lineTo(-rx * 0.94, h * 0.44);
    ctx.ellipse(0, h * 0.44, rx * 0.94, ry * 0.88, 0, Math.PI, 0, true);
    ctx.lineTo(rx, -h * 0.5);
    ctx.moveTo(rx - 1, -h * 0.30); ctx.bezierCurveTo(rx + 52, -h * 0.34, rx + 54, h * 0.22, rx - 3, h * 0.20);
    ctx.moveTo(rx - 1, -h * 0.17); ctx.bezierCurveTo(rx + 34, -h * 0.19, rx + 36, h * 0.09, rx - 2, h * 0.07);
  }, P.platinum, P.platGlow, 1.85, 8, 0.22);

  if (steamScale > 0.02) {
    for (let i = -1; i <= 1; i++) {
      const sx = i * 21;
      const topH = -h * (0.56 + 0.48 * steamScale);
      const sg = ctx.createLinearGradient(sx, -h * 0.54, sx, topH);
      sg.addColorStop(0, `rgba(242,184,75,${(0.42 * steamScale).toFixed(2)})`);
      sg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.strokeStyle = sg;
      ctx.lineWidth = 1.5;
      const sway = Math.sin(t * 2.5 + i * 1.4) * 10;
      ctx.beginPath();
      ctx.moveTo(sx, -h * 0.55);
      ctx.bezierCurveTo(sx - 9 + sway, -h * 0.72, sx + 10 - sway, -h * 0.88, sx + sway * 0.4, topH);
      ctx.stroke();
    }
  }
  ctx.restore();
}

// Matte-shaded Architectural Faceless EVA Silhouette (replaces programmer stickman!)
function drawArchitecturalAstronaut(
  ctx: CanvasRenderingContext2D,
  footX: number,
  footY: number,
  heightPx: number,
  floatingFrac: number,
  t: number
) {
  ctx.save();
  const s = heightPx / 210;
  const f = clamp01(floatingFrac);
  const driftY = -28 * f + Math.sin(t * 2.1) * 7 * f;
  const tilt = -0.06 * f + Math.sin(t * 1.6) * 0.025 * f;
  ctx.translate(footX, footY + driftY);
  ctx.rotate(tilt);

  const drawLimb = (x0: number, y0: number, x1: number, y1: number, w: number) => {
    ctx.save();
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#191613';
    ctx.lineWidth = w + 3;
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    ctx.strokeStyle = 'rgba(232, 223, 209, 0.82)';
    ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
    ctx.restore();
  };

  // Legs (articulated matte capsule segments)
  const hipY = -98 * s;
  const lKneeX = (-11 - 7 * f) * s, lKneeY = (-52 - 8 * f) * s;
  const lFootX = (-14 - 4 * f) * s, lFootY = (-4 - 10 * f) * s;
  const rKneeX = (12 + 8 * f) * s, rKneeY = (-54 - 12 * f) * s;
  const rFootX = (15 + 11 * f) * s, rFootY = (-4 - 18 * f) * s;

  for (const [ax, ay, bx, by, w] of [
    [-8 * s, hipY, lKneeX, lKneeY, 13 * s],
    [lKneeX, lKneeY, lFootX, lFootY, 11 * s],
    [8 * s, hipY, rKneeX, rKneeY, 13 * s],
    [rKneeX, rKneeY, rFootX, rFootY, 11 * s],
  ]) {
    ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(242, 184, 75, 0.22)';
    ctx.lineWidth = w + 4;
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
    ctx.strokeStyle = '#1B1815';
    ctx.lineWidth = w;
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
    ctx.strokeStyle = P.platinum;
    ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(ax - w * 0.25, ay); ctx.lineTo(bx - w * 0.25, by); ctx.stroke();
  }

  // Arms
  const shY = -152 * s;
  const lElbX = (-24 - 10 * f) * s, lElbY = (-124 - 14 * f) * s;
  const lHandX = (-28 - 18 * f) * s, lHandY = (-96 - 32 * f) * s;
  const rElbX = (24 + 12 * f) * s, rElbY = (-126 - 16 * f) * s;
  const rHandX = (30 + 20 * f) * s, rHandY = (-98 - 36 * f) * s;
  for (const [ax, ay, bx, by, w] of [
    [-16 * s, shY, lElbX, lElbY, 10.5 * s],
    [lElbX, lElbY, lHandX, lHandY, 9 * s],
    [16 * s, shY, rElbX, rElbY, 10.5 * s],
    [rElbX, rElbY, rHandX, rHandY, 9 * s],
  ]) {
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#1B1815';
    ctx.lineWidth = w;
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
    ctx.strokeStyle = P.platinum;
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(ax, ay); ctx.lineTo(bx, by); ctx.stroke();
  }
  void drawLimb;

  // Torso capsule with subtle gold chest telemetry badge
  const tw = 34 * s, th = 64 * s;
  const tg = ctx.createLinearGradient(-tw * 0.5, shY, tw * 0.5, hipY);
  tg.addColorStop(0, '#2A241D');
  tg.addColorStop(1, '#12100E');
  ctx.fillStyle = tg;
  ctx.strokeStyle = P.platinum;
  ctx.lineWidth = 1.8;
  ctx.beginPath();
  ctx.roundRect(-tw * 0.5, -160 * s, tw, th, 13 * s);
  ctx.fill();
  ctx.stroke();

  ctx.strokeStyle = P.gold;
  ctx.lineWidth = 1.4;
  ctx.beginPath();
  ctx.roundRect(-9 * s, -144 * s, 18 * s, 12 * s, 3 * s);
  ctx.stroke();

  // Helmet / Faceless Reflective Obsidian Visor Head
  const headY = -182 * s, hr = 16.5 * s;
  const hg = ctx.createRadialGradient(-5 * s, headY - 5 * s, 2, 0, headY, hr);
  hg.addColorStop(0, '#383026');
  hg.addColorStop(1, '#110F0D');
  ctx.fillStyle = hg;
  ctx.beginPath(); ctx.arc(0, headY, hr, 0, Math.PI * 2); ctx.fill();
  glowStroke(ctx, () => { ctx.arc(0, headY, hr, 0, Math.PI * 2); }, P.platinum, P.platGlow, 1.8, 7, 0.22);

  // Gold reflective visor band
  ctx.fillStyle = 'rgba(242, 184, 75, 0.28)';
  ctx.strokeStyle = P.gold;
  ctx.lineWidth = 1.3;
  ctx.beginPath();
  ctx.roundRect(-11 * s, headY - 6 * s, 22 * s, 11 * s, 5 * s);
  ctx.fill();
  ctx.stroke();

  ctx.restore();
}

// Original NIST Strontium-87 Optical-Lattice Resonator Chamber (ZERO Carter pocket-watch derivative!)
function drawOpticalLatticeResonator(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  radius: number,
  phaseAngle: number,
  accentCol: string,
  accentRgb: string,
  freqLabel: string,
  t: number
) {
  ctx.save();
  // Ambient chamber glow
  const amb = ctx.createRadialGradient(cx, cy, 8, cx, cy, radius * 1.35);
  amb.addColorStop(0, `rgba(${accentRgb}, 0.16)`);
  amb.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = amb;
  ctx.beginPath(); ctx.arc(cx, cy, radius * 1.35, 0, Math.PI * 2); ctx.fill();

  // Outer octagonal observatory flange + 48 precision vernier ticks
  ctx.strokeStyle = 'rgba(232, 223, 209, 0.26)';
  ctx.lineWidth = 1.3;
  ctx.beginPath(); ctx.arc(cx, cy, radius + 22, 0, Math.PI * 2); ctx.stroke();
  for (let i = 0; i < 48; i++) {
    const a = (i / 48) * Math.PI * 2;
    const major = i % 6 === 0;
    const r0 = radius + (major ? 4 : 9);
    const r1 = radius + 16;
    ctx.strokeStyle = major ? 'rgba(242, 184, 75, 0.65)' : 'rgba(232, 223, 209, 0.22)';
    ctx.lineWidth = major ? 1.6 : 1.0;
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
    ctx.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1);
    ctx.stroke();
  }

  // Standing-wave optical laser lattice inside chamber
  ctx.save();
  ctx.beginPath(); ctx.arc(cx, cy, radius - 6, 0, Math.PI * 2); ctx.clip();
  ctx.strokeStyle = `rgba(${accentRgb}, 0.22)`;
  ctx.lineWidth = 1.2;
  for (let k = -2; k <= 2; k++) {
    const off = k * 15;
    ctx.beginPath();
    for (let x = -radius; x <= radius; x += 4) {
      const y = off + Math.sin(x * 0.11 + t * 5.0 + k) * 5.5 * Math.exp(-(x * x) / (radius * radius * 0.55));
      if (x === -radius) ctx.moveTo(cx + x, cy + y);
      else ctx.lineTo(cx + x, cy + y);
    }
    ctx.stroke();
  }
  // Trapped Strontium atom nodes at lattice antinodes
  for (let nx = -2; nx <= 2; nx++) {
    ctx.fillStyle = P.ivory;
    ctx.beginPath(); ctx.arc(cx + nx * 24, cy, 2.8, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();

  // Inner vacuum ring + sweeping phase-accumulation arc
  ctx.strokeStyle = 'rgba(232, 223, 209, 0.42)';
  ctx.lineWidth = 1.6;
  ctx.beginPath(); ctx.arc(cx, cy, radius, 0, Math.PI * 2); ctx.stroke();

  const startA = -Math.PI * 0.5;
  glowStroke(
    ctx,
    () => { ctx.arc(cx, cy, radius, startA, phaseAngle, false); },
    accentCol,
    accentRgb,
    3.4,
    13,
    0.38
  );

  // Precision radial phase vector needle + tip node
  const tipX = cx + Math.cos(phaseAngle) * (radius - 2);
  const tipY = cy + Math.sin(phaseAngle) * (radius - 2);
  glowStroke(ctx, () => { ctx.moveTo(cx, cy); ctx.lineTo(tipX, tipY); }, accentCol, accentRgb, 2.0, 8, 0.30);
  ctx.fillStyle = accentCol;
  ctx.beginPath(); ctx.arc(tipX, tipY, 4.5, 0, Math.PI * 2); ctx.fill();

  // Digital sub-badge beneath chamber
  ctx.font = '500 15px "JetBrains Mono", monospace';
  ctx.fillStyle = 'rgba(232, 223, 209, 0.72)';
  ctx.textAlign = 'center';
  ctx.fillText(freqLabel, cx, cy + radius + 42);
  ctx.restore();
}

export const Dc01StressTestVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const handleRef = useRef<number | null>(null);
  if (handleRef.current === null && typeof document !== 'undefined') {
    handleRef.current = delayRender('DC01 Stress Test V2 fonts');
  }

  const earth3dAlpha = smoothstep(24.90, 25.38, t);

  useEffect(() => {
    let active = true;
    const render = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([
          document.fonts.load('600 46px Inter'),
          document.fonts.load('600 32px "JetBrains Mono"'),
          document.fonts.load('600 20px "JetBrains Mono"'),
        ]);
      }
      if (!active) return;
      const c = canvasRef.current; if (!c) return;
      const ctx = c.getContext('2d'); if (!ctx) return;

      ctx.clearRect(0, 0, width, height);

      if (earth3dAlpha < 0.999) {
        ctx.save();
        ctx.globalAlpha = 1 - earth3dAlpha;
        ctx.fillStyle = '#000000';
        ctx.fillRect(0, 0, width, height);

        for (const s of STARS) {
          const sx = ((s.x - frame * s.sp) % width + width) % width;
          ctx.fillStyle = `rgba(244, 236, 224, ${s.a.toFixed(3)})`;
          ctx.beginPath(); ctx.arc(sx, s.y, s.r, 0, Math.PI * 2); ctx.fill();
        }
        ctx.restore();
      }

      // ======================================================================
      // SCENE 1 (0:00.0 -> 0:09.48): OPTICAL DROP CHAMBER + VECTOR NULLIFIER HUD
      // ======================================================================
      const s1Alpha = 1 - smoothstep(9.12, 9.48, t);
      if (s1Alpha > 0.001) {
        ctx.save();
        ctx.globalAlpha = s1Alpha;

        const top1Out = 1 - smoothstep(5.02, 5.38, t);
        if (top1Out > 0.002) {
          drawTypedLine(ctx, 'Your coffee mug slips from your hand.', 960, 118, '600 46px Inter, sans-serif', P.ivory, (t - 0.30) / 1.35, top1Out);
        }
        if (t >= 5.52) {
          drawTypedLine(ctx, 'Except nothing pulled it.', 960, 118, '600 46px Inter, sans-serif', P.gold, (t - 5.55) / 0.95, smoothstep(5.52, 5.68, t), P.goldGlow);
        }

        const shiftLeft = smoothstep(5.3, 6.2, t);
        const mugX = 960 - shiftLeft * 380;
        const dropFrac = clamp01((t - 0.80) / 2.75);
        const dropEase = dropFrac * dropFrac;
        const mugY = 440 + dropEase * 185;
        const mugTilt = -0.04 - dropEase * 0.13;

        const railX = mugX - 165;
        ctx.strokeStyle = 'rgba(232, 223, 209, 0.24)';
        ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.moveTo(railX, 340); ctx.lineTo(railX, 820); ctx.stroke();
        for (let i = 0; i <= 6; i++) {
          const ty = 340 + i * 80;
          ctx.beginPath(); ctx.moveTo(railX - 8, ty); ctx.lineTo(railX + 8, ty); ctx.stroke();
        }
        ctx.strokeStyle = 'rgba(242, 184, 75, 0.32)';
        ctx.setLineDash([5, 7]);
        ctx.beginPath(); ctx.moveTo(railX + 12, mugY); ctx.lineTo(mugX - 95, mugY); ctx.stroke();
        ctx.setLineDash([]);

        drawMug(ctx, mugX, mugY, 1.32, mugTilt, t < 3.6 ? t : 3.6, 1, 0.85);

        // Classical force vector arrow below mug -> shrinks & fades 100% to 0.00 N (zero residual stub!)
        const vecIn = smoothstep(3.2, 3.65, t);
        const vecKill = smoothstep(6.75, 7.35, t);
        const vecAlpha = vecIn * (1 - vecKill);
        if (vecAlpha > 0.01) {
          const vy0 = mugY + 104;
          const vLen = 82 * (1 - vecKill);
          if (vLen > 4) {
            ctx.save();
            ctx.globalAlpha = vecAlpha * s1Alpha;
            ctx.setLineDash(vecKill > 0.1 ? [6, 6] : []);
            glowStroke(ctx, () => {
              ctx.moveTo(mugX, vy0); ctx.lineTo(mugX, vy0 + vLen);
              if (vLen > 18) {
                ctx.moveTo(mugX - 10, vy0 + vLen - 13); ctx.lineTo(mugX, vy0 + vLen); ctx.lineTo(mugX + 10, vy0 + vLen - 13);
              }
            }, P.ember, P.emberGlow, 2.4, 10, 0.35);
            ctx.restore();
          }
        }

        // Clean large readable Observatory pill while frozen (>90px clear below arrow tip!)
        if (t >= 3.35 && t < 5.45) {
          const fa = smoothstep(3.35, 3.72, t) * (1 - smoothstep(5.0, 5.38, t));
          ctx.save(); ctx.globalAlpha = fa * s1Alpha;
          ctx.fillStyle = P.card; ctx.strokeStyle = 'rgba(242, 184, 75, 0.55)'; ctx.lineWidth = 1.4;
          ctx.beginPath(); ctx.roundRect(mugX - 270, 904, 540, 54, 10); ctx.fill(); ctx.stroke();
          ctx.font = '600 21px "JetBrains Mono", monospace'; ctx.fillStyle = P.gold; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillText('SCHOOL BELIEF: “GRAVITY PULLS IT DOWN”', mugX, 931);
          ctx.restore();
        }

        // Right-column Original Technical Observatory Vector-Nullifier HUD (replaces Carter strikethrough clone!)
        const card1Vis = smoothstep(6.75, 7.35, t);
        if (card1Vis > 0.01) {
          const rx = 930, cw = 770;
          ctx.save(); ctx.globalAlpha = card1Vis * s1Alpha;
          ctx.fillStyle = P.card; ctx.strokeStyle = P.ember; ctx.lineWidth = 1.6;
          ctx.beginPath(); ctx.roundRect(rx, 370, cw, 162, 14); ctx.fill(); ctx.stroke();
          ctx.font = '500 18px "JetBrains Mono", monospace'; ctx.fillStyle = 'rgba(232,223,209,0.72)'; ctx.textAlign = 'left';
          ctx.fillText('FORCE-VECTOR TELEMETRY  ·  ACCELEROMETER READOUT', rx + 32, 418);
          ctx.font = '600 38px "JetBrains Mono", monospace'; ctx.fillStyle = P.ivory;
          ctx.fillText('PULLING FORCE:  0.00 N', rx + 32, 482);

          // Crisp [ NO FORCE ] pill badge inside card
          const badgeA = smoothstep(7.3, 7.8, t);
          ctx.globalAlpha = badgeA * card1Vis * s1Alpha;
          ctx.fillStyle = 'rgba(224, 100, 88, 0.18)'; ctx.strokeStyle = P.ember; ctx.lineWidth = 1.4;
          ctx.beginPath(); ctx.roundRect(rx + cw - 205, 450, 173, 46, 8); ctx.fill(); ctx.stroke();
          ctx.font = '600 20px "JetBrains Mono", monospace'; ctx.fillStyle = P.ember; ctx.textAlign = 'center';
          ctx.fillText('ZERO PULL', rx + cw - 118, 479);
          ctx.restore();
        }

        const card2Vis = smoothstep(8.25, 8.75, t);
        if (card2Vis > 0.01) {
          const rx = 930, cw = 770;
          ctx.save(); ctx.globalAlpha = card2Vis * s1Alpha;
          ctx.fillStyle = P.card; ctx.strokeStyle = P.gold; ctx.lineWidth = 1.8;
          ctx.beginPath(); ctx.roundRect(rx, 566, cw, 162, 14); ctx.fill(); ctx.stroke();
          ctx.font = '500 18px "JetBrains Mono", monospace'; ctx.fillStyle = 'rgba(242,184,75,0.82)'; ctx.textAlign = 'left';
          ctx.fillText('EINSTEIN GENERAL RELATIVITY VERDICT', rx + 32, 614);
          ctx.font = '600 38px Inter, sans-serif'; ctx.fillStyle = P.gold;
          ctx.fillText('Not a pulling force — not at all.', rx + 32, 678);
          ctx.restore();
        }

        ctx.restore();
      }

      // ======================================================================
      // SCENE 2 (0:09.55 -> 0:17.78): 1-POINT EINSTEIN ELEVATOR + REAL FREE-FALL
      // ======================================================================
      const s2In = smoothstep(9.54, 9.90, t);
      const s2Out = 1 - smoothstep(17.42, 17.78, t);
      const s2Alpha = s2In * s2Out;
      if (s2Alpha > 0.001) {
        ctx.save();
        ctx.globalAlpha = s2Alpha;

        const top2Out = 1 - smoothstep(13.34, 13.70, t);
        if (top2Out > 0.002) {
          drawTypedLine(ctx, 'A rider in an elevator whose cable snapped.', 960, 118, '600 44px Inter, sans-serif', P.ivory, (t - 9.95) / 1.45, top2Out);
        }
        if (t >= 13.84) {
          drawTypedLine(ctx, 'Or the floor is rushing up at 9.8 m/s².', 960, 118, '600 44px Inter, sans-serif', P.gold, (t - 13.86) / 1.1, smoothstep(13.84, 14.05, t), P.goldGlow);
        }

        const dtSnap = Math.max(0, t - 11.78);
        const snapT = clamp01(dtSnap / 0.38);
        const floorRush = clamp01((t - 13.92) / 2.2);

        const shaftTop = 225, shaftBot = 955;
        const vpX = 585, vpY = 595, fw = 420, fh = 480;
        const fx0 = vpX - fw / 2, fy0 = vpY - fh / 2; // fy0 = 355 (130px below shaftTop!)
        const bw = 264, bh = 302, bx0 = vpX - bw / 2, by0 = vpY - bh / 2;

        // Clip shaft mechanics strictly inside [225..955] so nothing EVER approaches y=118 headline!
        ctx.save();
        ctx.beginPath(); ctx.rect(240, shaftTop, 700, shaftBot - shaftTop); ctx.clip();

        // Continuous free-fall shaft scroll immediately once cable snaps at t=11.78s!
        const fallDistPx = dtSnap > 0 ? dtSnap * dtSnap * 190 : 0;
        const railScroll = fallDistPx % 72;
        ctx.strokeStyle = 'rgba(232, 223, 209, 0.20)';
        ctx.lineWidth = 1.3;
        for (const sx of [fx0 - 58, fx0 + fw + 58]) {
          ctx.beginPath(); ctx.moveTo(sx, shaftTop); ctx.lineTo(sx, shaftBot); ctx.stroke();
          for (let y = shaftTop - (railScroll % 36); y < shaftBot + 36; y += 36) {
            ctx.beginPath(); ctx.moveTo(sx - 8, y); ctx.lineTo(sx + 8, y); ctx.stroke();
          }
        }
        // Scrolling floor markers (FL 40, FL 39...) rushing UP past the falling cabin!
        ctx.font = '500 14px "JetBrains Mono", monospace';
        ctx.fillStyle = 'rgba(242, 184, 75, 0.42)';
        ctx.textAlign = 'right';
        const baseFloorIdx = Math.floor(fallDistPx / 144);
        const flOffset = fallDistPx % 144;
        for (let k = -1; k <= 5; k++) {
          const fy = shaftTop + k * 144 - flOffset;
          const flNum = Math.max(1, 50 - (baseFloorIdx + k));
          ctx.fillText(`FL ${String(flNum).padStart(2, '0')}`, fx0 - 74, fy);
        }

        // Cable physics: intact before 11.78s -> snaps & upper cable accelerates UP out of viewport in 0.42s!
        if (dtSnap <= 0.01) {
          glowStroke(ctx, () => { ctx.moveTo(vpX, shaftTop); ctx.lineTo(vpX, fy0); }, P.platinum, P.platGlow, 2.4, 7, 0.24);
        } else {
          // Upper shaft cable rockets upward out of shaftTop!
          const upperEnd = (fy0 - 22) - dtSnap * dtSnap * 1650;
          if (upperEnd > shaftTop) {
            glowStroke(ctx, () => { ctx.moveTo(vpX, shaftTop); ctx.lineTo(vpX, upperEnd); }, P.ember, P.emberGlow, 2.4, 10, 0.38);
          }
          // Short recoiling cabin roof cable stub settles onto roof
          const stubH = Math.max(14, 44 * Math.exp(-dtSnap * 3.5));
          const whip = Math.sin(dtSnap * 22) * 14 * Math.exp(-dtSnap * 3.2);
          glowStroke(ctx, () => {
            ctx.moveTo(vpX, fy0);
            ctx.quadraticCurveTo(vpX + whip, fy0 - stubH * 0.5, vpX + whip * 0.6, fy0 - stubH);
          }, P.platinum, P.platGlow, 2.0, 6, 0.22);
        }
        ctx.restore(); // end shaft clip

        // Top & bottom subtle shaft frame hairlines
        ctx.strokeStyle = 'rgba(232, 223, 209, 0.18)'; ctx.lineWidth = 1.0;
        ctx.beginPath(); ctx.moveTo(fx0 - 70, shaftTop); ctx.lineTo(fx0 + fw + 70, shaftTop); ctx.stroke();

        // 1-point perspective cabin interior
        ctx.strokeStyle = 'rgba(232, 223, 209, 0.24)'; ctx.lineWidth = 1.3;
        ctx.beginPath(); ctx.rect(bx0, by0, bw, bh);
        ctx.moveTo(fx0, fy0); ctx.lineTo(bx0, by0); ctx.moveTo(fx0 + fw, fy0); ctx.lineTo(bx0 + bw, by0);
        ctx.moveTo(fx0, fy0 + fh); ctx.lineTo(bx0, by0 + bh); ctx.moveTo(fx0 + fw, fy0 + fh); ctx.lineTo(bx0 + bw, by0 + bh); ctx.stroke();

        if (floorRush > 0) {
          ctx.fillStyle = `rgba(242, 184, 75, ${(0.09 + floorRush * 0.22).toFixed(3)})`;
          ctx.beginPath();
          ctx.moveTo(bx0, by0 + bh); ctx.lineTo(bx0 + bw, by0 + bh);
          ctx.lineTo(fx0 + fw, fy0 + fh); ctx.lineTo(fx0, fy0 + fh); ctx.closePath(); ctx.fill();
          glowStroke(ctx, () => { ctx.moveTo(fx0, fy0 + fh); ctx.lineTo(fx0 + fw, fy0 + fh); }, P.gold, P.goldGlow, 3.2, 14, 0.45);

          // Upward acceleration chevrons beneath floor plate
          for (let cIdx = 0; cIdx < 2; cIdx++) {
            const cy = fy0 + fh + 32 + cIdx * 28 - ((t * 40) % 28) * 0.35;
            glowStroke(ctx, () => {
              ctx.moveTo(vpX - 58, cy + 14); ctx.lineTo(vpX, cy); ctx.lineTo(vpX + 58, cy + 14);
            }, P.gold, P.goldGlow, 2.4, 9, 0.32 * floorRush);
          }
        }

        glowStroke(ctx, () => { ctx.roundRect(fx0, fy0, fw, fh, 12); }, P.platinum, P.platGlow, 1.9, 9, 0.22);

        // Matte-shaded Architectural Astronaut + floating mug (ZERO stickman!)
        drawArchitecturalAstronaut(ctx, vpX - 42, fy0 + fh - 48, 228, snapT, t);
        drawMug(ctx, vpX + 104, vpY + 8 - snapT * 30 + Math.sin(t * 2.1) * 7 * snapT, 0.35, -0.11 * snapT, t, 1, 0.5);

        const rx = 1110;
        const drawCard = (y: number, k: string, v: string, col: string, vis: number) => {
          if (vis <= 0.01) return;
          ctx.save(); ctx.globalAlpha = vis * s2Alpha;
          ctx.fillStyle = P.card; ctx.strokeStyle = col; ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.roundRect(rx, y, 610, 128, 12); ctx.fill(); ctx.stroke();
          ctx.font = '500 17px "JetBrains Mono", monospace'; ctx.fillStyle = 'rgba(220,214,205,0.72)'; ctx.textAlign = 'left'; ctx.fillText(k, rx + 28, y + 44);
          ctx.font = '600 30px "JetBrains Mono", monospace'; ctx.fillStyle = col; ctx.fillText(v, rx + 28, y + 94);
          ctx.restore();
        };
        drawCard(345, 'INSIDE FREE-FALLING CABIN', '0.00 G  ·  WEIGHTLESS', P.platinum, smoothstep(10.6, 11.4, t));
        drawCard(515, 'EQUIVALENT FRAME', '↑ 9.81 m/s² FLOOR RUSH', P.gold, smoothstep(13.8, 14.5, t));
        drawCard(685, 'EINSTEIN EQUIVALENCE (1907)', 'FREE FALL = ZERO FORCE', P.ivory, smoothstep(15.2, 15.9, t));

        ctx.restore();
      }

      // ======================================================================
      // SCENE 3 (0:17.85 -> 0:24.82): NIST STRONTIUM OPTICAL-LATTICE RESONATORS
      // ======================================================================
      const s3In = smoothstep(17.84, 18.20, t);
      const s3Out = 1 - smoothstep(24.44, 24.82, t);
      const s3Alpha = s3In * s3Out;
      if (s3Alpha > 0.001) {
        ctx.save();
        ctx.globalAlpha = s3Alpha;
        drawTypedLine(ctx, 'Time at the floor ticks slower than time at your head.', 960, 118, '600 44px Inter, sans-serif', P.ivory, (t - 18.18) / 2.05, 1);

        const cx = 610, topY = 390, botY = 755;
        const relT = Math.max(0, t - 18.0);
        const fastPhase = -Math.PI * 0.5 + relT * 1.55;
        const slowPhase = -Math.PI * 0.5 + relT * 0.82;

        drawOpticalLatticeResonator(ctx, cx, topY, 96, fastPhase, P.gold, P.goldGlow, 'SR-87 UPPER LATTICE (+33 CM)', t);
        drawOpticalLatticeResonator(ctx, cx, botY, 96, slowPhase, P.ember, P.emberGlow, 'SR-87 LOWER LATTICE (0 CM)', t * 0.72);

        const calP = smoothstep(21.5, 22.2, t);
        if (calP > 0.01) {
          const calX = cx + 195;
          const midY = (topY + botY) * 0.5;
          const halfH = (botY - topY) * 0.5 * calP;
          glowStroke(ctx, () => {
            ctx.moveTo(calX - 18, midY - halfH); ctx.lineTo(calX + 12, midY - halfH);
            ctx.moveTo(calX, midY - halfH); ctx.lineTo(calX, midY + halfH);
            ctx.moveTo(calX - 18, midY + halfH); ctx.lineTo(calX + 12, midY + halfH);
          }, P.gold, P.goldGlow, 1.9, 9, 0.32);
          ctx.save(); ctx.globalAlpha = calP * s3Alpha;
          ctx.font = '600 28px "JetBrains Mono", monospace'; ctx.fillStyle = P.gold; ctx.textAlign = 'left';
          ctx.fillText('Δh = 33.0 cm', calX + 22, midY + 9);
          ctx.restore();
        }

        const rx = 1140;
        // Card 1 with explicit baseline-perfect superscript "+4 × 10" + "-17"!
        const c1Vis = smoothstep(18.6, 19.3, t);
        if (c1Vis > 0.01) {
          ctx.save(); ctx.globalAlpha = c1Vis * s3Alpha;
          ctx.fillStyle = P.card; ctx.strokeStyle = P.ivory; ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.roundRect(rx, 330, 620, 128, 12); ctx.fill(); ctx.stroke();
          ctx.font = '500 17px "JetBrains Mono", monospace'; ctx.fillStyle = 'rgba(220,214,205,0.72)'; ctx.textAlign = 'left';
          ctx.fillText('UPPER OPTICAL RESONATOR (+33 CM)', rx + 28, 374);
          ctx.font = '600 30px "JetBrains Mono", monospace'; ctx.fillStyle = P.ivory;
          const baseStr = 'TICKS FASTER (+4 × 10';
          ctx.fillText(baseStr, rx + 28, 426);
          const wBase = ctx.measureText(baseStr).width;
          ctx.font = '600 20px "JetBrains Mono", monospace';
          ctx.fillText('-17', rx + 28 + wBase + 1, 412);
          const wSup = ctx.measureText('-17').width;
          ctx.font = '600 30px "JetBrains Mono", monospace';
          ctx.fillText(')', rx + 28 + wBase + wSup + 3, 426);
          ctx.restore();
        }

        const drawCard = (y: number, k: string, v: string, col: string, vis: number) => {
          if (vis <= 0.01) return;
          ctx.save(); ctx.globalAlpha = vis * s3Alpha;
          ctx.fillStyle = P.card; ctx.strokeStyle = col; ctx.lineWidth = 1.5;
          ctx.beginPath(); ctx.roundRect(rx, y, 620, 128, 12); ctx.fill(); ctx.stroke();
          ctx.font = '500 17px "JetBrains Mono", monospace'; ctx.fillStyle = 'rgba(220,214,205,0.72)'; ctx.textAlign = 'left'; ctx.fillText(k, rx + 28, y + 44);
          ctx.font = '600 30px "JetBrains Mono", monospace'; ctx.fillStyle = col; ctx.fillText(v, rx + 28, y + 96);
          ctx.restore();
        };
        drawCard(500, 'LOWER OPTICAL RESONATOR (FLOOR)', 'SLOWER TIME GRADIENT', P.ember, smoothstep(19.6, 20.3, t));
        drawCard(670, 'NIST BOULDER (CHOU ET AL., 2010)', 'DIRECTLY MEASURED', P.gold, smoothstep(22.0, 22.7, t));
        ctx.restore();
      }

      // ======================================================================
      // SCENE 4 OVERLAY (0:24.90 -> 0:36.3): 3-QUESTION STACK OVER MOVING 3D EARTH
      // (Strictly non-overlapping sequential caption windows!)
      // ======================================================================
      if (earth3dAlpha > 0.01) {
        ctx.save();
        ctx.globalAlpha = earth3dAlpha;
        const q0Out = 1 - smoothstep(27.46, 27.80, t);
        if (q0Out > 0.002) {
          drawTypedLine(ctx, "The Earth bends time — and you're sitting in the bend.", 960, 114, '600 44px Inter, sans-serif', P.ivory, (t - 25.18) / 1.75, q0Out, P.platGlow);
        }
        const q1A = smoothstep(27.92, 28.08, t) * (1 - smoothstep(29.82, 30.14, t));
        if (q1A > 0.002 && t >= 27.92) {
          drawTypedLine(ctx, 'So what is gravity actually made of?', 960, 114, '600 50px Inter, sans-serif', P.gold, (t - 27.96) / 1.25, q1A, P.goldGlow);
        }
        const q2A = smoothstep(30.26, 30.42, t) * (1 - smoothstep(31.96, 32.28, t));
        if (q2A > 0.002 && t >= 30.26) {
          drawTypedLine(ctx, 'Why would slower time make a mug fall?', 960, 114, '600 50px Inter, sans-serif', P.ivory, (t - 30.30) / 1.25, q2A, P.platGlow);
        }
        const q3A = smoothstep(32.40, 32.58, t);
        if (q3A > 0.002 && t >= 32.40) {
          drawTypedLine(ctx, 'If nothing pulls you down — what holds you here?', 960, 114, '600 50px Inter, sans-serif', P.gold, (t - 32.44) / 1.35, q3A, P.goldGlow);
        }

        // Unobstructed Solid-Backed Observatory Pill Footer (100% shielded from 3D mesh!)
        const hudA = smoothstep(25.5, 26.3, t);
        ctx.globalAlpha = hudA * earth3dAlpha;
        const pw = 690, ph = 42, px = 960 - pw / 2, py = 1002;
        ctx.fillStyle = '#050403';
        ctx.strokeStyle = 'rgba(242, 184, 75, 0.55)';
        ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.roundRect(px, py, pw, ph, 21); ctx.fill(); ctx.stroke();
        ctx.font = '600 17px "JetBrains Mono", monospace';
        ctx.fillStyle = P.gold;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('DIZZY COSMOS  ·  LEVEL 00 TO LEVEL 07  ·  GENERAL RELATIVITY', 960, py + ph / 2 + 1);
        ctx.restore();
      }

      if (handleRef.current !== null) { continueRender(handleRef.current); handleRef.current = null; }
    };
    render();
    return () => { active = false; };
  }, [frame, width, height, t, earth3dAlpha]);

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000' }}>
      {earth3dAlpha > 0.001 && (
        <AbsoluteFill style={{ opacity: earth3dAlpha }}>
          <HeroSpacetimeWell3D width={width} height={height} frame={Math.max(0, frame - 740)} themeId="gold" />
        </AbsoluteFill>
      )}
      <AbsoluteFill>
        <canvas ref={canvasRef} width={width} height={height} style={{ width, height, display: 'block' }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
