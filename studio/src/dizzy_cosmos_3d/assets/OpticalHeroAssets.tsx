import React, { useEffect, useRef } from 'react';
import { continueRender, delayRender, useCurrentFrame } from 'remotion';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/jetbrains-mono/500.css';
import '@fontsource/jetbrains-mono/600.css';
import { drawMinimalistGoldClock, mulberry32 } from '../primitives';
import { CinemaTheme } from './ThreeHeroAssets';

interface OpticalThemeCfg {
  bgCenter: string;
  bgMid: string;
  bgEdge: string;
  primary: string;
  primaryGlowRgb: string;
  accent: string;
  accentGlowRgb: string;
  danger: string;
  dangerGlowRgb: string;
  white: string;
  cardFill: string;
  glassFill: string;
  glassTint: string;
}

const OPTICAL_THEMES: Record<CinemaTheme, OpticalThemeCfg> = {
  // 1. INTERSTELLAR OBSIDIAN & SOLAR GOLD (Pure black + platinum ivory + molten gold)
  gold: {
    bgCenter: '#0A0806',
    bgMid: '#030303',
    bgEdge: '#000000',
    primary: '#E8DFD1',
    primaryGlowRgb: '232, 223, 209',
    accent: '#F2B84B',
    accentGlowRgb: '242, 184, 75',
    danger: '#E06458',
    dangerGlowRgb: '224, 100, 88',
    white: '#FAF6F0',
    cardFill: 'rgba(14, 12, 10, 0.84)',
    glassFill: 'rgba(22, 19, 16, 0.72)',
    glassTint: 'rgba(242, 184, 75, 0.14)',
  },
  // 2. EDITORIAL CHARCOAL, WARM IVORY & EMBER (Veritasium / A24 documentary)
  editorial: {
    bgCenter: '#12100E',
    bgMid: '#090807',
    bgEdge: '#040404',
    primary: '#5EC2A6',
    primaryGlowRgb: '94, 194, 166',
    accent: '#E59A3C',
    accentGlowRgb: '229, 154, 60',
    danger: '#E06354',
    dangerGlowRgb: '224, 99, 84',
    white: '#F7F1E3',
    cardFill: 'rgba(18, 16, 14, 0.86)',
    glassFill: 'rgba(24, 22, 19, 0.74)',
    glassTint: 'rgba(94, 194, 166, 0.14)',
  },
  // 3. OBSIDIAN SILVER, CHAMPAGNE & AMETHYST (JWST Luxury Dark Mode)
  violet: {
    bgCenter: '#0C0915',
    bgMid: '#040308',
    bgEdge: '#000000',
    primary: '#C4B5FD',
    primaryGlowRgb: '196, 181, 253',
    accent: '#F0CE7E',
    accentGlowRgb: '240, 206, 126',
    danger: '#F45D7B',
    dangerGlowRgb: '244, 93, 123',
    white: '#F5F3FF',
    cardFill: 'rgba(14, 11, 24, 0.85)',
    glassFill: 'rgba(20, 16, 34, 0.74)',
    glassTint: 'rgba(196, 181, 253, 0.15)',
  },
};

function drawBackdrop(ctx: CanvasRenderingContext2D, w: number, h: number, seed: number, th: OpticalThemeCfg) {
  const bg = ctx.createRadialGradient(w * 0.5, h * 0.44, 40, w * 0.5, h * 0.5, w * 0.72);
  bg.addColorStop(0, th.bgCenter);
  bg.addColorStop(0.55, th.bgMid);
  bg.addColorStop(1, th.bgEdge);
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, w, h);

  ctx.strokeStyle = 'rgba(220, 214, 205, 0.045)';
  ctx.lineWidth = 1;
  for (let x = 120; x < w; x += 120) {
    for (let y = 120; y < h; y += 120) {
      ctx.beginPath(); ctx.moveTo(x - 4, y); ctx.lineTo(x + 4, y); ctx.moveTo(x, y - 4); ctx.lineTo(x, y + 4); ctx.stroke();
    }
  }
  const rng = mulberry32(seed);
  for (let i = 0; i < 130; i++) {
    ctx.fillStyle = `rgba(244, 236, 224, ${(0.08 + rng() * 0.36).toFixed(3)})`;
    ctx.beginPath(); ctx.arc(rng() * w, rng() * h, 0.6 + rng() * 1.3, 0, Math.PI * 2); ctx.fill();
  }
}

