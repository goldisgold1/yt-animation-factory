import React, { useEffect, useRef } from 'react';
import { continueRender, delayRender, useCurrentFrame, useVideoConfig } from 'remotion';
import '@fontsource/archivo-black/400.css';
import '@fontsource/inter/600.css';
import '@fontsource/jetbrains-mono/600.css';
import { drawMinimalistGoldClock } from '../primitives';
import { GapApollo15Drop, GapCurvedSphereGeodesic, GapLigoInterferometer } from './Dc01GapAssets';

// ============================================================================
// 3 RADICALLY DISTINCT OBSIDIAN & SOLAR GOLD THUMBNAILS (DC-01 TEST & COMPARE)
// Zero rigid layout duplication (passes 2026 Anti-Template Mute/Layout rules!)
// Designed for instant 0.5s phone readability at 320x180 (WCAG > 12:1)
// ============================================================================

function drawThumbGlow(ctx: CanvasRenderingContext2D, fn: () => void, core: string, glowRgb: string, cw: number, gw: number, ga = 0.35) {
  ctx.save();
  ctx.lineCap = 'round'; ctx.lineJoin = 'round';
  ctx.beginPath(); fn(); ctx.strokeStyle = `rgba(${glowRgb}, ${ga})`; ctx.lineWidth = gw; ctx.stroke();
  ctx.beginPath(); fn(); ctx.strokeStyle = `rgba(${glowRgb}, ${(ga * 1.6).toFixed(2)})`; ctx.lineWidth = cw * 2.1; ctx.stroke();
  ctx.beginPath(); fn(); ctx.strokeStyle = core; ctx.lineWidth = cw; ctx.stroke();
  ctx.restore();
}

