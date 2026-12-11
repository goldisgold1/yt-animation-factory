import React, { useEffect, useRef } from 'react';
import { continueRender, delayRender, useCurrentFrame } from 'remotion';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import { drawMinimalistGoldClock } from '../primitives';
import { CinemaTheme } from './ThreeHeroAssets';

interface OpticalThemeCfg {
  primary: string;
  primaryGlowRgb: string;
  accent: string;
  accentGlowRgb: string;
  danger: string;
  dangerGlowRgb: string;
  white: string;
  muted: string;
  glassFill: string;
  glassTint: string;
}

const OPTICAL_THEMES: Record<CinemaTheme, OpticalThemeCfg> = {
  gold: {
    primary: '#E8DFD1',
    primaryGlowRgb: '232, 223, 209',
    accent: '#F2B84B',
    accentGlowRgb: '242, 184, 75',
    danger: '#E06458',
    dangerGlowRgb: '224, 100, 88',
    white: '#FAF6F0',
    muted: '#9A9288',
    glassFill: 'rgba(18, 15, 12, 0.78)',
    glassTint: 'rgba(242, 184, 75, 0.12)',
  },
  editorial: {
    primary: '#5EC2A6',
    primaryGlowRgb: '94, 194, 166',
    accent: '#E59A3C',
    accentGlowRgb: '229, 154, 60',
    danger: '#E06354',
    dangerGlowRgb: '224, 99, 84',
    white: '#F7F1E3',
    muted: '#9A9288',
    glassFill: 'rgba(20, 18, 16, 0.78)',
    glassTint: 'rgba(94, 194, 166, 0.12)',
  },
  violet: {
    primary: '#C4B5FD',
    primaryGlowRgb: '196, 181, 253',
    accent: '#F0CE7E',
    accentGlowRgb: '240, 206, 126',
    danger: '#F45D7B',
    dangerGlowRgb: '244, 93, 123',
    white: '#F5F3FF',
    muted: '#9A9288',
    glassFill: 'rgba(18, 14, 30, 0.78)',
    glassTint: 'rgba(196, 181, 253, 0.12)',
  },
};

function drawGlowStroke(
  ctx: CanvasRenderingContext2D,
  drawPath: () => void,
  coreColor: string,
  glowRgb: string,
  coreW = 1.7,
  glowW = 8,
  glowAlpha = 0.20
) {
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.beginPath(); drawPath(); ctx.strokeStyle = `rgba(${glowRgb}, ${glowAlpha})`; ctx.lineWidth = glowW; ctx.stroke();
  ctx.beginPath(); drawPath(); ctx.strokeStyle = `rgba(${glowRgb}, ${(glowAlpha * 1.45).toFixed(2)})`; ctx.lineWidth = coreW * 1.9; ctx.stroke();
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
      ctx.moveTo(footX, neckY); ctx.lineTo(footX, hipY);
      ctx.moveTo(footX, neckY + 10 * s); ctx.lineTo(footX - 24 * s, neckY + 24 * s); ctx.lineTo(footX - 36 * s, neckY + 10 * s);
      ctx.moveTo(footX, neckY + 10 * s); ctx.lineTo(footX + 28 * s, neckY + 18 * s); ctx.lineTo(footX + 44 * s, neckY + 4 * s);
      ctx.moveTo(footX, hipY); ctx.lineTo(footX - 18 * s, hipY + 38 * s); ctx.lineTo(footX - 10 * s, footY - 8 * s);
      ctx.moveTo(footX, hipY); ctx.lineTo(footX + 16 * s, hipY + 36 * s); ctx.lineTo(footX + 24 * s, footY - 16 * s);
    },
    color,
    glowRgb,
    1.7 * s,
    7.0 * s,
    0.18
  );
  ctx.restore();
}