function drawGlowStroke(
  ctx: CanvasRenderingContext2D,
  drawPath: () => void,
  coreColor: string,
  glowRgb: string,
  coreW = 1.7,
  glowW = 8,
  glowAlpha = 0.22
) {
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.beginPath(); drawPath(); ctx.strokeStyle = `rgba(${glowRgb}, ${glowAlpha})`; ctx.lineWidth = glowW; ctx.stroke();
  ctx.beginPath(); drawPath(); ctx.strokeStyle = `rgba(${glowRgb}, ${(glowAlpha * 1.5).toFixed(2)})`; ctx.lineWidth = coreW * 2.0; ctx.stroke();
  ctx.beginPath(); drawPath(); ctx.strokeStyle = coreColor; ctx.lineWidth = coreW; ctx.stroke();
  ctx.restore();
}

function drawOpticalObserver(
  ctx: CanvasRenderingContext2D,
  footX: number,
  footY: number,
  heightPx: number,
  color: string,
  glowRgb: string
) {
  ctx.save();
  const s = heightPx / 180, headR = 11.5 * s, hipY = footY - 82 * s, neckY = footY - 144 * s, headY = neckY - headR - 5 * s;
  drawGlowStroke(
    ctx,
    () => {
      ctx.moveTo(footX + headR, headY); ctx.arc(footX, headY, headR, 0, Math.PI * 2);
      ctx.moveTo(footX + 6 * s, neckY); ctx.lineTo(footX - 4 * s, hipY);
      ctx.moveTo(footX + 4 * s, neckY + 10 * s); ctx.lineTo(footX - 28 * s, neckY + 22 * s); ctx.lineTo(footX - 44 * s, neckY + 8 * s);
      ctx.moveTo(footX + 4 * s, neckY + 10 * s); ctx.lineTo(footX + 34 * s, neckY + 14 * s); ctx.lineTo(footX + 54 * s, neckY - 2 * s);
      ctx.moveTo(footX - 4 * s, hipY); ctx.lineTo(footX - 22 * s, hipY + 40 * s); ctx.lineTo(footX - 10 * s, footY - 8 * s);
      ctx.moveTo(footX - 4 * s, hipY); ctx.lineTo(footX + 16 * s, hipY + 36 * s); ctx.lineTo(footX + 28 * s, footY - 18 * s);
    },
    color,
    glowRgb,
    1.55 * s,
    7.0 * s,
    0.16
  );
  ctx.restore();
}

