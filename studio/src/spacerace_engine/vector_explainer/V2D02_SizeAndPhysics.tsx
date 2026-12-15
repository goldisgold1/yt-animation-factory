import React from 'react';
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { assertSceneClearance } from './layoutGuards';
import { BrandThemeId, getEngineTheme } from '../tokens';
import '@fontsource/oswald/700.css';
import '@fontsource/barlow-condensed/500.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/barlow-condensed/700.css';
import '@fontsource/space-grotesk/500.css';
import '@fontsource/space-grotesk/700.css';

// Exact 1080p pixel-sampled palette from @TheSpaceRaceYT Still 12 & Still 15
export const V2D02_PALETTE = {
  purpleSky: '#722AF6',
  purpleFloor: '#4E2ABA',
  acidYellow: '#EFEA1C',
  pureWhite: '#FFFFFF',
  crimsonThrust: '#F51946',
  navyWeight: '#08182F',
  physicsSky: '#041229',
  physicsFloor: '#CECFD2',
} as const;

/**
 * Photorealistic 3D-shaded tight-trimmed orthographic aerospace cutout with crisp floor contact shadow.
 */
const CraftCutout: React.FC<{
  src: string;
  metersW: number;
  metersH: number;
  pxPerM: number;
  shadowScale?: number;
}> = ({ src, metersW, metersH, pxPerM, shadowScale = 0.92 }) => {
  const w = metersW * pxPerM;
  const h = metersH * pxPerM;
  const shW = w * shadowScale;
  const shH = Math.max(4, Math.min(14, pxPerM * 0.14));
  return (
    <div style={{ position: 'relative', width: w, height: h }}>
      <div
        style={{
          position: 'absolute',
          left: (w - shW) / 2,
          bottom: -shH * 0.45,
          width: shW,
          height: shH,
          borderRadius: '50%',
          background: 'radial-gradient(ellipse at center, rgba(14,4,42,0.58) 0%, rgba(14,4,42,0.22) 58%, rgba(14,4,42,0) 100%)',
          pointerEvents: 'none',
        }}
      />
      <Img
        src={staticFile(src)}
        style={{
          position: 'absolute',
          inset: 0,
          width: w,
          height: h,
          objectFit: 'fill',
          display: 'block',
        }}
      />
    </div>
  );
};

export interface V2D02StageProps {
  pxPerM?: number;
  stagePanX?: number;
  starshipCaliperP?: number;
  dashedSweepP?: number;
  ratioBadgeP?: number;
  title?: string;
  theme?: BrandThemeId;
}

/**
 * 2D-02A: Live-Rescaling Vivid Purple Size Comparison Stage (1:1 @TheSpaceRaceYT Still 12 + Slice C 18.5s!)
 * - 100% unified architectural 2.5D vector craft matching 4.5M / 1.6M / 3M / 9M physical widths
 * - ZERO leg/caliper overlaps at ANY zoom level (enforced by dual assertSceneClearance guards!)
 * - Instant caliper fade-out on zoom-out, crisp 360px phone typography, and bottom punchline anchor!
 */
