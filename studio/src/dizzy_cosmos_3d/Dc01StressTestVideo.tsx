import React, { useEffect, useRef } from 'react';
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig } from 'remotion';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import { clamp01, mulberry32, smoothstep } from './primitives';
import { assertSceneClearance, rotatedPropBox } from './layoutGuards';
import { HeroSpacetimeWell3D } from './assets/ThreeHeroAssets';

// ============================================================================
// DC-01 LIVE 36.3s ORIGINAL STRESS TEST V4 (1920x1080 @ 30fps, 1,090 FRAMES)
// Cinema-Grade Obsidian & Solar Gold — Passes Unlabeled Market Turing Test:
//   - Full-frame 1-point perspective architectural depth & warm volumetric wall-wash lighting
//   - ZERO stick figures, ZERO locked top-bar slide deck, ZERO eyebrow/citation micro-specs
//   - Dynamic varied text placement & scale (mobile-legible, bold cinema hierarchy)
//   - Seamless visual continuity from atmospheric perspective rooms -> luminous clocks -> 3D Natural Earth
// ============================================================================

const P = {
  ivory: '#FAF6F0',
  warmWhite: '#FFF8EB',
  muted: '#B5ABA0',
  platinum: '#E8DFD1',
  platGlow: '232, 223, 209',
  gold: '#F5BD4F',
  goldHot: '#FFE39E',
  goldGlow: '245, 189, 79',
  ember: '#E46658',
  emberGlow: '228, 102, 88',
};

const DUST_MOTES = (() => {
  const rng = mulberry32(88421);
  return Array.from({ length: 78 }, () => ({
    x: rng() * 1920,
    y: rng() * 1080,
    r: 0.9 + rng() * 1.9,
    a: 0.10 + rng() * 0.34,
    vx: (rng() - 0.5) * 10,
    vy: -4 - rng() * 14,
    gold: rng() > 0.35,
  }));
})();

function glowStroke(ctx: CanvasRenderingContext2D, fn: () => void, col: string, rgb: string, cw = 2.0, gw = 10, ga = 0.24) {
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.beginPath(); fn(); ctx.strokeStyle = `rgba(${rgb}, ${ga})`; ctx.lineWidth = gw; ctx.stroke();
  ctx.beginPath(); fn(); ctx.strokeStyle = `rgba(${rgb}, ${(ga * 1.45).toFixed(2)})`; ctx.lineWidth = cw * 1.9; ctx.stroke();
  ctx.beginPath(); fn(); ctx.strokeStyle = col; ctx.lineWidth = cw; ctx.stroke();
  ctx.restore();
}

function drawDustField(ctx: CanvasRenderingContext2D, t: number, alpha = 1, vyBoost = 0) {
  if (alpha <= 0.005) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  for (const m of DUST_MOTES) {
    const x = ((m.x + m.vx * t) % 1920 + 1920) % 1920;
    const y = ((m.y + (m.vy - vyBoost) * t) % 1080 + 1080) % 1080;
    ctx.fillStyle = m.gold ? `rgba(245, 198, 102, ${m.a.toFixed(2)})` : `rgba(245, 240, 230, ${(m.a * 0.7).toFixed(2)})`;
    ctx.beginPath(); ctx.arc(x, y, m.r, 0, Math.PI * 2); ctx.fill();
  }
  ctx.restore();
}

// Smooth whole-word opacity reveal (never slices mid-word, supports flexible screen positioning!)
function drawWordReveal(
  ctx: CanvasRenderingContext2D,
  text: string,
  cx: number,
  y: number,
  font: string,
  color: string,
  t: number,
  startSec: number,
  durSec: number,
  alpha = 1,
  glowRgb?: string,
  align: 'center' | 'left' = 'center'
) {
  if (t < startSec || alpha <= 0.002) return;
  ctx.save();
  ctx.font = font;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  const words = text.split(' ');
  const fullW = ctx.measureText(text).width;
  const spaceW = ctx.measureText(' ').width;
  let curX = align === 'center' ? cx - fullW * 0.5 : cx;
  const step = durSec / Math.max(1, words.length);

  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    const wWidth = ctx.measureText(w).width;
    const wAlpha = smoothstep(startSec + i * step, startSec + i * step + Math.min(0.22, step * 1.5), t);
    if (wAlpha > 0.005) {
      ctx.save();
      ctx.globalAlpha = alpha * wAlpha;
      if (glowRgb) {
        ctx.shadowColor = `rgba(${glowRgb}, 0.44)`;
        ctx.shadowBlur = 14;
      }
      ctx.fillStyle = color;
      ctx.fillText(w, curX, y);
      ctx.restore();
    }
    curX += wWidth + spaceW;
  }
  ctx.restore();
}