function drawPrecisionMug(ctx: CanvasRenderingContext2D, cx: number, cy: number, scale: number, showVec: boolean, th: OpticalThemeCfg) {
  ctx.save(); ctx.translate(cx, cy); ctx.scale(scale, scale);
  const w = 136, h = 158, rx = w * 0.5, ry = 22;
  const amb = ctx.createRadialGradient(-20, -10, 8, 0, 0, 155);
  amb.addColorStop(0, th.glassTint); amb.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = amb; ctx.beginPath(); ctx.arc(0, 0, 155, 0, Math.PI * 2); ctx.fill();

  const bodyGrad = ctx.createLinearGradient(-rx, 0, rx, 0);
  bodyGrad.addColorStop(0, th.glassFill); bodyGrad.addColorStop(0.32, th.glassTint); bodyGrad.addColorStop(0.75, th.glassFill); bodyGrad.addColorStop(1, th.glassTint);
  ctx.fillStyle = bodyGrad;
  ctx.beginPath();
  ctx.moveTo(-rx, -h * 0.5); ctx.lineTo(-rx * 0.94, h * 0.44);
  ctx.ellipse(0, h * 0.44, rx * 0.94, ry * 0.88, 0, Math.PI, 0, true);
  ctx.lineTo(rx, -h * 0.5); ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2); ctx.fill();

  ctx.save(); ctx.setLineDash([5, 6]); ctx.strokeStyle = `rgba(${th.primaryGlowRgb}, 0.25)`; ctx.lineWidth = 1.2;
  ctx.beginPath(); ctx.ellipse(0, h * 0.44, rx * 0.94, ry * 0.88, 0, Math.PI, Math.PI * 2); ctx.stroke(); ctx.restore();

  const liqY = -h * 0.36;
  const liqGrad = ctx.createRadialGradient(0, liqY, 4, 0, liqY, rx * 0.86);
  liqGrad.addColorStop(0, `rgba(${th.accentGlowRgb}, 0.44)`); liqGrad.addColorStop(1, `rgba(${th.accentGlowRgb}, 0.02)`);
  ctx.fillStyle = liqGrad; ctx.beginPath(); ctx.ellipse(0, liqY, rx * 0.86, ry * 0.72, 0, 0, Math.PI * 2); ctx.fill();
  drawGlowStroke(ctx, () => { ctx.ellipse(0, liqY, rx * 0.86, ry * 0.72, 0, 0, Math.PI * 2); }, th.accent, th.accentGlowRgb, 1.3, 6, 0.24);

  drawGlowStroke(
    ctx,
    () => {
      ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2);
      ctx.moveTo(-rx, -h * 0.5); ctx.lineTo(-rx * 0.94, h * 0.44);
      ctx.ellipse(0, h * 0.44, rx * 0.94, ry * 0.88, 0, Math.PI, 0, true);
      ctx.lineTo(rx, -h * 0.5);
      ctx.moveTo(rx - 1, -h * 0.32); ctx.bezierCurveTo(rx + 56, -h * 0.36, rx + 58, h * 0.24, rx - 3, h * 0.22);
      ctx.moveTo(rx - 1, -h * 0.18); ctx.bezierCurveTo(rx + 36, -h * 0.20, rx + 38, h * 0.10, rx - 2, h * 0.08);
    },
    th.primary,
    th.primaryGlowRgb,
    1.85,
    8,
    0.20
  );

  for (let i = -1; i <= 1; i++) {
    const sx = i * 24;
    const sg = ctx.createLinearGradient(sx, -h * 0.55, sx, -h * 1.25);
    sg.addColorStop(0, `rgba(${th.accentGlowRgb}, 0.52)`); sg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.strokeStyle = sg; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(sx, -h * 0.56); ctx.bezierCurveTo(sx - 18, -h * 0.82, sx + 20, -h * 1.02, sx - 6, -h * 1.26); ctx.stroke();
  }

  if (showVec) {
    const vx = -rx - 52;
    drawGlowStroke(ctx, () => { ctx.moveTo(vx, -h * 0.35); ctx.lineTo(vx, h * 0.55); ctx.moveTo(vx - 8, h * 0.43); ctx.lineTo(vx, h * 0.55); ctx.lineTo(vx + 8, h * 0.43); }, th.accent, th.accentGlowRgb, 1.8, 8, 0.28);
    ctx.font = '600 22px "JetBrains Mono", monospace'; ctx.fillStyle = th.accent; ctx.textAlign = 'right'; ctx.fillText('a = 9.806 m/s²', vx - 18, h * 0.14);
    ctx.font = '500 16px "Inter", sans-serif'; ctx.fillStyle = 'rgba(226,220,210,0.68)'; ctx.fillText('free-fall geodesic', vx - 18, h * 0.30);
  }
  ctx.restore();
}

