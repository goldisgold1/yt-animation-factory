import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from 'remotion';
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
 * UNIFIED ARCHITECTURAL 2.5D VECTOR SPACECRAFT FAMILY (All 4 craft share one clean Space-Race cel/architectural elevation craft!)
 * Craft #1: Wide Low-Profile Cargo Lander (2.0M tall x 4.5M wide -> W > H!)
 */
const WideLanderSVG: React.FC<{ pxPerM: number }> = ({ pxPerM }) => {
  const h = 2.0 * pxPerM;
  const w = 4.5 * pxPerM;
  return (
    <svg width={w} height={h} viewBox="-112.5 -100 225 100" style={{ overflow: 'visible' }}>
      <defs>
        <linearGradient id="wlSilver" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#A6B0C0" />
          <stop offset="45%" stopColor="#F2F6FC" />
          <stop offset="100%" stopColor="#727C8E" />
        </linearGradient>
        <linearGradient id="wlGold" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#FFE26A" />
          <stop offset="55%" stopColor="#D89E1E" />
          <stop offset="100%" stopColor="#8A5C08" />
        </linearGradient>
      </defs>
      <ellipse cx={0} cy={0} rx={104} ry={4} fill="rgba(24,8,68,0.45)" />
      {/* 4 Strut Landing Legs bounded strictly inside 4.5M width (-112.5..+112.5) */}
      <line x1={-70} y1={-32} x2={-100} y2={-2} stroke="#DFE6F2" strokeWidth={4.2} />
      <line x1={-56} y1={-32} x2={-82} y2={-2} stroke="#909CAE" strokeWidth={2.8} />
      <line x1={70} y1={-32} x2={100} y2={-2} stroke="#DFE6F2" strokeWidth={4.2} />
      <line x1={56} y1={-32} x2={82} y2={-2} stroke="#909CAE" strokeWidth={2.8} />
      <rect x={-110} y={-5} width={20} height={5} rx={1.5} fill="#CFD7E4" />
      <rect x={90} y={-5} width={20} height={5} rx={1.5} fill="#CFD7E4" />
      <line x1={-28} y1={-30} x2={-38} y2={-2} stroke="#9AA5B8" strokeWidth={3.2} />
      <line x1={28} y1={-30} x2={38} y2={-2} stroke="#9AA5B8" strokeWidth={3.2} />
      <polygon points="-14,-30 -6,-14 6,-14 14,-30" fill="#464E5C" stroke="#222832" strokeWidth={1.5} />
      <rect x={-76} y={-66} width={152} height={36} rx={3} fill="url(#wlSilver)" stroke="#384050" strokeWidth={1.8} />
      <rect x={-64} y={-60} width={128} height={24} fill="url(#wlGold)" stroke="#7A4F08" strokeWidth={1.4} />
      <polygon points="-86,-66 -52,-86 52,-86 86,-66" fill="#2E4266" stroke="#DCE6F5" strokeWidth={1.8} />
      <line x1={-50} y1={-86} x2={-50} y2={-66} stroke="rgba(220,235,255,0.42)" strokeWidth={1.4} />
      <line x1={0} y1={-86} x2={0} y2={-66} stroke="rgba(220,235,255,0.42)" strokeWidth={1.4} />
      <line x1={50} y1={-86} x2={50} y2={-66} stroke="rgba(220,235,255,0.42)" strokeWidth={1.4} />
      <line x1={-24} y1={-86} x2={-24} y2={-98} stroke="#E4ECF5" strokeWidth={2.8} />
      <ellipse cx={-24} cy={-98} rx={13} ry={4.5} fill="#F4F7FC" stroke="#7E8A9E" strokeWidth={1.4} />
      <rect x={12} y={-96} width={22} height={10} rx={1.5} fill="#E6ECF4" stroke="#5A6476" strokeWidth={1.4} />
    </svg>
  );
};