const ThumbnailCanvas: React.FC<{ variant: 'A' | 'B' | 'C'; width: number; height: number }> = ({ variant, width, height }) => {
  const ref = useRef<HTMLCanvasElement | null>(null);
  const handleRef = useRef<number | null>(null);
  if (handleRef.current === null && typeof document !== 'undefined') {
    handleRef.current = delayRender('Thumb fonts');
  }

  useEffect(() => {
    let active = true;
    const draw = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([
          document.fonts.load('400 180px "Archivo Black"'),
          document.fonts.load('600 44px "JetBrains Mono"'),
        ]);
      }
      if (!active) return;
      const c = ref.current; if (!c) return;
      const ctx = c.getContext('2d'); if (!ctx) return;

      // Pitch-black #000000 backdrop with subtle radial molten-gold drama
      ctx.fillStyle = '#000000';
      ctx.fillRect(0, 0, width, height);

      if (variant === 'A') {
        // --- THUMB A: "NOT A / FORCE" (Coral Strike) + Dramatic Tilted Glowing Mug (Right) ---
        const glow = ctx.createRadialGradient(1390, 560, 40, 1390, 560, 560);
        glow.addColorStop(0, 'rgba(242, 184, 75, 0.36)');
        glow.addColorStop(0.55, 'rgba(242, 184, 75, 0.08)');
        glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = glow; ctx.fillRect(0, 0, width, height);

        // Vertical golden fall motion streak above tilted mug
        const trail = ctx.createLinearGradient(1380, 40, 1380, 480);
        trail.addColorStop(0, 'rgba(242,184,75,0)');
        trail.addColorStop(1, 'rgba(242,184,75,0.72)');
        ctx.strokeStyle = trail; ctx.lineWidth = 7;
        ctx.beginPath(); ctx.moveTo(1365, 40); ctx.lineTo(1385, 420); ctx.stroke();

        // Huge tilted Optical CAD Porcelain Coffee Mug (Right Third)
        ctx.save();
        ctx.translate(1390, 595);
        ctx.rotate(-0.18);
        const s = 2.55;
        ctx.scale(s, s);
        const rx = 68, h = 158, ry = 22;
        const bodyG = ctx.createLinearGradient(-rx, 0, rx, 0);
        bodyG.addColorStop(0, 'rgba(18,14,10,0.88)');
        bodyG.addColorStop(0.35, 'rgba(242,184,75,0.22)');
        bodyG.addColorStop(1, 'rgba(242,184,75,0.34)');
        ctx.fillStyle = bodyG;
        ctx.beginPath();
        ctx.moveTo(-rx, -h * 0.5); ctx.lineTo(-rx * 0.94, h * 0.44);
        ctx.ellipse(0, h * 0.44, rx * 0.94, ry * 0.88, 0, Math.PI, 0, true);
        ctx.lineTo(rx, -h * 0.5); ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2); ctx.fill();
        drawThumbGlow(ctx, () => { ctx.ellipse(0, -h * 0.34, rx * 0.86, ry * 0.72, 0, 0, Math.PI * 2); }, '#FFE599', '242,184,75', 2.2, 12, 0.42);
        drawThumbGlow(ctx, () => {
          ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2);
          ctx.moveTo(-rx, -h * 0.5); ctx.lineTo(-rx * 0.94, h * 0.44);
          ctx.ellipse(0, h * 0.44, rx * 0.94, ry * 0.88, 0, Math.PI, 0, true);
          ctx.lineTo(rx, -h * 0.5);
          ctx.moveTo(rx - 1, -h * 0.32); ctx.bezierCurveTo(rx + 58, -h * 0.36, rx + 60, h * 0.24, rx - 3, h * 0.22);
          ctx.moveTo(rx - 1, -h * 0.17); ctx.bezierCurveTo(rx + 36, -h * 0.19, rx + 38, h * 0.10, rx - 2, h * 0.08);
        }, '#FFF8EC', '242,184,75', 2.4, 14, 0.36);
        ctx.restore();

        // Massive 2-line Stacked Headline (Left) + Bold Ember-Coral Strikethrough across FORCE!
        ctx.textAlign = 'left';
        ctx.font = '400 210px "Archivo Black", sans-serif';
        ctx.fillStyle = '#FAF6F0';
        ctx.fillText('NOT A', 110, 465);
        ctx.fillStyle = '#F2B84B';
        ctx.fillText('FORCE', 110, 715);

        // Thick blazing ember-coral strikethrough (instant 320x180 read!)
        drawThumbGlow(ctx, () => { ctx.moveTo(90, 640); ctx.lineTo(915, 622); }, '#FF7B6B', '224,100,88', 18, 42, 0.55);
      } else if (variant === 'B') {
        // --- THUMB B: "TIME BENDS" + Massive Dual Glowing NIST Atomic Clocks (Height Gap!) ---
        const glow = ctx.createRadialGradient(540, 390, 20, 540, 540, 620);
        glow.addColorStop(0, 'rgba(242, 184, 75, 0.34)');
        glow.addColorStop(0.55, 'rgba(242, 184, 75, 0.06)');
        glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = glow; ctx.fillRect(0, 0, width, height);

        // Upper blazing clock (higher) & lower dimmer clock (offset)
        drawMinimalistGoldClock(ctx, 510, 330, 175, 510, 1.0);
        drawMinimalistGoldClock(ctx, 510, 790, 175, 970, 0.58);
        // Fast hand on upper clock
        drawThumbGlow(ctx, () => { ctx.moveTo(510, 330); ctx.lineTo(620, 225); }, '#FFFFFF', '242,184,75', 8, 22, 0.45);
        // Bold golden 33 CM caliper bracket
        drawThumbGlow(ctx, () => {
          ctx.moveTo(745, 330); ctx.lineTo(790, 330);
          ctx.moveTo(770, 330); ctx.lineTo(770, 790);
          ctx.moveTo(745, 790); ctx.lineTo(790, 790);
        }, '#F2B84B', '242,184,75', 6, 18, 0.4);
        ctx.font = '600 54px "JetBrains Mono", monospace';
        ctx.fillStyle = '#F2B84B'; ctx.textAlign = 'left';
        ctx.fillText('33 CM', 815, 578);

        // Massive Right-Top Headline
        ctx.textAlign = 'left';
        ctx.font = '400 205px "Archivo Black", sans-serif';
        ctx.fillStyle = '#FAF6F0';
        ctx.fillText('TIME', 1020, 425);
        ctx.fillStyle = '#F2B84B';
        ctx.fillText('BENDS', 1020, 665);
        ctx.font = '600 44px "JetBrains Mono", monospace';
        ctx.fillStyle = 'rgba(250,246,240,0.78)';
        ctx.fillText('FASTER AT YOUR HEAD', 1025, 750);
      } else {
        // --- THUMB C: "IT'S THE FLOOR" + Deep 1-Point Perspective Elevator Rushing Upward! ---
        const glow = ctx.createRadialGradient(960, 860, 40, 960, 820, 700);
        glow.addColorStop(0, 'rgba(242, 184, 75, 0.58)');
        glow.addColorStop(0.45, 'rgba(242, 184, 75, 0.16)');
        glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
        ctx.fillStyle = glow; ctx.fillRect(0, 0, width, height);

        // Massive 1-point perspective shaft converging to center-bottom blazing floor plate
        const vpX = 960, vpY = 660;
        drawThumbGlow(ctx, () => {
          ctx.moveTo(140, 1080); ctx.lineTo(vpX - 240, vpY + 130);
          ctx.moveTo(1780, 1080); ctx.lineTo(vpX + 240, vpY + 130);
          ctx.moveTo(140, 220); ctx.lineTo(vpX - 240, vpY - 210);
          ctx.moveTo(1780, 220); ctx.lineTo(vpX + 240, vpY - 210);
          ctx.rect(vpX - 240, vpY - 210, 480, 340);
        }, '#E8DFD1', '232,223,209', 4, 14, 0.25);

        // Blazing Molten-Gold Floor Plate + Huge Upward Force Chevrons!
        ctx.fillStyle = 'rgba(242, 184, 75, 0.28)';
        ctx.beginPath();
        ctx.moveTo(vpX - 240, vpY + 130); ctx.lineTo(vpX + 240, vpY + 130);
        ctx.lineTo(1720, 1060); ctx.lineTo(200, 1060); ctx.closePath(); ctx.fill();
        drawThumbGlow(ctx, () => {
          ctx.moveTo(vpX - 240, vpY + 130); ctx.lineTo(vpX + 240, vpY + 130);
          // 3 giant glowing upward thrust chevrons cleanly below back floor edge
          for (const cy of [985, 910, 835]) {
            ctx.moveTo(vpX - 140, cy + 42); ctx.lineTo(vpX, cy - 22); ctx.lineTo(vpX + 140, cy + 42);
          }
        }, '#FFE8A3', '242,184,75', 9, 26, 0.5);

        // Tiny floating ivory coffee mug hovering in dead center!
        ctx.save(); ctx.translate(vpX, vpY - 25); ctx.scale(0.85, 0.85);
        drawThumbGlow(ctx, () => {
          ctx.ellipse(0, -60, 56, 18, 0, 0, Math.PI * 2);
          ctx.moveTo(-56, -60); ctx.lineTo(-52, 54);
          ctx.ellipse(0, 54, 52, 16, 0, Math.PI, 0, true); ctx.lineTo(56, -60);
          ctx.moveTo(55, -36); ctx.bezierCurveTo(100, -38, 100, 26, 54, 24);
        }, '#FAF6F0', '250,246,240', 3.2, 12, 0.45);
        ctx.restore();

        // Massive Centered Top Band Headline with exact measured word spacing!
        ctx.font = '400 164px "Archivo Black", sans-serif';
        const wLeft = ctx.measureText("IT'S THE").width;
        const wGap = 54;
        const wRight = ctx.measureText('FLOOR').width;
        const startX = (width - (wLeft + wGap + wRight)) * 0.5;
        ctx.textAlign = 'left';
        ctx.fillStyle = '#FAF6F0';
        ctx.fillText("IT'S THE", startX, 225);
        ctx.fillStyle = '#F2B84B';
        ctx.fillText('FLOOR', startX + wLeft + wGap, 225);
      }

      if (handleRef.current !== null) { continueRender(handleRef.current); handleRef.current = null; }
    };
    draw();
    return () => { active = false; };
  }, [variant, width, height]);

  return <canvas ref={ref} width={width} height={height} style={{ width, height, display: 'block' }} />;
};

export const Dc01GapAndThumbs: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  if (frame === 0) return <GapApollo15Drop width={width} height={height} progress={0.62} />;
  if (frame === 1) return <GapCurvedSphereGeodesic width={width} height={height} progress={0.78} />;
  if (frame === 2) return <GapLigoInterferometer width={width} height={height} />;
  if (frame === 3) return <ThumbnailCanvas variant="A" width={width} height={height} />;
  if (frame === 4) return <ThumbnailCanvas variant="B" width={width} height={height} />;
  return <ThumbnailCanvas variant="C" width={width} height={height} />;
};