export const HeroOpticalAsset: React.FC<{
  kind: 'elevator_mug' | 'nist_clocks';
  width: number;
  height: number;
  themeId?: CinemaTheme;
}> = ({ kind, width, height, themeId = 'gold' }) => {
  const frame = useCurrentFrame();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const handleRef = useRef<number | null>(null);
  const th = OPTICAL_THEMES[themeId];

  if (handleRef.current === null && typeof document !== 'undefined') {
    handleRef.current = delayRender('Loading fonts');
  }

  useEffect(() => {
    let active = true;
    const render = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([document.fonts.load('600 42px Inter'), document.fonts.load('600 28px "JetBrains Mono"')]);
      }
      if (!active) return;
      const canvas = canvasRef.current; if (!canvas) return;
      const ctx = canvas.getContext('2d'); if (!ctx) return;

      drawBackdrop(ctx, width, height, kind === 'elevator_mug' ? 202 : 303, th);

      if (kind === 'elevator_mug') {
        ctx.font = '600 42px Inter, sans-serif'; ctx.fillStyle = th.white; ctx.textAlign = 'center';
        ctx.fillText('Inside free fall, gravity disappears completely.', width * 0.5, 118);

        const vpX = 560, vpY = 550, fw = 430, fh = 520, fx0 = vpX - fw / 2, fy0 = vpY - fh / 2;
        const bw = 270, bh = 330, bx0 = vpX - bw / 2, by0 = vpY - bh / 2;

        ctx.strokeStyle = 'rgba(210, 204, 195, 0.13)'; ctx.lineWidth = 1.2;
        for (const sx of [fx0 - 54, fx0 + fw + 54]) {
          ctx.beginPath(); ctx.moveTo(sx, 160); ctx.lineTo(sx, 940); ctx.stroke();
          for (let y = 190; y < 930; y += 36) { ctx.beginPath(); ctx.moveTo(sx - 6, y); ctx.lineTo(sx + 6, y); ctx.stroke(); }
        }
        drawGlowStroke(ctx, () => { ctx.moveTo(vpX, 155); ctx.lineTo(vpX, 235); }, th.danger, th.dangerGlowRgb, 2.0, 9, 0.34);
        ctx.strokeStyle = th.danger; ctx.lineWidth = 1.5;
        for (const [dx, dy] of [[-18, -10], [22, -6], [-14, 14], [18, 12]]) { ctx.beginPath(); ctx.moveTo(vpX, 248); ctx.lineTo(vpX + dx, 248 + dy); ctx.stroke(); }
        drawGlowStroke(ctx, () => { ctx.moveTo(vpX, 266); ctx.lineTo(vpX, fy0); }, th.primary, th.primaryGlowRgb, 1.6, 5, 0.22);

        ctx.strokeStyle = `rgba(${th.primaryGlowRgb}, 0.22)`; ctx.lineWidth = 1.25;
        ctx.beginPath(); ctx.rect(bx0, by0, bw, bh);
        ctx.moveTo(fx0, fy0); ctx.lineTo(bx0, by0); ctx.moveTo(fx0 + fw, fy0); ctx.lineTo(bx0 + bw, by0);
        ctx.moveTo(fx0, fy0 + fh); ctx.lineTo(bx0, by0 + bh); ctx.moveTo(fx0 + fw, fy0 + fh); ctx.lineTo(bx0 + bw, by0 + bh); ctx.stroke();

        const cg = ctx.createRadialGradient(vpX, fy0 + 20, 10, vpX, fy0 + 80, 260);
        cg.addColorStop(0, th.glassTint); cg.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = cg; ctx.fillRect(fx0, fy0, fw, fh);

        drawGlowStroke(ctx, () => { ctx.roundRect(fx0, fy0, fw, fh, 12); }, th.primary, th.primaryGlowRgb, 1.85, 9, 0.22);
        drawOpticalObserver(ctx, vpX - 42, fy0 + fh - 68, 250, th.accent, th.accentGlowRgb);
        drawPrecisionMug(ctx, vpX + 108, vpY - 22, 0.34, false, th);

        ctx.font = '600 22px "JetBrains Mono", monospace'; ctx.fillStyle = th.primary; ctx.textAlign = 'center';
        ctx.fillText('0.00 G · WEIGHTLESS FREE FALL', vpX, fy0 + fh + 52);

        ctx.strokeStyle = 'rgba(210, 204, 195, 0.14)'; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.moveTo(1000, 210); ctx.lineTo(1000, 880); ctx.stroke();
        drawPrecisionMug(ctx, 1420, 560, 1.48, true, th);
      } else {
        ctx.font = '600 42px Inter, sans-serif'; ctx.fillStyle = th.white; ctx.textAlign = 'center';
        ctx.fillText('NIST 2010: Lift an atomic clock just 33 centimeters.', width * 0.5, 122);

        const cx = 690, topY = 395, botY = 745;
        for (const y of [topY + 125, botY + 125]) {
          const lg = ctx.createLinearGradient(cx - 260, y, cx + 260, y);
          lg.addColorStop(0, 'rgba(0,0,0,0)'); lg.addColorStop(0.5, `rgba(${th.primaryGlowRgb}, 0.38)`); lg.addColorStop(1, 'rgba(0,0,0,0)');
          ctx.strokeStyle = lg; ctx.lineWidth = 1.4; ctx.beginPath(); ctx.moveTo(cx - 260, y); ctx.lineTo(cx + 260, y); ctx.stroke();
        }
        for (const cy of [topY, botY]) {
          ctx.save(); ctx.strokeStyle = `rgba(${th.primaryGlowRgb}, 0.22)`; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.moveTo(cx - 210, cy); ctx.lineTo(cx + 210, cy); ctx.stroke();
          ctx.setLineDash([3, 7]); ctx.strokeStyle = `rgba(${th.primaryGlowRgb}, 0.28)`;
          ctx.beginPath(); ctx.arc(cx, cy, 124, 0, Math.PI * 2); ctx.stroke(); ctx.restore();
        }
        drawMinimalistGoldClock(ctx, cx, topY, 96, topY + 125, 1.0);
        drawMinimalistGoldClock(ctx, cx, botY, 96, botY + 125, 1.0);
        drawGlowStroke(ctx, () => { ctx.moveTo(cx, topY); ctx.lineTo(cx + Math.cos(-Math.PI * 0.36) * 76, topY + Math.sin(-Math.PI * 0.36) * 76); }, th.primary, th.primaryGlowRgb, 2.0, 8, 0.3);

        const calX = cx + 225;
        drawGlowStroke(ctx, () => { ctx.moveTo(calX - 18, topY); ctx.lineTo(calX + 12, topY); ctx.moveTo(calX, topY); ctx.lineTo(calX, botY); ctx.moveTo(calX - 18, botY); ctx.lineTo(calX + 12, botY); }, th.primary, th.primaryGlowRgb, 1.6, 8, 0.26);
        ctx.font = '600 28px "JetBrains Mono", monospace'; ctx.fillStyle = th.primary; ctx.textAlign = 'left'; ctx.fillText('Δh = 33.0 cm', calX + 24, (topY + botY) * 0.5 + 9);

        const rx = 1210;
        const drawCard = (y: number, label: string, val: string, accent: string) => {
          ctx.fillStyle = th.cardFill; ctx.strokeStyle = accent; ctx.lineWidth = 1.3;
          ctx.beginPath(); ctx.roundRect(rx, y, 560, 126, 12); ctx.fill(); ctx.stroke();
          ctx.font = '500 17px "JetBrains Mono", monospace'; ctx.fillStyle = 'rgba(220,214,205,0.68)'; ctx.textAlign = 'left'; ctx.fillText(label, rx + 28, y + 44);
          ctx.font = '600 30px "JetBrains Mono", monospace'; ctx.fillStyle = accent; ctx.fillText(val, rx + 28, y + 94);
        };
        drawCard(335, 'UPPER OPTICAL CLOCK (+33 CM)', 'FASTER BY 4 × 10⁻¹⁷', th.primary);
        drawCard(505, 'MEASURED BY AL⁺ ION LATTICE', 'CHOU ET AL., SCIENCE', th.accent);
        drawCard(675, 'GRAVITY IS NOT PULLING', 'TIME ITSELF SLOPES DOWN', th.white);
      }

      if (handleRef.current !== null) { continueRender(handleRef.current); handleRef.current = null; }
    };
    render();
    return () => { active = false; };
  }, [frame, kind, width, height, th]);

  return <canvas ref={canvasRef} width={width} height={height} style={{ width, height, display: 'block' }} />;
};