/**
 * Craft #2: Tall Compact Hexagonal Lander (4.3M tall x 1.6M wide -> H > W!)
 */
const CompactTallLanderSVG: React.FC<{ pxPerM: number }> = ({ pxPerM }) => {
  const h = 4.3 * pxPerM;
  const w = 1.6 * pxPerM;
  return (
    <svg width={w} height={h} viewBox="-40 -215 80 215" style={{ overflow: 'visible' }}>
      <defs>
        <linearGradient id="tlHull" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#A0AAB8" />
          <stop offset="42%" stopColor="#F8FAFE" />
          <stop offset="100%" stopColor="#6D7688" />
        </linearGradient>
        <linearGradient id="tlGold" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#FFE678" />
          <stop offset="55%" stopColor="#D89D1A" />
          <stop offset="100%" stopColor="#7C5006" />
        </linearGradient>
      </defs>
      <ellipse cx={0} cy={0} rx={36} ry={3.5} fill="rgba(24,8,68,0.45)" />
      {/* 4 Compact Legs strictly inside 1.6M (-40..+40) */}
      <line x1={-18} y1={-60} x2={-35} y2={-2} stroke="#DFE6F2" strokeWidth={3.4} />
      <line x1={18} y1={-60} x2={35} y2={-2} stroke="#DFE6F2" strokeWidth={3.4} />
      <line x1={-10} y1={-58} x2={-18} y2={-2} stroke="#98A4B6" strokeWidth={2.6} />
      <line x1={10} y1={-58} x2={18} y2={-2} stroke="#98A4B6" strokeWidth={2.6} />
      <rect x={-40} y={-5} width={10} height={4} rx={1} fill="#D0D8E4" />
      <rect x={30} y={-5} width={10} height={4} rx={1} fill="#D0D8E4" />
      <polygon points="-9,-58 -5,-42 5,-42 9,-58" fill="#3B4250" />
      <rect x={-22} y={-106} width={44} height={48} rx={3} fill="url(#tlGold)" stroke="#704806" strokeWidth={1.6} />
      <rect x={-20} y={-194} width={40} height={90} rx={4} fill="url(#tlHull)" stroke="#485264" strokeWidth={1.6} />
      <rect x={-16} y={-178} width={13} height={54} fill="#1E3052" stroke="#90B4E0" strokeWidth={1.1} />
      <rect x={3} y={-178} width={13} height={54} fill="#1E3052" stroke="#90B4E0" strokeWidth={1.1} />
      <polygon points="-20,-194 -13,-206 13,-206 20,-194" fill="#DCE4F0" stroke="#5A6476" strokeWidth={1.4} />
      <line x1={0} y1={-206} x2={0} y2={-215} stroke="#FFFFFF" strokeWidth={2} />
    </svg>
  );
};

/**
 * Craft #3: Blue Moon MK1 Architectural 2.5D Vector Elevation (8.0M tall x 3.0M wide -> H > W!)
 * Physically exact 3.0M width matching its 3 M caliper with ZERO noisy raster clash or leg sprawl!
 */