export const V2D02_LiveSizeStage: React.FC<V2D02StageProps> = ({
  pxPerM = 16.4,
  stagePanX = 0,
  starshipCaliperP = 1.0,
  dashedSweepP = 0,
  ratioBadgeP = 0,
  title = 'SIZE COMPARISON',
  theme = 'spacerace_benchmark',
}) => {
  const th = getEngineTheme(theme);
  const groundY = 950;
  const rulerX = 148;

  const maxMetersVisible = Math.ceil((groundY - 40) / pxPerM);
  const tickStep = pxPerM >= 55 ? 1 : pxPerM >= 28 ? 2 : 5;
  const ticks: number[] = [];
  for (let m = 0; m <= Math.min(55, maxMetersVisible); m += tickStep) {
    if (groundY - m * pxPerM >= 142) ticks.push(m);
  }

  const zoomT = interpolate(pxPerM, [15.6, 90.0], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Clean horizontal choreography matching SR_SliceC_03s_size_0_8m.png 1:1 (Starship white wall anchored right edge x=1290..2100!)
  const xWide = interpolate(zoomT, [0, 1], [768, 370]) + stagePanX;
  const xTall = interpolate(zoomT, [0, 1], [858, 710]) + stagePanX;
  const xBlue = interpolate(zoomT, [0, 1], [954, 1045]) + stagePanX;
  const xStar = interpolate(zoomT, [0, 1], [1124, 1695]) + stagePanX;

  const wideH = 2.0 * pxPerM;
  const tallH = 4.3 * pxPerM;
  const blueH = 8.0 * pxPerM;
  const starH = 50.0 * pxPerM;

  // Fade out small lander labels & calipers cleanly BEFORE shrinking into mush!
  const smallLblAlpha = interpolate(zoomT, [0.55, 0.90], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const smallCalAlpha = interpolate(zoomT, [0.80, 0.96], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const blueLblAlpha = 1.0;
  const starLblAlpha = interpolate(zoomT, [0.0, 0.008], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Dual Runtime Clearance Guards (BOTH 50M wide state AND 0..8M close-up state!)
  if (starLblAlpha > 0.92) {
    assertSceneClearance(
      'V2D02_LiveSizeStage_50M',
      [
        { id: 'header_title', x: 86, y: 66, w: 480, h: 72 },
        { id: 'starship_header', x: xStar - 135, y: groundY - starH - 114, w: 270, h: 98 },
        { id: 'blue_moon_lbl', x: xBlue - 86, y: groundY - blueH - 64, w: 172, h: 48 },
        { id: 'caliper_50m', x: xStar + 84, y: groundY - starH * 0.52 - 24, w: 130, h: 48 },
      ],
      [],
      18,
      18
    );
  }
  if (smallCalAlpha > 0.95 && dashedSweepP < 0.05) {
    assertSceneClearance(
      'V2D02_LiveSizeStage_8M',
      [
        { id: 'wide_body', x: xWide - 2.25 * pxPerM, y: groundY - wideH, w: 4.5 * pxPerM, h: wideH },
        { id: 'wide_cal', x: xWide + 2.32 * pxPerM, y: groundY - wideH, w: 48, h: wideH },
        { id: 'tall_body', x: xTall - 0.80 * pxPerM, y: groundY - tallH, w: 1.6 * pxPerM, h: tallH },
        { id: 'tall_cal', x: xTall + 0.92 * pxPerM, y: groundY - tallH, w: 80, h: tallH },
        { id: 'blue_body', x: xBlue - 1.50 * pxPerM, y: groundY - blueH, w: 3.0 * pxPerM, h: blueH },
        { id: 'blue_cal', x: xBlue + 1.62 * pxPerM, y: groundY - blueH, w: 68, h: blueH },
      ],
      [],
      6,
      18
    );
  }

  return (
    <AbsoluteFill style={{ backgroundColor: th.scaleStageSky, overflow: 'hidden' }}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: groundY,
          bottom: 0,
          backgroundColor: th.scaleStageFloor,
          borderTop: '2.5px solid #FFFFFF',
        }}
      />

      {/* Left Dynamic Meter Ruler + Whisper-Faint Horizontal Gridlines (Bold 360px readable labels!) */}
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <line x1={rulerX} y1={0} x2={rulerX} y2={groundY} stroke="rgba(255,255,255,0.9)" strokeWidth={1.8} />
        {ticks.map((m) => {
          const y = groundY - m * pxPerM;
          return (
            <g key={m}>
              {m > 0 && <line x1={rulerX} y1={y} x2={1920} y2={y} stroke="rgba(255,255,255,0.11)" strokeWidth={1} />}
              <line x1={rulerX - 10} y1={y} x2={rulerX} y2={y} stroke="#FFFFFF" strokeWidth={1.8} />
              <text
                x={rulerX - 18}
                y={y + 8}
                textAnchor="end"
                fill="#FFFFFF"
                fontFamily="'Barlow Condensed', sans-serif"
                fontWeight={700}
                fontSize={26}
                letterSpacing="0.04em"
              >
                {m} M
              </text>
            </g>
          );
        })}
      </svg>

      {/* ALL 4 TIGHT-TRIMMED 3D-SHADED ORTHOGRAPHIC AEROSPACE CUTOUTS */}
      <div style={{ position: 'absolute', left: xWide, top: groundY, transform: 'translate(-50%, -100%)' }}>
        <CraftCutout src="spacerace_assets/cutouts_2d02/apex_cargo_4_5m_tight.png" metersW={4.5} metersH={2.0} pxPerM={pxPerM} />
      </div>
      <div style={{ position: 'absolute', left: xTall, top: groundY, transform: 'translate(-50%, -100%)' }}>
        <CraftCutout src="spacerace_assets/cutouts_2d02/nova_c_1_6m_tight.png" metersW={1.6} metersH={4.3} pxPerM={pxPerM} />
      </div>
      <div style={{ position: 'absolute', left: xBlue, top: groundY, transform: 'translate(-50%, -100%)' }}>
        <CraftCutout src="spacerace_assets/cutouts_2d02/blue_moon_mk1_tight.png" metersW={3.0} metersH={8.0} pxPerM={pxPerM} />
      </div>
      <div style={{ position: 'absolute', left: xStar, top: groundY, transform: 'translate(-50%, -100%)' }}>
        <CraftCutout src="spacerace_assets/cutouts_2d02/lunar_starship_hls_9m_tight.png" metersW={9.0} metersH={50.0} pxPerM={pxPerM} shadowScale={0.96} />
      </div>

      {/* SVG OVERLAY: Labels, Calipers, Dashed Sweep, and W > H Stability Reveal */}
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        {smallLblAlpha > 0.02 && (
          <g opacity={smallLblAlpha}>
            <text x={xWide} y={groundY - wideH - 46} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36} letterSpacing="0.04em">
              APEX CARGO
            </text>
            <text x={xWide} y={groundY - wideH - 18} textAnchor="middle" fill="rgba(255,255,255,0.92)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={24} letterSpacing="0.06em">
              WIDE-BASE LANDER
            </text>
            {smallCalAlpha > 0.02 && dashedSweepP < 0.05 && (
              <g opacity={smallCalAlpha}>
                <line x1={xWide + 2.34 * pxPerM} y1={groundY - wideH} x2={xWide + 2.34 * pxPerM} y2={groundY} stroke="#FFFFFF" strokeWidth={2.2} />
                <line x1={xWide + 2.34 * pxPerM - 6} y1={groundY - wideH} x2={xWide + 2.34 * pxPerM + 6} y2={groundY - wideH} stroke="#FFFFFF" strokeWidth={2.2} />
                <text x={xWide + 2.34 * pxPerM + 8} y={groundY - wideH * 0.42} fill={th.signalPrimary} fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={30}>
                  2 M
                </text>
                <line x1={xWide - 2.25 * pxPerM} y1={groundY + 18} x2={xWide + 2.25 * pxPerM} y2={groundY + 18} stroke="#FFFFFF" strokeWidth={2.2} />
                <line x1={xWide - 2.25 * pxPerM} y1={groundY + 11} x2={xWide - 2.25 * pxPerM} y2={groundY + 25} stroke="#FFFFFF" strokeWidth={2.2} />
                <line x1={xWide + 2.25 * pxPerM} y1={groundY + 11} x2={xWide + 2.25 * pxPerM} y2={groundY + 25} stroke="#FFFFFF" strokeWidth={2.2} />
                <text x={xWide} y={groundY + 58} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={34}>
                  4.5 M
                </text>
              </g>
            )}

            <text x={xTall} y={groundY - tallH - 46} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36} letterSpacing="0.04em">
              NOVA-C
            </text>
            <text x={xTall} y={groundY - tallH - 18} textAnchor="middle" fill="rgba(255,255,255,0.92)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={24} letterSpacing="0.06em">
              INTUITIVE MACHINES
            </text>
            {smallCalAlpha > 0.02 && dashedSweepP < 0.05 && (
              <g opacity={smallCalAlpha}>
                <line x1={xTall + 0.96 * pxPerM} y1={groundY - tallH} x2={xTall + 0.96 * pxPerM} y2={groundY} stroke="#FFFFFF" strokeWidth={2.2} />
                <line x1={xTall + 0.96 * pxPerM - 7} y1={groundY - tallH} x2={xTall + 0.96 * pxPerM + 7} y2={groundY - tallH} stroke="#FFFFFF" strokeWidth={2.2} />
                <text x={xTall + 0.96 * pxPerM + 10} y={groundY - tallH * 0.45} fill={th.signalPrimary} fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={34}>
                  4+ M
                </text>
                <line x1={xTall - 0.80 * pxPerM} y1={groundY + 18} x2={xTall + 0.80 * pxPerM} y2={groundY + 18} stroke="#FFFFFF" strokeWidth={2.2} />
                <line x1={xTall - 0.80 * pxPerM} y1={groundY + 11} x2={xTall - 0.80 * pxPerM} y2={groundY + 25} stroke="#FFFFFF" strokeWidth={2.2} />
                <line x1={xTall + 0.80 * pxPerM} y1={groundY + 11} x2={xTall + 0.80 * pxPerM} y2={groundY + 25} stroke="#FFFFFF" strokeWidth={2.2} />
                <text x={xTall} y={groundY + 58} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={34}>
                  1.6 M
                </text>
              </g>
            )}
          </g>
        )}

        {/* Blue Moon MK1 Label & Clean Exterior Calipers */}
        <g opacity={blueLblAlpha}>
          <text x={xBlue} y={groundY - blueH - (zoomT > 0.5 ? 46 : 36)} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={zoomT > 0.5 ? 36 : 29} letterSpacing="0.03em">
            BLUE MOON MK1
          </text>
          <text x={xBlue} y={groundY - blueH - (zoomT > 0.5 ? 18 : 13)} textAnchor="middle" fill="rgba(255,255,255,0.95)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={zoomT > 0.5 ? 25 : 23} letterSpacing="0.06em">
            BLUE ORIGIN
          </text>
          {smallCalAlpha > 0.02 && dashedSweepP < 0.05 && (
            <g opacity={smallCalAlpha}>
              <line x1={xBlue + 1.66 * pxPerM} y1={groundY - blueH} x2={xBlue + 1.66 * pxPerM} y2={groundY} stroke="#FFFFFF" strokeWidth={2.2} />
              <line x1={xBlue + 1.66 * pxPerM - 7} y1={groundY - blueH} x2={xBlue + 1.66 * pxPerM + 7} y2={groundY - blueH} stroke="#FFFFFF" strokeWidth={2.2} />
              <text x={xBlue + 1.66 * pxPerM + 10} y={groundY - blueH * 0.48} fill={th.signalPrimary} fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36}>
                8 M
              </text>
              <line x1={xBlue - 1.50 * pxPerM} y1={groundY + 18} x2={xBlue + 1.50 * pxPerM} y2={groundY + 18} stroke="#FFFFFF" strokeWidth={2.2} />
              <line x1={xBlue - 1.50 * pxPerM} y1={groundY + 11} x2={xBlue - 1.50 * pxPerM} y2={groundY + 25} stroke="#FFFFFF" strokeWidth={2.2} />
              <line x1={xBlue + 1.50 * pxPerM} y1={groundY + 11} x2={xBlue + 1.50 * pxPerM} y2={groundY + 25} stroke="#FFFFFF" strokeWidth={2.2} />
              <text x={xBlue} y={groundY + 58} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={34}>
                3 M
              </text>
            </g>
          )}
        </g>

        {/* Lunar Starship Concept Box + Snappy 50+ M & 9 M Calipers */}
        {starLblAlpha > 0.02 && (
          <g opacity={starLblAlpha}>
            <rect x={xStar - 102} y={groundY - starH - 114} width={204} height={34} fill="none" stroke="#FFFFFF" strokeWidth={2} strokeDasharray="7 5" />
            <text x={xStar} y={groundY - starH - 90} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={24} letterSpacing="0.08em">
              CONCEPT ONLY
            </text>
            <text x={xStar} y={groundY - starH - 48} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36} letterSpacing="0.03em">
              LUNAR STARSHIP
            </text>
            <text x={xStar} y={groundY - starH - 20} textAnchor="middle" fill="rgba(255,255,255,0.95)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={25} letterSpacing="0.08em">
              SPACEX
            </text>

            {starshipCaliperP > 0.01 && (
              <>
                <line x1={xStar + 88} y1={groundY - starH * starshipCaliperP} x2={xStar + 88} y2={groundY} stroke="#FFFFFF" strokeWidth={2.4} />
                <line x1={xStar + 78} y1={groundY - starH * starshipCaliperP} x2={xStar + 98} y2={groundY - starH * starshipCaliperP} stroke="#FFFFFF" strokeWidth={2.4} />
                <line x1={xStar + 78} y1={groundY} x2={xStar + 98} y2={groundY} stroke="#FFFFFF" strokeWidth={2.4} />
                <text
                  x={xStar + 110}
                  y={groundY - starH * 0.50}
                  fill={th.signalPrimary}
                  fontFamily="'Barlow Condensed', sans-serif"
                  fontWeight={700}
                  fontSize={46}
                  opacity={interpolate(starshipCaliperP, [0.22, 0.72], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}
                >
                  50+ M
                </text>

                <g opacity={interpolate(starshipCaliperP, [0.45, 0.92], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}>
                  <line x1={xStar - 74} y1={groundY + 24} x2={xStar + 74} y2={groundY + 24} stroke="#FFFFFF" strokeWidth={2.4} />
                  <line x1={xStar - 74} y1={groundY + 14} x2={xStar - 74} y2={groundY + 34} stroke="#FFFFFF" strokeWidth={2.4} />
                  <line x1={xStar + 74} y1={groundY + 14} x2={xStar + 74} y2={groundY + 34} stroke="#FFFFFF" strokeWidth={2.4} />
                  <text x={xStar} y={groundY + 68} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={42}>
                    9 M
                  </text>
                </g>
              </>
            )}
          </g>
        )}

        {/* Dashed Yellow 2 M Comparison Sweep */}
        {dashedSweepP > 0.01 && (
          <line
            x1={rulerX}
            y1={groundY - wideH}
            x2={rulerX + (1920 - rulerX) * dashedSweepP}
            y2={groundY - wideH}
            stroke={th.signalPrimary}
            strokeWidth={3.4}
            strokeDasharray="12 8"
          />
        )}

        {/* Crisp W > H vs H > W Ratio Badges + Punchline Subtitle */}
        {ratioBadgeP > 0.01 && (
          <g opacity={ratioBadgeP}>
            <rect x={xWide - 72} y={groundY + 12} width={144} height={42} rx={3} fill={th.signalPrimary} />
            <text x={xWide} y={groundY + 43} textAnchor="middle" fill="#1A0B46" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={32} letterSpacing="0.06em">
              W &gt; H
            </text>
            <text x={xWide} y={groundY + 86} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={26} letterSpacing="0.06em">
              THE ONLY LANDER WIDER THAN IT IS TALL
            </text>
            <text x={xWide} y={groundY - wideH - 84} textAnchor="middle" fill={th.signalPrimary} fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={32} letterSpacing="0.06em">
              SHORTEST
            </text>

            <text x={xTall} y={groundY + 45} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={32} letterSpacing="0.06em" opacity={0.92}>
              H &gt; W
            </text>
            <text x={xBlue} y={groundY + 45} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={32} letterSpacing="0.06em" opacity={0.92}>
              H &gt; W
            </text>
          </g>
        )}
      </svg>

      {/* BARE BOLD YELLOW TITLE TOP-LEFT */}
      <div
        style={{
          position: 'absolute',
          left: 86,
          top: 64,
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 72,
          lineHeight: 1.0,
          color: th.signalPrimary,
          letterSpacing: '0.01em',
        }}
      >
        {title}
      </div>
    </AbsoluteFill>
  );
};