function drawPrecisionMug(ctx: CanvasRenderingContext2D, cx: number, cy: number, scale: number, showVec: boolean, th: OpticalThemeCfg) {
  ctx.save(); ctx.translate(cx, cy); ctx.scale(scale, scale);
  const w = 132, h = 152, rx = w * 0.5, ry = 20;
  const bodyGrad = ctx.createLinearGradient(-rx, 0, rx, 0);
  bodyGrad.addColorStop(0, th.glassFill); bodyGrad.addColorStop(0.45, th.glassTint); bodyGrad.addColorStop(1, th.glassFill);
  ctx.fillStyle = bodyGrad;
  ctx.beginPath();
  ctx.moveTo(-rx, -h * 0.5); ctx.lineTo(-rx * 0.94, h * 0.44);
  ctx.ellipse(0, h * 0.44, rx * 0.94, ry * 0.88, 0, Math.PI, 0, true);
  ctx.lineTo(rx, -h * 0.5); ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2); ctx.fill();

  const liqY = -h * 0.36;
  drawGlowStroke(ctx, () => { ctx.ellipse(0, liqY, rx * 0.86, ry * 0.72, 0, 0, Math.PI * 2); }, th.accent, th.accentGlowRgb, 1.3, 6, 0.22);
  drawGlowStroke(
    ctx,
    () => {
      ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2);
      ctx.moveTo(-rx, -h * 0.5); ctx.lineTo(-rx * 0.94, h * 0.44);
      ctx.ellipse(0, h * 0.44, rx * 0.94, ry * 0.88, 0, Math.PI, 0, true);
      ctx.lineTo(rx, -h * 0.5);
      ctx.moveTo(rx - 1, -h * 0.32); ctx.bezierCurveTo(rx + 54, -h * 0.36, rx + 56, h * 0.24, rx - 3, h * 0.22);
      ctx.moveTo(rx - 1, -h * 0.18); ctx.bezierCurveTo(rx + 34, -h * 0.20, rx + 36, h * 0.10, rx - 2, h * 0.08);
    },
    th.primary,
    th.primaryGlowRgb,
    1.8,
    7,
    0.18
  );

  if (showVec) {
    const vx = -rx - 48;
    drawGlowStroke(ctx, () => { ctx.moveTo(vx, -h * 0.35); ctx.lineTo(vx, h * 0.52); ctx.moveTo(vx - 8, h * 0.40); ctx.lineTo(vx, h * 0.52); ctx.lineTo(vx + 8, h * 0.40); }, th.accent, th.accentGlowRgb, 1.8, 7, 0.26);
    ctx.font = '500 22px Inter, sans-serif'; ctx.fillStyle = th.accent; ctx.textAlign = 'right'; ctx.fillText('9.8 m/s²', vx - 18, h * 0.10);
    ctx.font = '400 17px Inter, sans-serif'; ctx.fillStyle = th.muted; ctx.fillText('free-fall path', vx - 18, h * 0.28);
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
    handleRef.current = delayRender('Loading optical fonts V3');
  }

  useEffect(() => {
    let active = true;
    const render = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([document.fonts.load('500 42px Inter'), document.fonts.load('600 36px Inter')]);
      }
      if (!active) return;
      const canvas = canvasRef.current; if (!canvas) return;
      const ctx = canvas.getContext('2d'); if (!ctx) return;

      ctx.fillStyle = '#000000';
      ctx.fillRect(0, 0, width, height);

      if (kind === 'elevator_mug') {
        ctx.font = '500 42px Inter, sans-serif'; ctx.fillStyle = th.white; ctx.textAlign = 'center';
        ctx.fillText('Inside free fall, gravity disappears completely.', width * 0.5, 118);

        const vpX = 580, vpY = 560, fw = 410, fh = 470, fx0 = vpX - fw / 2, fy0 = vpY - fh / 2;
        const bw = 260, bh = 300, bx0 = vpX - bw / 2, by0 = vpY - bh / 2;

        drawGlowStroke(ctx, () => { ctx.moveTo(vpX, 185); ctx.lineTo(vpX, 245); }, th.danger, th.dangerGlowRgb, 2.0, 8, 0.30);
        drawGlowStroke(ctx, () => { ctx.moveTo(vpX, 274); ctx.lineTo(vpX, fy0); }, th.primary, th.primaryGlowRgb, 1.6, 5, 0.20);

        ctx.strokeStyle = `rgba(${th.primaryGlowRgb}, 0.18)`; ctx.lineWidth = 1.2;
        ctx.beginPath(); ctx.rect(bx0, by0, bw, bh);
        ctx.moveTo(fx0, fy0); ctx.lineTo(bx0, by0); ctx.moveTo(fx0 + fw, fy0); ctx.lineTo(bx0 + bw, by0);
        ctx.moveTo(fx0, fy0 + fh); ctx.lineTo(bx0, by0 + bh); ctx.moveTo(fx0 + fw, fy0 + fh); ctx.lineTo(bx0 + bw, by0 + bh); ctx.stroke();

        drawGlowStroke(ctx, () => { ctx.rect(fx0, fy0, fw, fh); }, th.primary, th.primaryGlowRgb, 1.8, 8, 0.20);
        drawOpticalObserver(ctx, vpX - 42, fy0 + fh - 58, 224, th.accent, th.accentGlowRgb);
        drawPrecisionMug(ctx, vpX + 102, vpY - 12, 0.34, false, th);

        ctx.font = '400 24px Inter, sans-serif'; ctx.fillStyle = th.muted; ctx.textAlign = 'center';
        ctx.fillText('Weightless (0 g)', vpX, fy0 + fh + 48);

        drawPrecisionMug(ctx, 1390, 560, 1.42, true, th);
      } else {
        ctx.font = '500 42px Inter, sans-serif'; ctx.fillStyle = th.white; ctx.textAlign = 'center';
        ctx.fillText('Lift an atomic clock 33 centimeters.', width * 0.5, 122);

        const cx = 670, topY = 395, botY = 745;
        drawMinimalistGoldClock(ctx, cx, topY, 96, topY + 125, 1.0);
        drawMinimalistGoldClock(ctx, cx, botY, 96, botY + 125, 1.0);

        const calX = cx + 185;
        drawGlowStroke(ctx, () => { ctx.moveTo(calX - 14, topY); ctx.lineTo(calX + 10, topY); ctx.moveTo(calX, topY); ctx.lineTo(calX, botY); ctx.moveTo(calX - 14, botY); ctx.lineTo(calX + 10, botY); }, th.accent, th.accentGlowRgb, 1.6, 7, 0.24);
        ctx.font = '500 28px Inter, sans-serif'; ctx.fillStyle = th.accent; ctx.textAlign = 'left'; ctx.fillText('33 cm', calX + 24, (topY + botY) * 0.5 + 8);

        const rx = 1130;
        const note = (y: number, label: string, val: string, accent: string) => {
          ctx.textAlign = 'left';
          ctx.font = '400 23px Inter, sans-serif'; ctx.fillStyle = th.muted; ctx.fillText(label, rx, y);
          ctx.font = '600 38px Inter, sans-serif'; ctx.fillStyle = accent; ctx.fillText(val, rx, y + 46);
        };
        note(355, 'Upper clock (+33 cm)', 'Ticks faster', th.accent);
        note(520, 'Lower clock (floor)', 'Ticks slower', th.danger);
        note(685, 'Measured directly (NIST, 2010)', 'Time itself slopes down.', th.white);
      }

      if (handleRef.current !== null) { continueRender(handleRef.current); handleRef.current = null; }
    };
    render();
    return () => { active = false; };
  }, [frame, kind, width, height, th]);

  return <canvas ref={canvasRef} width={width} height={height} style={{ width, height, display: 'block' }} />;
};