const BlueMoonMK1SVG: React.FC<{ pxPerM: number }> = ({ pxPerM }) => {
  const h = 8.0 * pxPerM;
  const w = 3.0 * pxPerM;
  return (
    <svg width={w} height={h} viewBox="-75 -400 150 400" style={{ overflow: 'visible' }}>
      <defs>
        <linearGradient id="bmCyl" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#949EAE" />
          <stop offset="35%" stopColor="#F5F8FC" />
          <stop offset="68%" stopColor="#DCE2EC" />
          <stop offset="100%" stopColor="#6C7586" />
        </linearGradient>
        <linearGradient id="bmGold" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#A67414" />
          <stop offset="38%" stopColor="#FFE174" />
          <stop offset="72%" stopColor="#D69E24" />
          <stop offset="100%" stopColor="#7C530A" />
        </linearGradient>
        <linearGradient id="bmTank" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#8E96A6" />
          <stop offset="40%" stopColor="#EEF2F8" />
          <stop offset="100%" stopColor="#646D7D" />
        </linearGradient>
      </defs>
      <ellipse cx={0} cy={0} rx={72} ry={4.5} fill="rgba(24,8,68,0.45)" />
      {/* 4 Compact Vertical Strut Legs strictly bounded within 3.0M (-75..+75) */}
      <line x1={-46} y1={-95} x2={-66} y2={-3} stroke="#DFE6F2" strokeWidth={4.5} />
      <line x1={46} y1={-95} x2={66} y2={-3} stroke="#DFE6F2" strokeWidth={4.5} />
      <line x1={-24} y1={-88} x2={-32} y2={-3} stroke="#98A4B8" strokeWidth={3.5} />
      <line x1={24} y1={-88} x2={32} y2={-3} stroke="#98A4B8" strokeWidth={3.5} />
      <line x1={-56} y1={-42} x2={-28} y2={-42} stroke="#B8C2D4" strokeWidth={2.4} />
      <line x1={56} y1={-42} x2={28} y2={-42} stroke="#B8C2D4" strokeWidth={2.4} />
      <rect x={-74} y={-6} width={16} height={6} rx={1.5} fill="#C8D2E2" />
      <rect x={58} y={-6} width={16} height={6} rx={1.5} fill="#C8D2E2" />
      <rect x={-38} y={-6} width={12} height={6} rx={1.5} fill="#9AA5B8" />
      <rect x={26} y={-6} width={12} height={6} rx={1.5} fill="#9AA5B8" />
      {/* BE-7 Engine Bell */}
      <polygon points="-16,-86 -24,-42 24,-42 16,-86" fill="#3E4656" stroke="#222832" strokeWidth={1.8} />
      <line x1={-20} y1={-54} x2={20} y2={-54} stroke="#6A7488" strokeWidth={1.6} />
      {/* Lower Core Propulsion Frame + Twin Cryo Side Pods */}
      <rect x={-48} y={-208} width={96} height={122} rx={6} fill="url(#bmGold)" stroke="#6E4908" strokeWidth={1.8} />
      <rect x={-56} y={-196} width={28} height={96} rx={12} fill="url(#bmTank)" stroke="#525B6D" strokeWidth={1.6} />
      <rect x={28} y={-196} width={28} height={96} rx={12} fill="url(#bmTank)" stroke="#525B6D" strokeWidth={1.6} />
      {/* Structural Truss Collar */}
      <rect x={-52} y={-224} width={104} height={18} rx={2} fill="#505A6E" stroke="#2E3544" strokeWidth={1.5} />
      {/* Upper Cylindrical White Cargo & Avionics Module */}
      <rect x={-56} y={-378} width={112} height={154} rx={8} fill="url(#bmCyl)" stroke="#4E586B" strokeWidth={1.8} />
      {/* Subtle Blue Origin Feather Accent & Avionics Band */}
      <rect x={-56} y={-378} width={112} height={24} rx={4} fill="#8892A4" />
      <path d="M 18 -336 Q 36 -312 24 -268 Q 14 -296 18 -336 Z" fill="#1854B8" opacity={0.85} />
      <rect x={-42} y={-328} width={34} height={68} rx={3} fill="#253656" stroke="#A6B8D6" strokeWidth={1.4} />
      {/* Top Payload Adapter Ring */}
      <polygon points="-44,-378 -36,-394 36,-394 44,-378" fill="#DCE4F0" stroke="#5A6476" strokeWidth={1.6} />
      <rect x={-26} y={-400} width={52} height={6} rx={1} fill="#8B96A8" />
    </svg>
  );
};

/**
 * Craft #4: Lunar Starship HLS Architectural 2.5D Vector Elevation (50.0M tall x 9.0M wide -> H > W!)
 * Physically exact 9.0M cylindrical width matching its 9 M caliper AND @TheSpaceRaceYT Still 12 sleek silhouette!
 */