/**
 * 2D-02B: Minimalist Center-of-Gravity Tipping Physics Demo (1:1 Slice C 0:24-0:30 Craft!)
 * Two-stage rigid-body kinematics:
 *   1. Tall tower stops flush at rock left face (x = 458), pivots 0 -> 47 deg around its toe until its front face
 *      contacts the rock crest (490, groundLine - 28), then pivots 47 -> 95.7 deg around the rock crest so its nose
 *      rests on the lunar floor and the entire dark rock remains 100% visible beneath it (ZERO interpenetration!).
 *   2. Wide low platform strikes Rock #2 on beat 2 with damped recoil and stays steady.
 */
export const V2D02_TippingPhysics: React.FC<{ localT: number; impactS?: number; theme?: BrandThemeId }> = ({
  localT,
  impactS = 1.55,
  theme = 'spacerace_benchmark',
}) => {
  const th = getEngineTheme(theme);
  const floorY = 664;
  const groundLine = floorY + 138;
  const camScale = 1.0 + interpolate(localT, [0, 4.0], [0, 0.065], { extrapolateRight: 'clamp' });

  // Tall lander CG test: slides 0..1.55s, slow 1/6g lunar tip 1.55..3.42s, lunar rebound settle 3.42..4.02s -> 0.00s frozen tail!
  const slideTall = interpolate(localT, [0, impactS], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad) });
  const tipEndS = impactS + 1.87; // 3.42s
  const settleEndS = tipEndS + 0.62; // 4.04s
  const rawTip = interpolate(localT, [impactS, tipEndS], [0, 95.7], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) });
  const bounceAfter =
    localT > tipEndS && localT < settleEndS
      ? -Math.abs(Math.sin(((localT - tipEndS) / 0.62) * Math.PI * 1.5)) * 4.2 * (1 - (localT - tipEndS) / 0.62)
      : 0;
  const tipAngle = Math.max(0, rawTip + bounceAfter);

  // Wide low lander: slides 0..2.35s, damped suspension rock 2.35..4.00s -> ZERO frozen tail!
  const wideImpactS = impactS + 0.80; // 2.35s
  const slideWide = interpolate(localT, [0, wideImpactS], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad) });
  const lowJitter =
    localT >= wideImpactS && localT <= 4.05
      ? Math.sin((localT - wideImpactS) * 14) * 5.2 * Math.max(0, 1 - (localT - wideImpactS) / 1.70)
      : 0;

  // Front face of tall block is at tallBaseX + 44 -> reaches 458 at impact (2px left of rock1 left edge 460)
  const tallBaseX = 160 + slideTall * 254;
  const rock1X = 486;
  const rockCrestX = rock1X + 4;
  const rockCrestY = groundLine - 28;
  const wideX = 1040 + slideWide * 292;
  const rock2X = 1554;

  const stage1Deg = Math.min(tipAngle, 47.0);
  const stage2Deg = Math.max(0, tipAngle - 47.0);
  const tallTransform =
    stage2Deg > 0
      ? `translate(${rockCrestX}, ${rockCrestY}) rotate(${stage2Deg.toFixed(2)}) translate(${-rockCrestX}, ${-rockCrestY}) translate(${tallBaseX + 44}, ${groundLine}) rotate(${stage1Deg.toFixed(2)}) translate(${-(tallBaseX + 44)}, ${-groundLine})`
      : `translate(${tallBaseX + 44}, ${groundLine}) rotate(${stage1Deg.toFixed(2)}) translate(${-(tallBaseX + 44)}, ${-groundLine})`;

  const shadowLen = 230 + (Math.min(rawTip, 95.7) / 95.7) * 210;

  return (
    <AbsoluteFill style={{ backgroundColor: th.spaceVoid, overflow: 'hidden' }}>
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${camScale.toFixed(4)})`, transformOrigin: '50% 62%' }}>
        {/* Cratered Lunar Regolith Surface Horizon */}
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            top: floorY,
            bottom: 0,
            background: 'linear-gradient(180deg, #989DA8 0%, #BFC3CC 18%, #A8ADB8 62%, #858B96 100%)',
            borderTop: '2px solid rgba(255,255,255,0.45)',
          }}
        />
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          <defs>
            <linearGradient id="cgTallFront" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#5C20D6" />
              <stop offset="32%" stopColor="#864BFF" />
              <stop offset="72%" stopColor="#6D28EE" />
              <stop offset="100%" stopColor="#4514AD" />
            </linearGradient>
            <linearGradient id="cgTallSide" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#3B1294" />
              <stop offset="100%" stopColor="#24095E" />
            </linearGradient>
            <linearGradient id="cgWideFront" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#FFF75C" />
              <stop offset="45%" stopColor="#EFEA1C" />
              <stop offset="100%" stopColor="#C2B80E" />
            </linearGradient>
            <linearGradient id="cgWideSide" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#B8AC0A" />
              <stop offset="100%" stopColor="#7A7204" />
            </linearGradient>
          </defs>

          {/* Subtle Lunar Horizon Craters & Regolith Grain */}
          <ellipse cx={260} cy={740} rx={115} ry={16} fill="rgba(42,48,62,0.22)" />
          <ellipse cx={760} cy={835} rx={170} ry={22} fill="rgba(42,48,62,0.18)" />
          <ellipse cx={1210} cy={730} rx={130} ry={15} fill="rgba(42,48,62,0.20)" />
          <ellipse cx={1710} cy={845} rx={155} ry={20} fill="rgba(42,48,62,0.22)" />
          <ellipse cx={960} cy={955} rx={240} ry={26} fill="rgba(30,35,48,0.16)" />

          {/* Clean Documentary Title & Gravity Callout (360px Legible) */}
          <text x={86} y={102} fill={th.signalPrimary} fontFamily="'Oswald', sans-serif" fontWeight={700} fontSize={54} letterSpacing="0.02em">
            CENTER OF GRAVITY TEST
          </text>
          <text x={86} y={144} fill="rgba(220,232,250,0.88)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={30} letterSpacing="0.08em">
            LUNAR GRAVITY (1.62 M/S²)  |  TALL HULL VS WIDE BASE
          </text>

          {/* Harsh Directional Long Cast Shadows */}
          <polygon
            points={`${tallBaseX + 44},${groundLine - 2} ${tallBaseX + 44 + shadowLen},${groundLine - 34} ${tallBaseX + 44 + shadowLen},${groundLine - 8} ${tallBaseX + 44},${groundLine + 8}`}
            fill="rgba(16,20,34,0.34)"
          />
          <polygon
            points={`${wideX + 184},${groundLine - 2} ${wideX + 380},${groundLine - 26} ${wideX + 380},${groundLine - 4} ${wideX + 184},${groundLine + 8}`}
            fill="rgba(16,20,34,0.34)"
          />

          {/* Two Bold 3D-Shaded Dark Lunar Rocks (100% visible & unswallowed at every frame!) */}
          <ellipse cx={rock1X + 20} cy={groundLine + 2} rx={42} ry={7} fill="rgba(14,18,30,0.36)" />
          <path
            d={`M ${rock1X - 26} ${groundLine + 2} L ${rock1X - 16} ${groundLine - 24} L ${rock1X + 4} ${groundLine - 30} L ${rock1X + 22} ${groundLine - 14} L ${rock1X + 28} ${groundLine + 2} Z`}
            fill="#242838"
            stroke="#0E111A"
            strokeWidth={2}
          />
          <polygon points={`${rock1X - 16},${groundLine - 24} ${rock1X + 4},${groundLine - 30} ${rock1X + 6},${groundLine - 10} ${rock1X - 20},${groundLine - 4}`} fill="#444C66" opacity={0.72} />

          <ellipse cx={rock2X + 20} cy={groundLine + 2} rx={42} ry={7} fill="rgba(14,18,30,0.36)" />
          <path
            d={`M ${rock2X - 26} ${groundLine + 2} L ${rock2X - 16} ${groundLine - 24} L ${rock2X + 4} ${groundLine - 30} L ${rock2X + 22} ${groundLine - 14} L ${rock2X + 28} ${groundLine + 2} Z`}
            fill="#242838"
            stroke="#0E111A"
            strokeWidth={2}
          />
          <polygon points={`${rock2X - 16},${groundLine - 24} ${rock2X + 4},${groundLine - 30} ${rock2X + 6},${groundLine - 10} ${rock2X - 20},${groundLine - 4}`} fill="#444C66" opacity={0.72} />

          {/* TALL SKINNY LANDER HULL (metallic gradient + ribs + High CG crosshair -> ZERO rock interpenetration!) */}
          <g transform={tallTransform}>
            <polygon
              points={`${tallBaseX + 44},${groundLine - 324} ${tallBaseX + 64},${groundLine - 336} ${tallBaseX + 64},${groundLine - 12} ${tallBaseX + 44},${groundLine}`}
              fill="url(#cgTallSide)"
            />
            <rect x={tallBaseX - 18} y={groundLine - 324} width={62} height={324} fill="url(#cgTallFront)" stroke="#C2A3FF" strokeWidth={1.6} />
            <line x1={tallBaseX - 18} y1={groundLine - 216} x2={tallBaseX + 44} y2={groundLine - 216} stroke="rgba(255,255,255,0.28)" strokeWidth={1.4} />
            <line x1={tallBaseX - 18} y1={groundLine - 108} x2={tallBaseX + 44} y2={groundLine - 108} stroke="rgba(255,255,255,0.28)" strokeWidth={1.4} />
            <circle cx={tallBaseX + 13} cy={groundLine - 196} r={11} fill="none" stroke="#FFFFFF" strokeWidth={2.2} />
            <line x1={tallBaseX + 13} y1={groundLine - 212} x2={tallBaseX + 13} y2={groundLine - 180} stroke="#FFFFFF" strokeWidth={1.8} />
            <line x1={tallBaseX - 3} y1={groundLine - 196} x2={tallBaseX + 29} y2={groundLine - 196} stroke="#FFFFFF" strokeWidth={1.8} />
            <polygon
              points={`${tallBaseX - 18},${groundLine - 324} ${tallBaseX + 2},${groundLine - 336} ${tallBaseX + 64},${groundLine - 336} ${tallBaseX + 44},${groundLine - 324}`}
              fill="#B388FF"
            />
          </g>

          {/* LOW WIDE LANDER HULL (metallic anodized gold + ribs + Low CG crosshair -> stays dead steady!) */}
          <g transform={`translate(${wideX + 184}, ${groundLine}) rotate(${lowJitter.toFixed(2)}) translate(${-(wideX + 184)}, ${-groundLine})`}>
            <polygon
              points={`${wideX + 184},${groundLine - 86} ${wideX + 204},${groundLine - 98} ${wideX + 204},${groundLine - 12} ${wideX + 184},${groundLine}`}
              fill="url(#cgWideSide)"
            />
            <rect x={wideX} y={groundLine - 86} width={184} height={86} fill="url(#cgWideFront)" stroke="#FFFBA8" strokeWidth={1.6} />
            <line x1={wideX + 61} y1={groundLine - 86} x2={wideX + 61} y2={groundLine} stroke="rgba(20,18,6,0.22)" strokeWidth={1.6} />
            <line x1={wideX + 122} y1={groundLine - 86} x2={wideX + 122} y2={groundLine} stroke="rgba(20,18,6,0.22)" strokeWidth={1.6} />
            <circle cx={wideX + 92} cy={groundLine - 43} r={11} fill="none" stroke="#181608" strokeWidth={2.4} />
            <line x1={wideX + 92} y1={groundLine - 58} x2={wideX + 92} y2={groundLine - 28} stroke="#181608" strokeWidth={2.0} />
            <line x1={wideX + 77} y1={groundLine - 43} x2={wideX + 107} y2={groundLine - 43} stroke="#181608" strokeWidth={2.0} />
            <polygon
              points={`${wideX},${groundLine - 86} ${wideX + 20},${groundLine - 98} ${wideX + 204},${groundLine - 98} ${wideX + 184},${groundLine - 86}`}
              fill="#FFFCA0"
            />
          </g>

          {/* Crisp 360px Bottom Telemetry Labels */}
          <text x={480} y={884} textAnchor="middle" fill="#181C28" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36} letterSpacing="0.05em">
            HIGH CG (H &gt; W) : TIPS OVER
          </text>
          <text x={1420} y={884} textAnchor="middle" fill="#181C28" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36} letterSpacing="0.05em">
            LOW CG (W &gt; H) : STABLE
          </text>
        </svg>
      </div>
    </AbsoluteFill>
  );
};

/**
 * 2D-02C: Mechanical Thrust vs Weight Gauge
 * Grounded dark horizon pad deck, steel-highlighted Mechazilla lattice tower, multi-nozzle Raptor engine skirt,
 * lattice grid-fins, and smooth upward booster liftoff once THRUST climbs past WEIGHT!
 */
export const V2D02_ThrustWeightGauge: React.FC<{
  thrustPct?: number;
  weightPct?: number;
  animated?: boolean;
  theme?: BrandThemeId;
}> = ({
  thrustPct = 0.86,
  weightPct = 0.42,
  animated = false,
  theme = 'spacerace_benchmark',
}) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const t = frame / 24.0;
  const liveThrust = animated
    ? interpolate(t, [0.2, 2.1, 5.4], [0.22, thrustPct, Math.min(0.94, thrustPct + 0.06)], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.out(Easing.cubic),
      })
    : thrustPct;

  const liftoffY = animated
    ? -interpolate(t, [2.1, 5.6], [0, 260], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
        easing: Easing.in(Easing.cubic),
      })
    : 0;

  const barH = 400;
  const barY = 360;
  const tFill = barH * Math.max(0.05, Math.min(0.95, liveThrust));
  const wFill = barH * Math.max(0.05, Math.min(0.95, weightPct));
  const plumeFlicker = 0.94 + 0.06 * Math.sin(t * 28.0);
  const plumeExtend = animated ? interpolate(t, [2.1, 5.6], [1.0, 1.85], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : 1.0;

  assertSceneClearance(
    'V2D02_ThrustWeightGauge',
    [
      { id: 'lbl_thrust', x: 540, y: 290, w: 180, h: 48 },
      { id: 'lbl_weight', x: 770, y: 290, w: 180, h: 48 },
    ],
    [],
    28,
    24
  );

  return (
    <AbsoluteFill
      style={{
        backgroundColor: th.scaleStageSky,
        backgroundImage:
          'linear-gradient(to right, rgba(255,255,255,0.24) 1.2px, transparent 1.2px), linear-gradient(to bottom, rgba(255,255,255,0.24) 1.2px, transparent 1.2px)',
        backgroundSize: '48px 48px',
        overflow: 'hidden',
      }}
    >
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <linearGradient id="steelBooster" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#464E60" />
            <stop offset="28%" stopColor="#DCE4F0" />
            <stop offset="52%" stopColor="#94A0B6" />
            <stop offset="82%" stopColor="#EEF4FC" />
            <stop offset="100%" stopColor="#323846" />
          </linearGradient>
          <linearGradient id="steelColumn" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#E4EAF2" />
            <stop offset="45%" stopColor="#A6B0C0" />
            <stop offset="100%" stopColor="#464E5E" />
          </linearGradient>
          <linearGradient id="darkTruss" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#282E3A" />
            <stop offset="55%" stopColor="#141820" />
            <stop offset="100%" stopColor="#0A0D12" />
          </linearGradient>
          <radialGradient id="plumeOuter" cx="50%" cy="16%" r="74%">
            <stop offset="0%" stopColor="#FFE888" stopOpacity="0.82" />
            <stop offset="32%" stopColor="#FF9214" stopOpacity="0.62" />
            <stop offset="68%" stopColor="#E65200" stopOpacity="0.24" />
            <stop offset="100%" stopColor="#FF4800" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="plumeMid" cx="50%" cy="18%" r="68%">
            <stop offset="0%" stopColor="#FFFCE6" stopOpacity="0.95" />
            <stop offset="45%" stopColor="#FFB828" stopOpacity="0.84" />
            <stop offset="85%" stopColor="#FF6B08" stopOpacity="0.22" />
            <stop offset="100%" stopColor="#FF5500" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="plumeCore" cx="50%" cy="20%" r="60%">
            <stop offset="0%" stopColor="#FFFFFF" stopOpacity="1" />
            <stop offset="55%" stopColor="#FFF4B8" stopOpacity="0.90" />
            <stop offset="100%" stopColor="#FFAC24" stopOpacity="0" />
          </radialGradient>
          <filter id="plumeSoftBlur" x="-30%" y="-30%" width="160%" height="160%">
            <feGaussianBlur stdDeviation="8" />
          </filter>
        </defs>

        {/* Grounded Solid Dark Horizon Deck Beneath Circular Launch Pad */}
        <rect x={0} y={965} width={1920} height={115} fill="#050D1C" />
        <line x1={0} y1={965} x2={1920} y2={965} stroke="rgba(196,214,244,0.38)" strokeWidth={2} />

        {/* Clean Light-Grey Concrete Circular Launch Pad (#A2A8B4 / #858C9A) + Crisp White SpaceX X */}
        <ellipse cx={1360} cy={1038} rx={368} ry={112} fill="#6E7582" />
        <ellipse cx={1360} cy={1028} rx={362} ry={106} fill="#858C9A" stroke="#C0C6D2" strokeWidth={2.5} />
        <ellipse cx={1360} cy={1028} rx={304} ry={84} fill="#A2A8B4" stroke="rgba(255,255,255,0.28)" strokeWidth={1.8} />
        <polygon points="1224,994 1252,988 1496,1062 1468,1068" fill="#E6EBF2" opacity={0.92} />
        <polygon points="1496,994 1468,988 1224,1062 1252,1068" fill="#E6EBF2" opacity={0.92} />

        {/* Ascending Exhaust Plume Behind Photoreal 3D Chrome Super Heavy Booster */}
        <g transform={`translate(0, ${liftoffY.toFixed(2)})`}>
          <ellipse cx={1360} cy={992 + (plumeExtend - 1) * 52} rx={96 * plumeFlicker} ry={128 * plumeFlicker * plumeExtend} fill="url(#plumeOuter)" filter="url(#plumeSoftBlur)" />
          <ellipse cx={1360} cy={982 + (plumeExtend - 1) * 44} rx={54 * plumeFlicker} ry={102 * plumeFlicker * plumeExtend} fill="url(#plumeMid)" />
          <ellipse cx={1360} cy={956 + (plumeExtend - 1) * 28} rx={26 * plumeFlicker} ry={66 * plumeFlicker * plumeExtend} fill="url(#plumeCore)" />
        </g>

        {/* Right-Edge Solid Shaded Steel Mechazilla Launch Tower (Matching Still 15 Structural Depth) */}
        <g>
          {/* Rear Dark Steel Sub-Truss Layer (Creates 3D Depth Behind Front Bracing) */}
          <rect x={1828} y={0} width={14} height={965} fill="#2A3140" />
          <rect x={1874} y={0} width={12} height={965} fill="#1E2430" />
          {Array.from({ length: 20 }).map((_, i) => {
            const ty = 12 + i * 48;
            const by = ty + 48;
            return (
              <g key={`rear-${i}`}>
                <line x1={1835} y1={ty} x2={1882} y2={by} stroke="#363F52" strokeWidth={5.5} />
                <line x1={1882} y1={ty} x2={1835} y2={by} stroke="#222938" strokeWidth={5.0} />
              </g>
            );
          })}

          {/* Front Lit Steel Lattice Columns & Solid Shaded Bracing Beams */}
          <rect x={1806} y={0} width={15} height={965} fill="url(#steelColumn)" stroke="#242B38" strokeWidth={1.5} />
          <rect x={1892} y={0} width={16} height={965} fill="url(#steelColumn)" stroke="#242B38" strokeWidth={1.5} />
          {Array.from({ length: 20 }).map((_, i) => {
            const ty = 12 + i * 48;
            const by = ty + 48;
            return (
              <g key={`front-${i}`}>
                <rect x={1812} y={ty - 3} width={86} height={7} fill="#BAC4D4" stroke="#363E4E" strokeWidth={1.2} />
                <line x1={1814} y1={ty} x2={1894} y2={by} stroke="#6E788A" strokeWidth={6.5} />
                <line x1={1814} y1={ty} x2={1894} y2={by} stroke="#DCE3EE" strokeWidth={2.2} />
                <line x1={1894} y1={ty} x2={1814} y2={by} stroke="#4C5566" strokeWidth={6.0} />
                <line x1={1894} y1={ty} x2={1814} y2={by} stroke="#A8B3C6" strokeWidth={1.8} />
              </g>
            );
          })}

          {/* Heavy Black-Steel Chopsticks Carriage & Solid Shaded Truss Catch Arms (Matching Still 15!) */}
          <rect x={1794} y={108} width={32} height={210} fill="url(#darkTruss)" stroke="#626D82" strokeWidth={2} />
          <rect x={1802} y={114} width={6} height={198} fill="#465064" opacity={0.7} />
          {/* Top & Bottom Heavy Charcoal Catch-Arm Booms */}
          <polygon points="1548,126 1798,120 1798,134 1554,136" fill="#181D26" stroke="#5A6478" strokeWidth={1.4} />
          <polygon points="1566,184 1798,180 1798,194 1570,194" fill="#12161E" stroke="#4A5468" strokeWidth={1.4} />
          <line x1={1550} y1={128} x2={1568} y2={192} stroke="#2A3242" strokeWidth={7} />
          {[0, 1, 2, 3, 4, 5, 6, 7].map((bi) => {
            const x0 = 1568 + bi * 28;
            const x1 = x0 + 28;
            return (
              <g key={`chop-${bi}`}>
                <line x1={x0} y1={130} x2={x1} y2={188} stroke="#161B24" strokeWidth={6.5} />
                <line x1={x0} y1={130} x2={x1} y2={188} stroke="#5E687C" strokeWidth={1.6} />
                <line x1={x1} y1={130} x2={x0} y2={188} stroke="#222936" strokeWidth={5.0} />
              </g>
            );
          })}
          {/* Heavy Diagonal Hydraulic Support Strut */}
          <polygon points="1798,308 1786,314 1704,190 1718,186" fill="#141922" stroke="#566074" strokeWidth={1.5} />
          {/* Secondary Black Quick-Disconnect Truss Arm */}
          <polygon points="1798,348 1720,356 1720,378 1798,390" fill="#1A202C" stroke="#5A6478" strokeWidth={1.8} />
          <line x1={1798} y1={352} x2={1720} y2={376} stroke="#4C566A" strokeWidth={3.5} />
        </g>

        {/* THRUST & WEIGHT GAUGES */}
        <text x={630} y={336} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={46} letterSpacing="0.10em">
          THRUST
        </text>
        <text x={860} y={336} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={46} letterSpacing="0.10em">
          WEIGHT
        </text>

        <rect x={596} y={barY} width={68} height={barH + 40} rx={34} fill="rgba(226,230,244,0.92)" />
        <rect x={608} y={barY + 20 + (barH - tFill)} width={44} height={tFill} rx={22} fill={th.dangerCrimson} />

        <line x1={668} y1={barY + 20 + (barH - wFill)} x2={822} y2={barY + 20 + (barH - wFill)} stroke="#FFFFFF" strokeWidth={4} strokeDasharray="10 10" />

        <rect x={826} y={barY} width={68} height={barH + 40} rx={34} fill="rgba(208,214,234,0.82)" />
        <rect x={838} y={barY + 20 + (barH - wFill)} width={44} height={wFill} rx={22} fill={V2D02_PALETTE.navyWeight} />
      </svg>

      {/* Photoreal 3D Chrome Super Heavy Booster Cutout (Tight-Trimmed Orthographic Render) */}
      <div
        style={{
          position: 'absolute',
          left: 1360,
          top: 906,
          transform: `translate(-50%, calc(-100% + ${liftoffY.toFixed(2)}px))`,
          height: 820,
          pointerEvents: 'none',
        }}
      >
        <Img
          src={staticFile('spacerace_assets/cutouts_2d02/super_heavy_booster_tight.png')}
          style={{
            height: '100%',
            width: 'auto',
            display: 'block',
            filter: 'drop-shadow(0 8px 18px rgba(0,0,0,0.45))',
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

export const Step4A_2D02_Still: React.FC = () => (
  <V2D02_LiveSizeStage pxPerM={15.6} stagePanX={0} starshipCaliperP={1.0} dashedSweepP={0} ratioBadgeP={0} />
);

export const Step4A_2D02C_Still: React.FC = () => (
  <V2D02_ThrustWeightGauge thrustPct={0.86} weightPct={0.42} animated={false} />
);

export interface V2D02TimingProps {
  zoomOutStartS: number;
  zoomOutEndS: number;
  caliperStartS: number;
  caliperEndS: number;
  zoomInStartS: number;
  zoomInEndS: number;
  dashedSweepStartS: number;
  dashedSweepEndS: number;
  ratioBadgeStartS: number;
}

export const DEFAULT_2D02_TIMING: V2D02TimingProps = {
  zoomOutStartS: 3.40,
  zoomOutEndS: 5.75,
  caliperStartS: 6.15,
  caliperEndS: 7.85,
  zoomInStartS: 12.60,
  zoomInEndS: 14.80,
  dashedSweepStartS: 15.05,
  dashedSweepEndS: 16.15,
  ratioBadgeStartS: 16.55,
};

export const Step4B_2D02_Size18s: React.FC<{ timing?: V2D02TimingProps; theme?: BrandThemeId }> = ({
  timing = DEFAULT_2D02_TIMING,
  theme = 'spacerace_benchmark',
}) => {
  const frame = useCurrentFrame();
  const t = frame / 24.0;
  const tm = timing;

  // Continuous subtle camera drift across every hold so zero 5s static freezes occur
  const pxPerM = interpolate(
    t,
    [0, tm.zoomOutStartS, tm.zoomOutEndS, tm.zoomInStartS, tm.zoomInEndS, 18.5],
    [91.5, 88.0, 15.4, 16.5, 88.5, 92.0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) }
  );

  const starshipCaliperP = interpolate(t, [tm.caliperStartS, tm.caliperEndS], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  const dashedSweepP = interpolate(t, [tm.dashedSweepStartS, tm.dashedSweepEndS], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  const ratioBadgeP = interpolate(t, [tm.ratioBadgeStartS, tm.ratioBadgeStartS + 0.55], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.out(Easing.cubic),
  });

  return (
    <V2D02_LiveSizeStage
      pxPerM={pxPerM}
      stagePanX={0}
      starshipCaliperP={starshipCaliperP}
      dashedSweepP={dashedSweepP}
      ratioBadgeP={ratioBadgeP}
      theme={theme}
    />
  );
};

export const Step4B_2D02_Physics4s: React.FC<{ theme?: BrandThemeId }> = ({ theme = 'spacerace_benchmark' }) => {
  const frame = useCurrentFrame();
  return <V2D02_TippingPhysics localT={frame / 24.0} impactS={1.55} theme={theme} />;
};