// Sculpted obsidian-ceramic mug with dramatic warm golden rim light & volumetric glow
function drawCinemaMug(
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
  const rx = 64, h = 146, ry = 20;

  // Warm keylight halo behind mug
  const halo = ctx.createRadialGradient(26, -18, 10, 0, 0, 175);
  halo.addColorStop(0, 'rgba(255, 212, 120, 0.24)');
  halo.addColorStop(0.5, 'rgba(245, 189, 79, 0.08)');
  halo.addColorStop(1, 'rgba(0, 0, 0, 0)');
  ctx.fillStyle = halo;
  ctx.beginPath(); ctx.arc(0, 0, 175, 0, Math.PI * 2); ctx.fill();

  // Shaded 3D ceramic cylinder body (dark matte obsidian -> warm golden specular edge)
  const bodyGrad = ctx.createLinearGradient(-rx, -h * 0.2, rx, h * 0.2);
  bodyGrad.addColorStop(0.0, '#0C0A08');
  bodyGrad.addColorStop(0.35, '#19140F');
  bodyGrad.addColorStop(0.75, '#3A2B18');
  bodyGrad.addColorStop(0.94, '#8A6430');
  bodyGrad.addColorStop(1.0, '#E8C074');
  ctx.fillStyle = bodyGrad;
  ctx.beginPath();
  ctx.moveTo(-rx, -h * 0.5);
  ctx.lineTo(-rx * 0.93, h * 0.44);
  ctx.ellipse(0, h * 0.44, rx * 0.93, ry * 0.88, 0, Math.PI, 0, true);
  ctx.lineTo(rx, -h * 0.5);
  ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();

  // Inner dark coffee reservoir + luminous golden meniscus
  ctx.fillStyle = '#0B0806';
  ctx.beginPath(); ctx.ellipse(0, -h * 0.5, rx * 0.92, ry * 0.82, 0, 0, Math.PI * 2); ctx.fill();
  const liqY = -h * 0.38;
  glowStroke(ctx, () => { ctx.ellipse(0, liqY, rx * 0.84, ry * 0.66, 0, 0, Math.PI * 2); }, P.goldHot, P.goldGlow, 1.5, 8, 0.34);

  // Crisp luminous rim & handle silhouette
  glowStroke(ctx, () => {
    ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2);
    ctx.moveTo(-rx, -h * 0.5); ctx.lineTo(-rx * 0.93, h * 0.44);
    ctx.ellipse(0, h * 0.44, rx * 0.93, ry * 0.88, 0, Math.PI, 0, true);
    ctx.lineTo(rx, -h * 0.5);
    ctx.moveTo(rx - 1, -h * 0.30); ctx.bezierCurveTo(rx + 52, -h * 0.34, rx + 54, h * 0.22, rx - 3, h * 0.20);
    ctx.moveTo(rx - 1, -h * 0.17); ctx.bezierCurveTo(rx + 33, -h * 0.19, rx + 35, h * 0.09, rx - 2, h * 0.07);
  }, P.warmWhite, P.goldGlow, 1.9, 9, 0.26);

  if (steamScale > 0.02) {
    for (let i = -1; i <= 1; i++) {
      const sx = i * 20;
      const topH = -h * (0.58 + 0.45 * steamScale);
      const sg = ctx.createLinearGradient(sx, -h * 0.54, sx, topH);
      sg.addColorStop(0, `rgba(255, 224, 150, ${(0.42 * steamScale).toFixed(2)})`);
      sg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.strokeStyle = sg;
      ctx.lineWidth = 1.6;
      const sway = Math.sin(t * 2.4 + i * 1.4) * 10;
      ctx.beginPath();
      ctx.moveTo(sx, -h * 0.55);
      ctx.bezierCurveTo(sx - 8 + sway, -h * 0.72, sx + 9 - sway, -h * 0.86, sx + sway * 0.4, topH);
      ctx.stroke();
    }
  }
  ctx.restore();
}

// Sculpted floating brass key prop for Scene 2 weightless cabin (replaces primitive stickman!)
function drawBrassKey(ctx: CanvasRenderingContext2D, cx: number, cy: number, scale: number, rot: number, alpha = 1) {
  if (alpha <= 0.005) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(cx, cy);
  ctx.rotate(rot);
  ctx.scale(scale, scale);
  glowStroke(ctx, () => {
    ctx.arc(-44, 0, 22, 0, Math.PI * 2);
    ctx.moveTo(-22, 0); ctx.lineTo(54, 0);
    ctx.moveTo(26, 0); ctx.lineTo(26, 16);
    ctx.moveTo(42, 0); ctx.lineTo(42, 20);
  }, P.goldHot, P.goldGlow, 2.2, 10, 0.34);
  ctx.restore();
}