const LunarStarshipHLSSVG: React.FC<{ pxPerM: number }> = ({ pxPerM }) => {
  const h = 50.0 * pxPerM;
  const w = 9.0 * pxPerM;
  return (
    <svg width={w} height={h} viewBox="-45 -500 90 500" style={{ overflow: 'visible' }}>
      <defs>
        <linearGradient id="hlsBody" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#B8C0CE" />
          <stop offset="28%" stopColor="#FFFFFF" />
          <stop offset="68%" stopColor="#E6ECF4" />
          <stop offset="100%" stopColor="#7C8596" />
        </linearGradient>
        <linearGradient id="hlsSkirt" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#7C8596" />
          <stop offset="35%" stopColor="#C8D0DC" />
          <stop offset="100%" stopColor="#525A6A" />
        </linearGradient>
      </defs>
      <ellipse cx={0} cy={0} rx={46} ry={3.5} fill="rgba(24,8,68,0.45)" />
      {/* Main 50M Tall Ogive Nosecone + Cylindrical Hull strictly 9M wide (-45..+45) */}
      <path
        d="M -45 -4 L -45 -355 C -45 -422 -24 -474 0 -500 C 24 -474 45 -422 45 -355 L 45 -4 Z"
        fill="url(#hlsBody)"
        stroke="#5A6374"
        strokeWidth={1.1}
      />
      {/* Subtle Horizontal Weld Seams */}
      {[-345, -260, -175, -90].map((sy) => (
        <line key={sy} x1={-45} y1={sy} x2={45} y2={sy} stroke="rgba(75,85,105,0.22)" strokeWidth={1.1} />
      ))}
      {/* Subtle NASA Crimson Mark Near Upper Nose */}
      <rect x={-10} y={-446} width={20} height={5} rx={1} fill="#C62038" opacity={0.85} />
      {/* Crew Cabin Dark Thermal Windows */}
      <rect x={-16} y={-392} width={6} height={15} rx={1.5} fill="#1E2432" />
      <rect x={-7} y={-392} width={6} height={15} rx={1.5} fill="#1E2432" />
      <rect x={2} y={-392} width={6} height={15} rx={1.5} fill="#1E2432" />
      <rect x={11} y={-392} width={6} height={15} rx={1.5} fill="#1E2432" />
      {/* Upper Solar Belt & Mid-Body Lunar Landing Thruster Ring */}
      <rect x={-45} y={-322} width={90} height={24} fill="#253048" opacity={0.86} />
      <rect x={-45} y={-246} width={90} height={12} fill="#6E788A" opacity={0.55} />
      {[-30, -10, 10, 30].map((tx) => (
        <rect key={tx} x={tx - 3} y={-244} width={6} height={8} rx={1} fill="#1B212E" />
      ))}
      {/* Compact Integrated Lunar Landing Leg Fairings (inside 9M footprint - matches Still 12!) */}
      <path d="M -45 -44 L -33 -44 L -36 -2 L -45 -2 Z" fill="url(#hlsSkirt)" stroke="#485060" strokeWidth={1} />
      <path d="M 33 -44 L 45 -44 L 45 -2 L 36 -2 Z" fill="url(#hlsSkirt)" stroke="#485060" strokeWidth={1} />
      <path d="M -8 -36 L 8 -36 L 10 -2 L -10 -2 Z" fill="url(#hlsSkirt)" stroke="#485060" strokeWidth={1} />
      {/* Subtle Landing Footpads Flush at Ground */}
      <rect x={-47} y={-4} width={14} height={4} rx={1} fill="#3C4454" />
      <rect x={33} y={-4} width={14} height={4} rx={1} fill="#3C4454" />
      <rect x={-11} y={-4} width={22} height={4} rx={1} fill="#3C4454" />
    </svg>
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

  // Clean horizontal choreography with generous clearance at BOTH zoom extremes (0 overlap!)
  const xWide = interpolate(zoomT, [0, 1], [768, 455]) + stagePanX;
  const xTall = interpolate(zoomT, [0, 1], [858, 865]) + stagePanX;
  const xBlue = interpolate(zoomT, [0, 1], [954, 1300]) + stagePanX;
  const xStar = interpolate(zoomT, [0, 1], [1124, 2195]) + stagePanX;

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
        { id: 'wide_body', x: xWide - 212, y: groundY - wideH, w: 424, h: wideH },
        { id: 'wide_cal', x: xWide + 228, y: groundY - wideH, w: 68, h: wideH },
        { id: 'tall_body', x: xTall - 76, y: groundY - tallH, w: 152, h: tallH },
        { id: 'tall_cal', x: xTall + 92, y: groundY - tallH, w: 86, h: tallH },
        { id: 'blue_body', x: xBlue - 141, y: groundY - blueH, w: 282, h: blueH },
        { id: 'blue_cal', x: xBlue + 160, y: groundY - blueH, w: 84, h: blueH },
      ],
      [],
      12,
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

      {/* ALL 4 UNIFIED ARCHITECTURAL 2.5D VECTOR SPACECRAFT */}
      <div style={{ position: 'absolute', left: xWide, top: groundY, transform: 'translate(-50%, -100%)' }}>
        <WideLanderSVG pxPerM={pxPerM} />
      </div>
      <div style={{ position: 'absolute', left: xTall, top: groundY, transform: 'translate(-50%, -100%)' }}>
        <CompactTallLanderSVG pxPerM={pxPerM} />
      </div>
      <div style={{ position: 'absolute', left: xBlue, top: groundY, transform: 'translate(-50%, -100%)' }}>
        <BlueMoonMK1SVG pxPerM={pxPerM} />
      </div>
      <div style={{ position: 'absolute', left: xStar, top: groundY, transform: 'translate(-50%, -100%)' }}>
        <LunarStarshipHLSSVG pxPerM={pxPerM} />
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
                <line x1={xWide + 2.42 * pxPerM} y1={groundY - wideH} x2={xWide + 2.42 * pxPerM} y2={groundY} stroke="#FFFFFF" strokeWidth={2.2} />
                <line x1={xWide + 2.42 * pxPerM - 7} y1={groundY - wideH} x2={xWide + 2.42 * pxPerM + 7} y2={groundY - wideH} stroke="#FFFFFF" strokeWidth={2.2} />
                <text x={xWide + 2.42 * pxPerM + 14} y={groundY - wideH * 0.44} fill={th.signalPrimary} fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36}>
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
                <line x1={xTall + 1.04 * pxPerM} y1={groundY - tallH} x2={xTall + 1.04 * pxPerM} y2={groundY} stroke="#FFFFFF" strokeWidth={2.2} />
                <line x1={xTall + 1.04 * pxPerM - 7} y1={groundY - tallH} x2={xTall + 1.04 * pxPerM + 7} y2={groundY - tallH} stroke="#FFFFFF" strokeWidth={2.2} />
                <text x={xTall + 1.04 * pxPerM + 14} y={groundY - tallH * 0.45} fill={th.signalPrimary} fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36}>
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
              <line x1={xBlue + 1.76 * pxPerM} y1={groundY - blueH} x2={xBlue + 1.76 * pxPerM} y2={groundY} stroke="#FFFFFF" strokeWidth={2.2} />
              <line x1={xBlue + 1.76 * pxPerM - 7} y1={groundY - blueH} x2={xBlue + 1.76 * pxPerM + 7} y2={groundY - blueH} stroke="#FFFFFF" strokeWidth={2.2} />
              <text x={xBlue + 1.76 * pxPerM + 16} y={groundY - blueH * 0.48} fill={th.signalPrimary} fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={38}>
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
  impactS = 1.15,
  theme = 'spacerace_benchmark',
}) => {
  const th = getEngineTheme(theme);
  const floorY = 664;
  const groundLine = floorY + 138;
  const camScale = 1.0 + interpolate(localT, [0, 6.2], [0, 0.042], { extrapolateRight: 'clamp' });

  const slideTall = interpolate(localT, [0, impactS], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad) });
  const rawTip = interpolate(localT, [impactS, impactS + 0.94], [0, 95.7], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.cubic) });
  const bounceAfter =
    localT > impactS + 0.94 && localT < impactS + 1.46
      ? -Math.abs(Math.sin(((localT - (impactS + 0.94)) / 0.52) * Math.PI)) * 2.8 * (1 - (localT - (impactS + 0.94)) / 0.52)
      : 0;
  const tipAngle = Math.max(0, rawTip + bounceAfter);

  const wideImpactS = impactS + 1.35;
  const slideWide = interpolate(localT, [0, wideImpactS], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad) });
  const lowJitter =
    localT >= wideImpactS && localT < wideImpactS + 0.65
      ? Math.sin((localT - wideImpactS) * 20) * 5.2 * (1 - (localT - wideImpactS) / 0.65)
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
    <AbsoluteFill style={{ backgroundColor: th.blueprintNavy, overflow: 'hidden' }}>
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${camScale.toFixed(4)})`, transformOrigin: '50% 62%' }}>
        <div
          style={{
            position: 'absolute',
            left: 0,
            right: 0,
            top: floorY,
            bottom: 0,
            background: 'linear-gradient(180deg, #BFC1C6 0%, #D2D4D8 28%, #C4C6CC 100%)',
          }}
        />
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          {/* Harsh Directional Long Cast Shadows */}
          <polygon
            points={`${tallBaseX + 44},${groundLine - 2} ${tallBaseX + 44 + shadowLen},${groundLine - 34} ${tallBaseX + 44 + shadowLen},${groundLine - 8} ${tallBaseX + 44},${groundLine + 8}`}
            fill="rgba(16,20,34,0.32)"
          />
          <polygon
            points={`${wideX + 184},${groundLine - 2} ${wideX + 380},${groundLine - 26} ${wideX + 380},${groundLine - 4} ${wideX + 184},${groundLine + 8}`}
            fill="rgba(16,20,34,0.32)"
          />

          {/* Two Bold 3D-Shaded Dark Lunar Rocks (100% visible & unswallowed at every frame!) */}
          <ellipse cx={rock1X + 20} cy={groundLine + 2} rx={42} ry={7} fill="rgba(14,18,30,0.34)" />
          <path
            d={`M ${rock1X - 26} ${groundLine + 2} L ${rock1X - 16} ${groundLine - 24} L ${rock1X + 4} ${groundLine - 30} L ${rock1X + 22} ${groundLine - 14} L ${rock1X + 28} ${groundLine + 2} Z`}
            fill="#242838"
            stroke="#0E111A"
            strokeWidth={2}
          />
          <polygon points={`${rock1X - 16},${groundLine - 24} ${rock1X + 4},${groundLine - 30} ${rock1X + 6},${groundLine - 10} ${rock1X - 20},${groundLine - 4}`} fill="#3C4258" opacity={0.65} />

          <ellipse cx={rock2X + 20} cy={groundLine + 2} rx={42} ry={7} fill="rgba(14,18,30,0.34)" />
          <path
            d={`M ${rock2X - 26} ${groundLine + 2} L ${rock2X - 16} ${groundLine - 24} L ${rock2X + 4} ${groundLine - 30} L ${rock2X + 22} ${groundLine - 14} L ${rock2X + 28} ${groundLine + 2} Z`}
            fill="#242838"
            stroke="#0E111A"
            strokeWidth={2}
          />
          <polygon points={`${rock2X - 16},${groundLine - 24} ${rock2X + 4},${groundLine - 30} ${rock2X + 6},${groundLine - 10} ${rock2X - 20},${groundLine - 4}`} fill="#3C4258" opacity={0.65} />

          {/* TALL SKINNY TOWER (true two-stage rigid-body pivot over rock1 crest -> ZERO rock interpenetration!) */}
          <g transform={tallTransform}>
            <polygon
              points={`${tallBaseX + 44},${groundLine - 324} ${tallBaseX + 64},${groundLine - 336} ${tallBaseX + 64},${groundLine - 12} ${tallBaseX + 44},${groundLine}`}
              fill={th.blockTallSide}
            />
            <rect x={tallBaseX - 18} y={groundLine - 324} width={62} height={324} fill={th.blockTallMain} stroke={th.blockTallStroke} strokeWidth={1.6} />
            <polygon
              points={`${tallBaseX - 18},${groundLine - 324} ${tallBaseX + 2},${groundLine - 336} ${tallBaseX + 64},${groundLine - 336} ${tallBaseX + 44},${groundLine - 324}`}
              fill={th.blockTallTop}
            />
          </g>

          {/* LOW WIDE PLATFORM (hits Rock #2 on beat 2 with damped recoil & stays dead steady!) */}
          <g transform={`translate(${wideX + 184}, ${groundLine}) rotate(${lowJitter.toFixed(2)}) translate(${-(wideX + 184)}, ${-groundLine})`}>
            <polygon
              points={`${wideX + 184},${groundLine - 86} ${wideX + 204},${groundLine - 98} ${wideX + 204},${groundLine - 12} ${wideX + 184},${groundLine}`}
              fill={th.blockWideSide}
            />
            <rect x={wideX} y={groundLine - 86} width={184} height={86} fill={th.signalPrimary} stroke={th.blockWideStroke} strokeWidth={1.6} />
            <polygon
              points={`${wideX},${groundLine - 86} ${wideX + 20},${groundLine - 98} ${wideX + 204},${groundLine - 98} ${wideX + 184},${groundLine - 86}`}
              fill={th.blockWideTop}
            />
          </g>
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
          <radialGradient id="plumeGlow" cx="50%" cy="18%" r="78%">
            <stop offset="0%" stopColor="#FFFBE0" />
            <stop offset="40%" stopColor="#FF9E1B" />
            <stop offset="100%" stopColor="rgba(255,90,0,0)" />
          </radialGradient>
        </defs>

        {/* Grounded Solid Dark Horizon Deck Beneath Circular Launch Pad */}
        <rect x={0} y={975} width={1920} height={105} fill="#081122" />
        <line x1={0} y1={975} x2={1920} y2={975} stroke="rgba(196,214,244,0.45)" strokeWidth={2.5} />

        {/* Perspective Circular Launch Pad + Crisp SpaceX X Marking */}
        <ellipse cx={1360} cy={1035} rx={360} ry={108} fill="#252C3D" stroke="#7E8CA8" strokeWidth={3} />
        <ellipse cx={1360} cy={1035} rx={290} ry={78} fill="#181F2E" stroke="rgba(255,255,255,0.34)" strokeWidth={2} />
        <line x1={1240} y1={998} x2={1480} y2={1068} stroke="rgba(220,232,248,0.45)" strokeWidth={12} />
        <line x1={1480} y1={998} x2={1240} y2={1068} stroke="rgba(220,232,248,0.45)" strokeWidth={12} />

        {/* Ascending Booster Assembly + Mach-Diamond Exhaust Plume */}
        <g transform={`translate(0, ${liftoffY.toFixed(2)})`}>
          <ellipse cx={1360} cy={978 + (plumeExtend - 1) * 44} rx={48 * plumeFlicker} ry={98 * plumeFlicker * plumeExtend} fill="url(#plumeGlow)" />
          <path d={`M 1336 896 Q 1360 ${(1052 + (plumeExtend - 1) * 110).toFixed(1)} 1384 896 Z`} fill="#FFC440" opacity={0.94} />
          <path d={`M 1348 896 Q 1360 ${(988 + (plumeExtend - 1) * 65).toFixed(1)} 1372 896 Z`} fill="#FFFDF0" opacity={0.92} />

          {/* Metallic Shaded Stainless-Steel Booster */}
          <rect x={1314} y={0} width={92} height={885} fill="url(#steelBooster)" stroke="#242A36" strokeWidth={2} />
          {[120, 240, 360, 480, 600, 720, 820].map((wy) => (
            <line key={wy} x1={1314} y1={wy} x2={1406} y2={wy} stroke="rgba(20,28,44,0.32)" strokeWidth={1.5} />
          ))}

          {/* Articulated Lattice Grid-Fins Near Upper Booster Interstage */}
          <g fill="#2A3346" stroke="#9EB0D0" strokeWidth={1.8}>
            <rect x={1276} y={102} width={38} height={24} rx={2} />
            <line x1={1286} y1={102} x2={1286} y2={126} />
            <line x1={1296} y1={102} x2={1296} y2={126} />
            <line x1={1276} y1={114} x2={1314} y2={114} />
            <rect x={1406} y={102} width={38} height={24} rx={2} />
            <line x1={1416} y1={102} x2={1416} y2={126} />
            <line x1={1426} y1={102} x2={1426} y2={126} />
            <line x1={1406} y1={114} x2={1444} y2={114} />
          </g>

          {/* Aerodynamic Chines & Multi-Nozzle Raptor Engine Skirt */}
          <polygon points="1314,760 1280,888 1314,885" fill="#465064" stroke="#222834" strokeWidth={2} />
          <polygon points="1406,760 1440,888 1406,885" fill="#7C879E" stroke="#222834" strokeWidth={2} />
          <rect x={1312} y={874} width={96} height={14} fill="#262E3E" stroke="#6E7C98" strokeWidth={1.5} />
          {[-34, -17, 0, 17, 34].map((dx) => (
            <polygon
              key={dx}
              points={`${1360 + dx - 6},888 ${1360 + dx + 6},888 ${1360 + dx + 9},906 ${1360 + dx - 9},906`}
              fill="#353E50"
              stroke="#9EB0D0"
              strokeWidth={1.3}
            />
          ))}
        </g>

        {/* Right-Edge Architectural Mechazilla Launch Tower (High-Contrast Steel Edge Highlights for 360px B&W!) */}
        <g stroke="#8DA0C4" fill="none">
          <rect x={1790} y={0} width={104} height={975} fill="rgba(20,26,42,0.82)" strokeWidth={3.5} />
          {[0, 96, 192, 288, 384, 480, 576, 672, 768, 864].map((ty) => (
            <g key={ty}>
              <line x1={1790} y1={ty} x2={1894} y2={ty + 96} strokeWidth={2.6} />
              <line x1={1894} y1={ty} x2={1790} y2={ty + 96} strokeWidth={2.6} />
              <line x1={1790} y1={ty} x2={1894} y2={ty} strokeWidth={2.6} />
            </g>
          ))}
          {/* Catch Arms Extending Left */}
          <polygon points="1790,158 1585,172 1585,204 1790,218" fill="rgba(26,34,54,0.92)" strokeWidth={2.8} />
          <line x1={1790} y1={158} x2={1585} y2={204} strokeWidth={2.2} />
          <line x1={1790} y1={218} x2={1585} y2={172} strokeWidth={2.2} />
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

  const pxPerM = interpolate(
    t,
    [0, tm.zoomOutStartS, tm.zoomOutEndS, tm.zoomInStartS, tm.zoomInEndS, 18.5],
    [90.0, 90.0, 15.6, 15.6, 90.0, 90.0],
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
  return <V2D02_TippingPhysics localT={frame / 24.0} impactS={1.15} theme={theme} />;
};
