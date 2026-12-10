import React, { useEffect, useMemo, useRef, useState } from 'react';
import { continueRender, delayRender, useCurrentFrame, useVideoConfig } from 'remotion';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/plus-jakarta-sans/600.css';
import { DIZZY_LAYOUT, DIZZY_PALETTE } from './palette';
import {
  carterCounterCurve,
  clamp01,
  drawAnimatedStrikethrough,
  drawHorizontalAxis,
  drawKineticText,
  drawLogarithmicSpiralGalaxies,
  drawMinimalistGoldClock,
  drawPhotonBeam,
  drawWarpStarStreaks,
  generateSpiralGalaxies,
  generateStarStreaks,
  smoothstep,
} from './primitives';

export interface DizzyProofProps {
  /** 'full' = complete 13.2s match test; 'empty_stage' = Gate 1 background void + streaks + galaxies only */
  mode?: 'full' | 'empty_stage';
}

export const DizzyProofVideo: React.FC<DizzyProofProps> = ({ mode = 'full' }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [fontsLoaded, setFontsLoaded] = useState(false);

  useEffect(() => {
    const handle = delayRender('Loading Inter 400/500/600 fonts for Canvas 2D');
    Promise.all([
      document.fonts.load('400 48px "Inter"'),
      document.fonts.load('500 48px "Inter"'),
      document.fonts.load('600 48px "Inter"'),
      document.fonts.ready,
    ])
      .catch(() => undefined)
      .finally(() => {
        setFontsLoaded(true);
        continueRender(handle);
      });
  }, []);

  const streaks = useMemo(() => generateStarStreaks(315, 42081), []);
  const galaxies = useMemo(() => generateSpiralGalaxies(93107), []);

  useEffect(() => {
    if (!fontsLoaded) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const scaleX = width / DIZZY_LAYOUT.width;
    const scaleY = height / DIZZY_LAYOUT.height;

    ctx.save();
    ctx.setTransform(scaleX, 0, 0, scaleY, 0, 0);

    // 1. Pure Jet-Black Space Void (#000000)
    ctx.fillStyle = DIZZY_PALETTE.bg;
    ctx.fillRect(0, 0, DIZZY_LAYOUT.width, DIZZY_LAYOUT.height);

    // 2. Background Parallax Layer A: Cool Ice-Silver Warp Star-Streaks (gentle f=0..22 ramp-in)
    const streakAlpha = mode === 'empty_stage' ? 1 : 0.12 + 0.88 * smoothstep(0, 22, frame);
    drawWarpStarStreaks(ctx, streaks, frame, DIZZY_LAYOUT.width, streakAlpha);

    // 3. Background Parallax Layer B: Recessive Steel-Blue/Indigo Spiral Galaxies (gentle ramp + continuous stream)
    const galaxyEnter = mode === 'empty_stage' ? 0 : 238;
    drawLogarithmicSpiralGalaxies(ctx, galaxies, frame, galaxyEnter, 26, DIZZY_LAYOUT.width);

    // 4. Razor-thin horizontal photon trajectory guide line (luma ~17.8 right of orb)
    drawHorizontalAxis(ctx, DIZZY_LAYOUT.photonY, DIZZY_LAYOUT.photonX, DIZZY_LAYOUT.width);

    if (mode === 'empty_stage') {
      ctx.restore();
      return;
    }

    // 5. Crisp Saturated Turquoise Photon Beam & Compact Luminous Core locked at (600, 658)
    drawPhotonBeam(ctx, DIZZY_LAYOUT.photonX, DIZZY_LAYOUT.photonY, frame, 1);

    // 6. Minimalist Gold Analog Clock + Luminous Tether (soft fade-in f=121..149 -> ~10% at f=125)
    const clockAlpha = smoothstep(121, 149, frame);
    drawMinimalistGoldClock(
      ctx,
      DIZZY_LAYOUT.clockX,
      DIZZY_LAYOUT.clockY,
      DIZZY_LAYOUT.clockRadius,
      DIZZY_LAYOUT.photonY,
      clockAlpha
    );

    // =========================================================================
    // 7. FRAME-EXACT KINETIC TYPOGRAPHY (Synchronized to 0:00.0 -> 0:13.2)
    // =========================================================================

    // Top Headline 1: "Here’s one of the strangest facts in all of science."
    if (frame >= 4 && frame <= 80) {
      const reveal = clamp01((frame - 4) / 18);
      const fadeOut = 1 - smoothstep(68, 79, frame);
      drawKineticText(ctx, {
        text: 'Here’s one of the strangest facts in all of science.',
        cx: DIZZY_LAYOUT.topHeadlineX,
        cy: DIZZY_LAYOUT.topHeadlineY,
        fontSize: 45,
        fontWeight: 500,
        color: DIZZY_PALETTE.whiteText,
        glowRgb: DIZZY_PALETTE.whiteGlowRgb,
        glowBlur: 16,
        glowAlpha: 0.46,
        alpha: fadeOut,
        revealProgress: reveal,
        letterSpacingPx: 2.5,
      });
    }

    // Top Headline 2: "Ride along with a beam of light..."
    if (frame >= 84 && frame <= 238) {
      const reveal = clamp01((frame - 84) / 18);
      const fadeOut = 1 - smoothstep(224, 237, frame);
      drawKineticText(ctx, {
        text: 'Ride along with a beam of light...',
        cx: DIZZY_LAYOUT.topHeadlineX,
        cy: DIZZY_LAYOUT.topHeadlineY,
        fontSize: 45,
        fontWeight: 500,
        color: DIZZY_PALETTE.whiteText,
        glowRgb: DIZZY_PALETTE.whiteGlowRgb,
        glowBlur: 16,
        glowAlpha: 0.46,
        alpha: fadeOut,
        revealProgress: reveal,
        letterSpacingPx: 2.5,
      });
    }

    // Right Callout 1: "Your clock would never tick." (Warm Gold + pure warm amber halo)
    if (frame >= 128 && frame <= 185) {
      const reveal = clamp01((frame - 128) / 19);
      const fadeOut = 1 - smoothstep(176, 184, frame);
      drawKineticText(ctx, {
        text: 'Your clock would never tick.',
        cx: 1326,
        cy: 536,
        fontSize: 48.5,
        fontWeight: 500,
        color: DIZZY_PALETTE.goldText,
        glowRgb: DIZZY_PALETTE.goldGlowRgb,
        glowBlur: 16,
        glowAlpha: 0.50,
        alpha: fadeOut,
        revealProgress: reveal,
        letterSpacingPx: 1.9,
      });
    }

    // Right Callout 2A: "Not slowly." (Softer fade-in f=184..198 -> ~28% at f=187 matching REF!)
    if (frame >= 182 && frame <= 238) {
      const reveal = clamp01((frame - 182) / 14);
      const fadeIn = smoothstep(184, 198, frame);
      const fadeOut = 1 - smoothstep(226, 238, frame);
      const box = drawKineticText(ctx, {
        text: 'Not slowly.',
        cx: DIZZY_LAYOUT.rightColX,
        cy: 472,
        fontSize: 93,
        fontWeight: 600,
        color: '#FFFFFF',
        glowRgb: DIZZY_PALETTE.whiteGlowRgb,
        glowBlur: 19,
        glowAlpha: 0.54,
        alpha: fadeIn * fadeOut,
        revealProgress: reveal,
        letterSpacingPx: 3.1,
      });

      // Balanced 14px dusty coral-rose strikethrough
      if (frame >= 211 && frame <= 238) {
        const strikeProg = clamp01((frame - 211) / 8);
        drawAnimatedStrikethrough(
          ctx,
          box.left - 19,
          box.right + 16,
          470.5,
          strikeProg,
          fadeOut
        );
      }
    }

    // Right Callout 2B: "Not at all." (Warm Gold + lush pure amber outer bloom, exact 61px vertical gap)
    if (frame >= 208 && frame <= 238) {
      const reveal = clamp01((frame - 208) / 13);
      const fadeOut = 1 - smoothstep(227, 238, frame);
      drawKineticText(ctx, {
        text: 'Not at all.',
        cx: DIZZY_LAYOUT.rightColX,
        cy: 620,
        fontSize: 93,
        fontWeight: 600,
        color: DIZZY_PALETTE.goldText,
        glowRgb: DIZZY_PALETTE.goldGlowRgb,
        glowBlur: 20,
        glowAlpha: 0.56,
        alpha: fadeOut,
        revealProgress: reveal,
        letterSpacingPx: 3.1,
      });
    }

    // =========================================================================
    // 8. COSMIC TELEMETRY HUD (f=235..396 / 7.83s..13.20s)
    // =========================================================================
    if (frame >= 235) {
      // HUD Line 1: "Across the entire universe"
      const h1Reveal = clamp01((frame - 235) / 17);
      drawKineticText(ctx, {
        text: 'Across the entire universe',
        cx: DIZZY_LAYOUT.rightColX,
        cy: 377,
        fontSize: 39.5,
        fontWeight: 500,
        color: '#E0E8EC',
        glowRgb: DIZZY_PALETTE.whiteGlowRgb,
        glowBlur: 15,
        glowAlpha: 0.44,
        alpha: smoothstep(235, 244, frame),
        revealProgress: h1Reveal,
        letterSpacingPx: 2.3,
      });

      // HUD Line 2: "0.0 -> 93.0 billion light-years" (exact Carter S-curve + vibrant cyan halo)
      const h2Alpha = smoothstep(240, 264, frame);
      const countU = clamp01((frame - 252) / (352 - 252));
      const lightYears = 93.0 * carterCounterCurve(countU);
      const lyLabel = `${lightYears.toFixed(1)} billion light-years`;
      drawKineticText(ctx, {
        text: lyLabel,
        cx: DIZZY_LAYOUT.rightColX,
        cy: 470,
        fontSize: 59,
        fontWeight: 500,
        color: DIZZY_PALETTE.photonCyanText,
        glowRgb: '42, 218, 246',
        glowBlur: 17,
        glowAlpha: 0.52,
        alpha: h2Alpha,
        revealProgress: 1,
        letterSpacingPx: 2.0,
      });

      // HUD Line 3: "light’s clock: 0.000 s" (Regular 400 + warm golden amber halo matches Carter stroke & bloom!)
      const h3Alpha = smoothstep(240, 264, frame);
      drawKineticText(ctx, {
        text: 'light’s clock: 0.000 s',
        cx: DIZZY_LAYOUT.rightColX,
        cy: 561,
        fontSize: 47.5,
        fontWeight: 400,
        color: DIZZY_PALETTE.goldText,
        glowRgb: DIZZY_PALETTE.goldGlowRgb,
        glowBlur: 17,
        glowAlpha: 0.54,
        alpha: h3Alpha,
        revealProgress: 1,
        letterSpacingPx: 1.8,
      });

      // HUD Line 4: "No time whatsoever."
      if (frame >= 342) {
        const h4Reveal = clamp01((frame - 342) / 18);
        drawKineticText(ctx, {
          text: 'No time whatsoever.',
          cx: DIZZY_LAYOUT.rightColX,
          cy: 686,
          fontSize: 49,
          fontWeight: 500,
          color: DIZZY_PALETTE.whiteText,
          glowRgb: DIZZY_PALETTE.whiteGlowRgb,
          glowBlur: 16,
          glowAlpha: 0.46,
          alpha: 1,
          revealProgress: h4Reveal,
          letterSpacingPx: 1.9,
        });
      }
    }

    ctx.restore();
  }, [frame, width, height, streaks, galaxies, mode, fontsLoaded]);

  return (
    <canvas
      ref={canvasRef}
      width={width}
      height={height}
      style={{
        width: '100%',
        height: '100%',
        display: 'block',
        backgroundColor: '#000000',
      }}
    />
  );
};