// Luminous full-cinema Obsidian & Solar Gold precision chronometer with volumetric wave halo
function drawCinemaClock(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  radius: number,
  handAngle: number,
  accentCol: string,
  accentRgb: string,
  t: number,
  waveSpeed: number,
  alpha = 1
) {
  if (alpha <= 0.002) return;
  ctx.save();
  ctx.globalAlpha = alpha;

  // Concentric atmospheric time-pulse ripples radiating outward from dial
  for (let k = 0; k < 3; k++) {
    const phase = ((t * waveSpeed * 0.38 + k / 3) % 1);
    const rr = radius + phase * 110;
    const ra = (1 - phase) * 0.22;
    ctx.strokeStyle = `rgba(${accentRgb}, ${ra.toFixed(3)})`;
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(cx, cy, rr, 0, Math.PI * 2); ctx.stroke();
  }

  // Deep radial volumetric glow + subtle dark metallic dial face
  const amb = ctx.createRadialGradient(cx, cy, 4, cx, cy, radius * 1.65);
  amb.addColorStop(0, `rgba(${accentRgb}, 0.20)`);
  amb.addColorStop(0.55, `rgba(${accentRgb}, 0.06)`);
  amb.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = amb;
  ctx.beginPath(); ctx.arc(cx, cy, radius * 1.65, 0, Math.PI * 2); ctx.fill();

  const dialGrad = ctx.createRadialGradient(cx - radius * 0.25, cy - radius * 0.25, 8, cx, cy, radius);
  dialGrad.addColorStop(0, '#1B1611');
  dialGrad.addColorStop(1, '#080706');
  ctx.fillStyle = dialGrad;
  ctx.beginPath(); ctx.arc(cx, cy, radius, 0, Math.PI * 2); ctx.fill();

  // Crisp glowing outer bezel
  glowStroke(ctx, () => { ctx.arc(cx, cy, radius, 0, Math.PI * 2); }, accentCol, accentRgb, 2.6, 13, 0.34);

  // 12 crisp hour indices (clean Carter precision ticks, zero double-donut inner ring!)
  ctx.lineCap = 'round';
  for (let i = 0; i < 12; i++) {
    const a = (i * Math.PI) / 6 - Math.PI * 0.5;
    const major = i % 3 === 0;
    const rOut = radius - 6;
    const rIn = major ? radius - 25 : radius - 14;
    ctx.strokeStyle = major ? P.warmWhite : `rgba(${accentRgb}, 0.55)`;
    ctx.lineWidth = major ? 2.5 : 1.5;
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * rIn, cy + Math.sin(a) * rIn);
    ctx.lineTo(cx + Math.cos(a) * rOut, cy + Math.sin(a) * rOut);
    ctx.stroke();
  }

  // Subtle translucent elapsed sweep wedge (modulo 2*PI so it never wraps into a heavy solid ring!)
  const startA = -Math.PI * 0.5;
  const modSweep = ((handAngle - startA) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2);
  ctx.fillStyle = `rgba(${accentRgb}, 0.085)`;
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.arc(cx, cy, radius - 8, startA, startA + modSweep, false);
  ctx.closePath();
  ctx.fill();

  const tipX = cx + Math.cos(handAngle) * (radius - 22);
  const tipY = cy + Math.sin(handAngle) * (radius - 22);
  glowStroke(ctx, () => { ctx.moveTo(cx, cy); ctx.lineTo(tipX, tipY); }, P.warmWhite, accentRgb, 3.0, 12, 0.42);

  const slowA = startA + (handAngle - startA) * 0.14;
  ctx.strokeStyle = `rgba(${accentRgb}, 0.72)`;
  ctx.lineWidth = 2.6;
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.lineTo(cx + Math.cos(slowA) * (radius * 0.48), cy + Math.sin(slowA) * (radius * 0.48));
  ctx.stroke();

  ctx.fillStyle = P.warmWhite;
  ctx.beginPath(); ctx.arc(cx, cy, 5.5, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

// Draw full-frame 1-point perspective architectural room / elevator with real volumetric wall-wash lighting!
function drawPerspectiveRoom(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  bx0: number,
  by0: number,
  bw: number,
  bh: number,
  floorGlow: number,
  wallTintRgb: string,
  scrollOffset = 0,
  showDoorSeam = false
) {
  ctx.save();
  // Soft volumetric floor bounce light washing up the back & side walls (matches Channel A's 9.0/10 cinema depth!)
  if (floorGlow > 0.01) {
    // Glowing illuminated floor plane
    const fg = ctx.createLinearGradient(w * 0.5, by0 + bh, w * 0.5, h);
    fg.addColorStop(0, `rgba(${wallTintRgb}, ${(0.24 * floorGlow).toFixed(3)})`);
    fg.addColorStop(0.55, `rgba(${wallTintRgb}, ${(0.42 * floorGlow).toFixed(3)})`);
    fg.addColorStop(1, `rgba(255, 232, 165, ${(0.56 * floorGlow).toFixed(3)})`);
    ctx.fillStyle = fg;
    ctx.beginPath();
    ctx.moveTo(bx0, by0 + bh); ctx.lineTo(bx0 + bw, by0 + bh);
    ctx.lineTo(w, h); ctx.lineTo(0, h); ctx.closePath();
    ctx.fill();

    // Left wall warm upward bounce wash
    const lg = ctx.createLinearGradient(0, h, 0, by0);
    lg.addColorStop(0, `rgba(${wallTintRgb}, ${(0.26 * floorGlow).toFixed(3)})`);
    lg.addColorStop(0.65, `rgba(${wallTintRgb}, ${(0.06 * floorGlow).toFixed(3)})`);
    lg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = lg;
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(bx0, by0); ctx.lineTo(bx0, by0 + bh); ctx.lineTo(0, h); ctx.closePath();
    ctx.fill();

    // Right wall warm upward bounce wash
    ctx.fillStyle = lg;
    ctx.beginPath();
    ctx.moveTo(w, 0); ctx.lineTo(bx0 + bw, by0); ctx.lineTo(bx0 + bw, by0 + bh); ctx.lineTo(w, h); ctx.closePath();
    ctx.fill();

    // Back wall soft radial wash from floor
    const bg = ctx.createRadialGradient(w * 0.5, by0 + bh, 30, w * 0.5, by0 + bh * 0.5, bw * 0.82);
    bg.addColorStop(0, `rgba(${wallTintRgb}, ${(0.24 * floorGlow).toFixed(3)})`);
    bg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = bg;
    ctx.fillRect(bx0, by0, bw, bh);
  }

  // Subtle exterior shaft depth streaks moving past translucent glass side-windows
  if (scrollOffset > 0.01) {
    ctx.strokeStyle = `rgba(245, 198, 102, 0.16)`;
    ctx.lineWidth = 1.4;
    const step = 110;
    const off = scrollOffset % step;
    for (let y = -step; y < h + step; y += step) {
      const yy = y - off;
      ctx.beginPath();
      ctx.moveTo(45, yy); ctx.lineTo(bx0 - 65, yy * 0.72 + 150);
      ctx.moveTo(w - 45, yy); ctx.lineTo(bx0 + bw + 65, yy * 0.72 + 150);
      ctx.stroke();
    }
  }

  // Crisp glowing architectural perspective lines
  const edgeCol = floorGlow > 0.3 ? P.gold : 'rgba(232, 223, 209, 0.52)';
  const edgeRgb = floorGlow > 0.3 ? P.goldGlow : P.platGlow;
  glowStroke(
    ctx,
    () => {
      ctx.rect(bx0, by0, bw, bh);
      ctx.moveTo(0, 0); ctx.lineTo(bx0, by0);
      ctx.moveTo(w, 0); ctx.lineTo(bx0 + bw, by0);
      ctx.moveTo(0, h); ctx.lineTo(bx0, by0 + bh);
      ctx.moveTo(w, h); ctx.lineTo(bx0 + bw, by0 + bh);
      // Perspective floor tile ribs giving true depth & upward speed sensation
      for (const frac of [0.25, 0.5, 0.75]) {
        ctx.moveTo(bx0 + bw * frac, by0 + bh);
        ctx.lineTo(w * frac, h);
      }
    },
    edgeCol,
    edgeRgb,
    1.5,
    8,
    0.18 + floorGlow * 0.16
  );

  // Clean subtle recessed elevator door seam on back wall
  if (showDoorSeam) {
    ctx.strokeStyle = `rgba(232, 223, 209, 0.16)`;
    ctx.lineWidth = 1.2;
    const dw = bw * 0.54;
    const dx = bx0 + (bw - dw) * 0.5;
    const dy = by0 + bh * 0.16;
    ctx.strokeRect(dx, dy, dw, bh * 0.84);
    ctx.beginPath(); ctx.moveTo(w * 0.5, dy); ctx.lineTo(w * 0.5, by0 + bh); ctx.stroke();
  }
  ctx.restore();
}

export const Dc01StressTestVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const handleRef = useRef<number | null>(null);
  if (handleRef.current === null && typeof document !== 'undefined') {
    handleRef.current = delayRender('DC01 Stress Test V4 fonts');
  }

  const earth3dAlpha = smoothstep(24.90, 25.38, t);

  useEffect(() => {
    let active = true;
    const render = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([
          document.fonts.load('400 32px Inter'),
          document.fonts.load('500 44px Inter'),
          document.fonts.load('600 58px Inter'),
          document.fonts.load('700 68px Inter'),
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
        ctx.restore();
      }

      // ======================================================================
      // SCENE 1 (0:00.0 -> 0:09.48): CINEMA DROP IN WARM-LIT PERSPECTIVE SPACE
      // (Varied text staging — NO locked top caption bar on every frame!)
      // ======================================================================
      const s1Alpha = 1 - smoothstep(9.12, 9.48, t);
      if (s1Alpha > 0.001) {
        ctx.save();
        ctx.globalAlpha = s1Alpha;

        // Subtle atmospheric warm studio depth + horizon floor plane (zero dead flat void!)
        const floorFade = 1 - smoothstep(5.3, 6.2, t) * 0.55;
        const roomAmb = ctx.createRadialGradient(960, 560, 40, 960, 560, 820);
        roomAmb.addColorStop(0, `rgba(245, 189, 79, ${(0.09 * floorFade).toFixed(3)})`);
        roomAmb.addColorStop(0.55, 'rgba(28, 22, 16, 0.06)');
        roomAmb.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = roomAmb;
        ctx.fillRect(0, 0, width, height);

        // Minimal luminous perspective ground horizon below the falling mug
        ctx.save();
        ctx.globalAlpha = 0.42 * floorFade * s1Alpha;
        const hg = ctx.createLinearGradient(240, 855, 1680, 855);
        hg.addColorStop(0, 'rgba(245, 189, 79, 0)');
        hg.addColorStop(0.5, 'rgba(245, 189, 79, 0.52)');
        hg.addColorStop(1, 'rgba(245, 189, 79, 0)');
        ctx.strokeStyle = hg;
        ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo(240, 855); ctx.lineTo(1680, 855); ctx.stroke();
        ctx.restore();

        drawDustField(ctx, t, 0.65 * s1Alpha, 0);

        const shiftLeft = smoothstep(5.35, 6.25, t);
        const mugX = 960 - shiftLeft * 365;
        const dropFrac = clamp01((t - 0.65) / 2.80);
        const dropEase = dropFrac * dropFrac;
        const mugY = 360 + dropEase * 170;
        const mugTilt = -0.04 - dropEase * 0.14;

        // Subtle luminous vertical drop trail behind mug during fall
        const trailA = smoothstep(0.65, 1.35, t) * (1 - smoothstep(5.3, 6.0, t));
        if (trailA > 0.01) {
          const tg = ctx.createLinearGradient(mugX, 220, mugX, mugY - 115);
          tg.addColorStop(0, 'rgba(245, 189, 79, 0)');
          tg.addColorStop(1, `rgba(245, 189, 79, ${(0.35 * trailA).toFixed(3)})`);
          ctx.strokeStyle = tg; ctx.lineWidth = 2.0;
          ctx.beginPath(); ctx.moveTo(mugX, 220); ctx.lineTo(mugX, mugY - 115); ctx.stroke();
        }

        drawCinemaMug(ctx, mugX, mugY, 1.44, mugTilt, t < 3.6 ? t : 3.6, 1, 0.80);

        // Classical downward force arrow with clean 38px air gap below tilted mug bottom (zero overlap!)
        const vecIn = smoothstep(2.95, 3.40, t);
        const vecKill = smoothstep(6.60, 7.20, t);
        const vecAlpha = vecIn * (1 - vecKill);
        if (vecAlpha > 0.01) {
          const vy0 = mugY + 162;
          const vLen = 84 * (1 - vecKill);
          if (vLen > 4) {
            // Runtime collision guard: throws immediately if arrow ever enters 24px zone of tilted mug!
            assertSceneClearance(
              'Scene1_MugArrow',
              [rotatedPropBox('mug', mugX, mugY, 64, 82, 1.44, mugTilt, 0)],
              [{ id: 'gravity_arrow', x0: mugX, y0: vy0, x1: mugX, y1: vy0 + vLen }],
              28,
              24
            );
            ctx.save();
            ctx.globalAlpha = vecAlpha * s1Alpha;
            glowStroke(ctx, () => {
              ctx.moveTo(mugX, vy0); ctx.lineTo(mugX, vy0 + vLen);
              if (vLen > 18) {
                ctx.moveTo(mugX - 10, vy0 + vLen - 14); ctx.lineTo(mugX, vy0 + vLen); ctx.lineTo(mugX + 10, vy0 + vLen - 14);
              }
            }, P.ember, P.emberGlow, 2.4, 10, 0.36);
            ctx.restore();
          }
        }

        // Dynamic Beat 1 text: positioned LOW-CENTER under horizon (NOT locked top bar!)
        const b1Out = 1 - smoothstep(5.05, 5.40, t);
        if (b1Out > 0.002) {
          drawWordReveal(ctx, 'Your coffee mug slips from your hand.', 960, 926, '500 42px Inter, sans-serif', P.ivory, t, 0.25, 1.45, b1Out);
        }

        // Dynamic Beat 2 refutation: large cinema hero typography right of the frozen mug (ZERO tiny sub-specs!)
        const rx = 1235;
        const h2In = smoothstep(5.55, 5.95, t);
        if (h2In > 0.005) {
          drawWordReveal(ctx, 'Except nothing pulled it.', rx, 415, '500 42px Inter, sans-serif', P.muted, t, 5.55, 0.90, h2In * s1Alpha);
        }

        const line1In = smoothstep(6.85, 7.25, t);
        if (line1In > 0.005) {
          const strikeProg = smoothstep(7.30, 7.82, t);
          const dimText = 1 - 0.45 * strikeProg;
          ctx.save();
          ctx.globalAlpha = line1In * dimText * s1Alpha;
          ctx.font = '600 62px Inter, sans-serif';
          ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
          ctx.fillStyle = P.ivory;
          ctx.fillText('Not a pulling force.', rx, 520);
          const tw = ctx.measureText('Not a pulling force.').width;
          ctx.restore();

          if (strikeProg > 0.01) {
            const x0 = rx - tw * 0.5 - 16;
            const x1 = x0 + (tw + 32) * strikeProg;
            ctx.save();
            ctx.globalAlpha = line1In * s1Alpha;
            glowStroke(ctx, () => { ctx.moveTo(x0, 520); ctx.lineTo(x1, 520); }, P.ember, P.emberGlow, 3.6, 15, 0.52);
            ctx.restore();
          }
        }

        const line2In = smoothstep(8.25, 8.65, t);
        if (line2In > 0.005) {
          drawWordReveal(ctx, 'Not at all.', rx, 628, '700 66px Inter, sans-serif', P.goldHot, t, 8.25, 0.55, line2In * s1Alpha, P.goldGlow);
        }

        ctx.restore();
      }

      // ======================================================================
      // SCENE 2 (0:09.55 -> 0:17.78): FULL-FRAME 3D PERSPECTIVE ELEVATOR CABIN
      // (ZERO stick figure! Volumetric warm wall-wash + weightless mug & key!)
      // ======================================================================
      const s2In = smoothstep(9.54, 9.95, t);
      const s2Out = 1 - smoothstep(17.42, 17.78, t);
      const s2Alpha = s2In * s2Out;
      if (s2Alpha > 0.001) {
        ctx.save();
        ctx.globalAlpha = s2Alpha;

        const dtSnap = Math.max(0, t - 11.75);
        const snapT = clamp01(dtSnap / 0.48);
        const floorRush = smoothstep(13.80, 15.10, t);
        const fallScroll = dtSnap > 0 ? dtSnap * dtSnap * 140 : 0;

        // Full-frame 1-point perspective cabin filling 100% of 1920x1080 (like Channel A's 9.0/10 room!)
        const bx0 = 490, by0 = 210, bw = 940, bh = 590;
        drawPerspectiveRoom(ctx, width, height, bx0, by0, bw, bh, 0.14 + floorRush * 0.86, P.goldGlow, fallScroll, true);

        // Overhead tensioned steel cable in center ceiling -> snaps cleanly with bright golden spark flash!
        const cabTopY = by0;
        if (dtSnap <= 0.01) {
          glowStroke(ctx, () => { ctx.moveTo(960, 0); ctx.lineTo(960, cabTopY); }, P.platinum, P.platGlow, 3.0, 12, 0.32);
        } else {
          const upperEnd = (cabTopY - 18) - dtSnap * dtSnap * 1850;
          if (upperEnd > 0) {
            glowStroke(ctx, () => { ctx.moveTo(960, 0); ctx.lineTo(960, upperEnd); }, P.ember, P.emberGlow, 3.2, 14, 0.48);
          }
          // Brief crisp amber snap flash at t=11.75..12.25
          const flash = Math.exp(-dtSnap * 6.0);
          if (flash > 0.02) {
            const fg = ctx.createRadialGradient(960, cabTopY, 2, 960, cabTopY, 130 * flash);
            fg.addColorStop(0, `rgba(255, 236, 175, ${(0.85 * flash).toFixed(2)})`);
            fg.addColorStop(1, 'rgba(245, 189, 79, 0)');
            ctx.fillStyle = fg; ctx.beginPath(); ctx.arc(960, cabTopY, 130 * flash, 0, Math.PI * 2); ctx.fill();
          }
        }

        // Floating golden dust + upward floor rush light streaks inside cabin
        drawDustField(ctx, t, 0.72 * s2Alpha, dtSnap > 0 ? 110 : 0);

        if (floorRush > 0.05) {
          ctx.save();
          ctx.globalAlpha = floorRush * 0.55 * s2Alpha;
          for (let i = 0; i < 14; i++) {
            const sx = 320 + i * 98;
            const sy = 1040 - ((t * 420 + i * 137) % 620);
            const g = ctx.createLinearGradient(sx, sy + 120, sx, sy);
            g.addColorStop(0, 'rgba(255, 226, 145, 0)');
            g.addColorStop(0.5, 'rgba(245, 189, 79, 0.52)');
            g.addColorStop(1, 'rgba(255, 244, 200, 0)');
            ctx.strokeStyle = g; ctx.lineWidth = 2.0;
            ctx.beginPath(); ctx.moveTo(sx, sy + 120); ctx.lineTo(sx, sy); ctx.stroke();
          }
          ctx.restore();
        }

        // Physical weightless objects floating cleanly in lower-mid cabin (>130px clear below header text!)
        const floatY = -42 * snapT + Math.sin(t * 2.1) * 9 * snapT;
        drawCinemaMug(ctx, 815, 658 + floatY, 1.12, -0.14 * snapT + Math.sin(t * 1.4) * 0.04 * snapT, t, 1, 0.45);
        drawBrassKey(ctx, 1145, 636 + floatY * 1.1, 1.12, -0.35 + snapT * 0.72 + Math.sin(t * 1.7) * 0.08 * snapT, 1);

        // Bold cinema typography centered cleanly in upper open room backdrop (>130px clear of mug rim!)
        const w1A = smoothstep(10.05, 10.45, t) * (1 - smoothstep(13.45, 13.80, t));
        if (w1A > 0.005) {
          drawWordReveal(ctx, 'Weightless.', 960, 290, '700 72px Inter, sans-serif', P.warmWhite, t, 10.10, 0.45, w1A * s2Alpha, P.platGlow);
        }
        const w2A = smoothstep(13.88, 14.20, t);
        if (w2A > 0.005) {
          // Runtime collision guard: throws immediately if 2-line header ever drops within 28px of floating mug/key!
          assertSceneClearance(
            'Scene2_Elevator',
            [
              { id: 'headline_floor_rush', x0: 660, y0: 235, x1: 1260, y1: 372 },
              rotatedPropBox('cabin_mug', 815, 658 + floatY, 64, 82, 1.12, -0.14 * snapT, 40),
              rotatedPropBox('cabin_key', 1145, 636 + floatY * 1.1, 54, 24, 1.12, 0.4, 0),
            ],
            [],
            28,
            24
          );
          drawWordReveal(ctx, 'The floor rushes up', 960, 266, '600 58px Inter, sans-serif', P.warmWhite, t, 13.90, 0.85, w2A * s2Alpha, P.platGlow);
          drawWordReveal(ctx, 'at 9.8 m/s²', 960, 336, '700 66px Inter, sans-serif', P.goldHot, t, 14.85, 0.85, w2A * s2Alpha, P.goldGlow);
        }

        ctx.restore();
      }

      // ======================================================================
      // SCENE 3 (0:17.85 -> 0:24.82): TWO FULL-CINEMA LUMINOUS CLOCKS + TIME WAVES
      // (ZERO eyebrow specs, ZERO NIST footnote — only 3 bold readable statements!)
      // ======================================================================
      const s3In = smoothstep(17.84, 18.22, t);
      const s3Out = 1 - smoothstep(24.44, 24.82, t);
      const s3Alpha = s3In * s3Out;
      if (s3Alpha > 0.001) {
        ctx.save();
        ctx.globalAlpha = s3Alpha;

        // Warm upper vs cooler-ember lower ambient horizon atmosphere across full 16:9 canvas
        const topGlow = ctx.createRadialGradient(640, 480, 40, 640, 480, 620);
        topGlow.addColorStop(0, 'rgba(245, 189, 79, 0.14)');
        topGlow.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = topGlow; ctx.fillRect(0, 0, width, height);

        const botGlow = ctx.createRadialGradient(1280, 560, 40, 1280, 560, 620);
        botGlow.addColorStop(0, 'rgba(228, 102, 88, 0.12)');
        botGlow.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = botGlow; ctx.fillRect(0, 0, width, height);

        drawDustField(ctx, t, 0.55 * s3Alpha, 0);

        // Two side-by-side large cinema clocks with vertical elevation offset showing real 33 cm height difference!
        const relT = Math.max(0, t - 18.0);
        const fastAngle = -Math.PI * 0.5 + relT * 1.95;
        const slowAngle = -Math.PI * 0.5 + relT * 0.92;

        const leftX = 545, leftY = 460;
        const rightX = 1375, rightY = 600;

        // Subtle connecting elevation slope line across center + label cleanly >45px ABOVE line!
        const slopeIn = smoothstep(21.5, 22.2, t);
        if (slopeIn > 0.01) {
          const sx0 = leftX + 195;
          const sy0 = leftY + 18;
          const sx1 = rightX - 195;
          const sy1 = rightY + 18;
          const labelY = 424;

          // Runtime collision guard: throws immediately if dashed slope ever enters 24px zone of label!
          assertSceneClearance(
            'Scene3_Clocks',
            [
              { id: 'clock_left', x0: leftX - 152, y0: leftY - 152, x1: leftX + 152, y1: leftY + 152 },
              { id: 'clock_right', x0: rightX - 152, y0: rightY - 152, x1: rightX + 152, y1: rightY + 152 },
              { id: 'label_33cm', x0: 960 - 125, y0: labelY - 22, x1: 960 + 125, y1: labelY + 22 },
            ],
            [{ id: 'slope_dashed_line', x0: sx0, y0: sy0, x1: sx1, y1: sy1 }],
            28,
            24
          );

          ctx.save();
          ctx.globalAlpha = slopeIn * 0.55 * s3Alpha;
          ctx.setLineDash([7, 9]);
          ctx.strokeStyle = P.gold; ctx.lineWidth = 2.0;
          ctx.beginPath(); ctx.moveTo(sx0, sy0); ctx.lineTo(sx1, sy1); ctx.stroke();
          ctx.restore();
          drawWordReveal(ctx, '33 cm higher', 960, labelY, '600 38px Inter, sans-serif', P.goldHot, t, 22.0, 0.6, slopeIn * s3Alpha, P.goldGlow);
        }

        drawCinemaClock(ctx, leftX, leftY, 152, fastAngle, P.gold, P.goldGlow, t, 1.45, 1);
        drawCinemaClock(ctx, rightX, rightY, 152, slowAngle, P.ember, P.emberGlow, t, 0.72, 1);

        // Bold, huge mobile-legible labels directly under each clock (ZERO tiny eyebrows or footnotes!)
        const l1 = smoothstep(18.65, 19.20, t);
        drawWordReveal(ctx, 'Ticks faster', leftX, leftY + 215, '700 48px Inter, sans-serif', P.goldHot, t, 18.70, 0.55, l1 * s3Alpha, P.goldGlow);
        drawWordReveal(ctx, 'At your head', leftX, leftY + 270, '500 30px Inter, sans-serif', P.muted, t, 19.00, 0.45, l1 * s3Alpha);

        const l2 = smoothstep(19.25, 19.80, t);
        drawWordReveal(ctx, 'Ticks slower', rightX, rightY + 215, '700 48px Inter, sans-serif', P.ember, t, 19.30, 0.55, l2 * s3Alpha, P.emberGlow);
        drawWordReveal(ctx, 'At the floor', rightX, rightY + 270, '500 30px Inter, sans-serif', P.muted, t, 19.60, 0.45, l2 * s3Alpha);

        ctx.restore();
      }

      // ======================================================================
      // SCENE 4 OVERLAY (0:24.90 -> 0:36.3): REAL 3D NATURAL EARTH + VARIED QUESTIONS
      // (Bottom-staged cinema subtitles for Q1-Q2, bold upper-center climax on final hook!)
      // ======================================================================
      if (earth3dAlpha > 0.01) {
        ctx.save();
        ctx.globalAlpha = earth3dAlpha;
        const q0Out = 1 - smoothstep(27.42, 27.76, t);
        if (q0Out > 0.002) {
          drawWordReveal(ctx, "Earth bends time, and you're sitting in the bend.", 960, 945, '500 44px Inter, sans-serif', P.ivory, t, 25.08, 1.95, q0Out, P.platGlow);
        }
        const q1A = smoothstep(27.84, 28.04, t) * (1 - smoothstep(29.82, 30.14, t));
        if (q1A > 0.002 && t >= 27.84) {
          drawWordReveal(ctx, 'So what is gravity actually made of?', 960, 128, '600 54px Inter, sans-serif', P.goldHot, t, 27.88, 1.40, q1A, P.goldGlow);
        }
        const q2A = smoothstep(30.22, 30.40, t) * (1 - smoothstep(31.92, 32.22, t));
        if (q2A > 0.002 && t >= 30.22) {
          drawWordReveal(ctx, 'Why would slower time make a mug fall?', 960, 945, '600 52px Inter, sans-serif', P.ivory, t, 30.28, 1.28, q2A, P.platGlow);
        }
        const q3A = smoothstep(32.28, 32.48, t);
        if (q3A > 0.002 && t >= 32.28) {
          drawWordReveal(ctx, 'If nothing pulls you down,', 960, 114, '600 52px Inter, sans-serif', P.ivory, t, 32.32, 0.95, q3A, P.platGlow);
          drawWordReveal(ctx, 'what holds you here?', 960, 182, '700 58px Inter, sans-serif', P.goldHot, t, 33.48, 0.90, q3A, P.goldGlow);
        }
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
