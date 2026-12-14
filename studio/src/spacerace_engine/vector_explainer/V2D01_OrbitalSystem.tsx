import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { assertSceneClearance } from './layoutGuards';
import { BrandThemeId, getEngineTheme } from '../tokens';
import '@fontsource/oswald/700.css';
import '@fontsource/barlow-condensed/400.css';
import '@fontsource/barlow-condensed/500.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/barlow-condensed/700.css';
import '@fontsource/space-grotesk/400.css';
import '@fontsource/space-grotesk/500.css';

export interface OrbitalPlanetDatum {
  id: string;
  name: string;
  cx: number;
  cy: number;
  r: number;
  value: string;
  valDx?: number;
  valDy?: number;
  layer: 'back' | 'front';
  highlightProgress?: number; // 0..1 vivid purple left-to-right active sweep
}

export interface V2D01Props {
  title?: string;
  beltLabel?: string;
  camZoom?: number;
  camPanX?: number;
  camPanY?: number;
  sunPulse?: number;
  planets?: OrbitalPlanetDatum[];
  theme?: BrandThemeId;
}

// 100% NASA-accurate Solar System mean orbital velocities (km/s) - Original Dizzy Cosmos data on 1:1 2D-01 grammar!
export const DEFAULT_ORBITAL_SPEED_PLANETS: OrbitalPlanetDatum[] = [
  // Back outer planets sitting cleanly against the sweeping back Kuiper arc
  { id: 'uranus', name: 'URANUS', cx: 248, cy: 632, r: 47, value: '6.8', valDy: 78, layer: 'back', highlightProgress: 0 },
  { id: 'jupiter', name: 'JUPITER', cx: 534, cy: 544, r: 85, value: '13.1', valDy: 120, layer: 'back', highlightProgress: 0.34 },
  { id: 'saturn', name: 'SATURN', cx: 1204, cy: 482, r: 68, value: '9.7', valDy: 124, layer: 'back', highlightProgress: 0 },
  { id: 'neptune', name: 'NEPTUNE', cx: 1354, cy: 514, r: 35, value: '5.4', valDy: 66, layer: 'back', highlightProgress: 0 },
  // Front inner planets sitting cleanly ABOVE the lower foreground rocky rim (zero rock overlap!)
  { id: 'mercury', name: 'MERCURY', cx: 804, cy: 738, r: 22, value: '47.4', valDy: 58, layer: 'front', highlightProgress: 0 },
  { id: 'venus', name: 'VENUS', cx: 1106, cy: 808, r: 39, value: '35.0', valDy: 60, layer: 'front', highlightProgress: 1.0 },
  { id: 'earth', name: 'EARTH', cx: 1236, cy: 826, r: 45, value: '29.8', valDy: 64, layer: 'front', highlightProgress: 0 },
  { id: 'mars', name: 'MARS', cx: 1498, cy: 756, r: 19, value: '24.1', valDy: 48, layer: 'front', highlightProgress: 0 },
];

const renderPlanetBody = (p: OrbitalPlanetDatum) => {
  switch (p.id) {
    case 'uranus':
      return (
        <g key={p.id}>
          <circle cx={p.cx} cy={p.cy} r={p.r + 18} fill="url(#glowUranus)" />
          {/* Sleek luminous flat-vector fill matching Still 05 graphic clarity */}
          <circle cx={p.cx} cy={p.cy} r={p.r} fill="#8CEAEF" />
        </g>
      );
    case 'jupiter':
      return (
        <g key={p.id}>
          <circle cx={p.cx} cy={p.cy} r={p.r + 30} fill="url(#glowJupiter)" />
          <circle cx={p.cx} cy={p.cy} r={p.r} fill="#FBDF8E" />
        </g>
      );
    case 'saturn':
      return (
        <g key={p.id}>
          <circle cx={p.cx} cy={p.cy} r={p.r + 42} fill="url(#glowSaturnOuter)" />
          <circle cx={p.cx} cy={p.cy} r={p.r + 22} fill="#7C3014" opacity={0.88} />
          <circle cx={p.cx} cy={p.cy} r={p.r + 28} fill="none" stroke="#F8F0D4" strokeWidth={8.5} opacity={0.96} filter="url(#softRingGlow)" />
          <circle cx={p.cx} cy={p.cy} r={p.r} fill="#F9EEB8" />
        </g>
      );
    case 'neptune':
      return (
        <g key={p.id}>
          <circle cx={p.cx} cy={p.cy} r={p.r + 18} fill="url(#glowNeptune)" />
          <circle cx={p.cx} cy={p.cy} r={p.r} fill="#3642A8" />
        </g>
      );
    case 'mercury':
      return (
        <g key={p.id}>
          <circle cx={p.cx} cy={p.cy} r={p.r + 6} fill="rgba(198,205,212,0.22)" />
          <circle cx={p.cx} cy={p.cy} r={p.r} fill="#BFC4CA" />
        </g>
      );
    case 'venus':
      return (
        <g key={p.id}>
          <circle cx={p.cx} cy={p.cy} r={p.r + 12} fill="url(#glowVenus)" />
          <circle cx={p.cx} cy={p.cy} r={p.r} fill="#F4C916" stroke="#EA6416" strokeWidth={2.6} />
        </g>
      );
    case 'earth':
      return (
        <g key={p.id}>
          <circle cx={p.cx} cy={p.cy} r={p.r + 15} fill="url(#glowEarth)" />
          <clipPath id="earthVecClip">
            <circle cx={p.cx} cy={p.cy} r={p.r} />
          </clipPath>
          <circle cx={p.cx} cy={p.cy} r={p.r} fill="url(#fillEarthOcean)" />
          {/* Soft painterly vector landmasses matching Still 05 stylized globe */}
          <g clipPath="url(#earthVecClip)" filter="url(#softEarthLand)" opacity={0.92}>
            <path
              d={`M ${p.cx - 38} ${p.cy - 20} C ${p.cx - 18} ${p.cy - 36}, ${p.cx - 2} ${p.cy - 24}, ${p.cx - 8} ${p.cy - 6} C ${p.cx - 15} ${p.cy + 6}, ${p.cx - 30} ${p.cy + 8}, ${p.cx - 40} ${p.cy - 4} Z`}
              fill="#72E69E"
            />
            <path
              d={`M ${p.cx - 18} ${p.cy + 10} C ${p.cx - 6} ${p.cy + 6}, ${p.cx + 2} ${p.cy + 18}, ${p.cx - 6} ${p.cy + 36} C ${p.cx - 16} ${p.cy + 42}, ${p.cx - 28} ${p.cy + 26}, ${p.cx - 18} ${p.cy + 10} Z`}
              fill="#62D490"
            />
            <path
              d={`M ${p.cx + 12} ${p.cy - 28} C ${p.cx + 34} ${p.cy - 34}, ${p.cx + 48} ${p.cy - 8}, ${p.cx + 38} ${p.cy + 14} C ${p.cx + 22} ${p.cy + 22}, ${p.cx + 8} ${p.cy + 4}, ${p.cx + 10} ${p.cy - 10} Z`}
              fill="#7EEAA6"
            />
            <ellipse cx={p.cx + 4} cy={p.cy - 38} rx={22} ry={8} fill="#E6FBFF" opacity={0.72} />
          </g>
          <circle cx={p.cx} cy={p.cy} r={p.r} fill="none" stroke="rgba(165,240,255,0.48)" strokeWidth={2} />
        </g>
      );
    case 'mars':
    default:
      return (
        <g key={p.id}>
          <circle cx={p.cx} cy={p.cy} r={p.r + 10} fill="url(#glowMars)" />
          <circle cx={p.cx} cy={p.cy} r={p.r} fill="#F25B16" />
        </g>
      );
  }
};

const renderPlanetValue = (p: OrbitalPlanetDatum) => {
  const vx = p.cx + (p.valDx ?? 0);
  const vy = p.cy + (p.valDy ?? p.r + 36);
  const pillW = Math.max(76, p.value.length * 22 + 18);
  const pillH = 52;
  const hp = Math.max(0, Math.min(1, p.highlightProgress ?? 0));

  return (
    <g key={`${p.id}-val`}>
      {hp > 0.01 && (
        <rect
          x={vx - pillW / 2}
          y={vy - 38}
          width={pillW * hp}
          height={pillH}
          fill="#621EC0"
        />
      )}
      <text
        x={vx}
        y={vy}
        textAnchor="middle"
        fill="#F4F236"
        fontFamily="'Barlow Condensed', 'Space Grotesk', sans-serif"
        fontWeight={500}
        fontSize={44}
        letterSpacing="0.02em"
        filter="url(#yellowTextGlow)"
      >
        {p.value}
      </text>
    </g>
  );
};

export const V2D01_OrbitalSystem: React.FC<V2D01Props> = ({
  title = 'ORBITAL SPEED (KM/S)',
  beltLabel = 'KUIPER BELT',
  camZoom = 1.0,
  camPanX = 0,
  camPanY = 0,
  sunPulse = 1.0,
  planets = DEFAULT_ORBITAL_SPEED_PLANETS,
  theme = 'spacerace_benchmark',
}) => {
  const backPlanets = planets.filter((p) => p.layer === 'back');
  const frontPlanets = planets.filter((p) => p.layer === 'front');

  // Enforce runtime clearance guard (recreate-animation-style Step 4 law!)
  assertSceneClearance(
    'V2D01_OrbitalSystem',
    [
      { id: 'header_title', x: 1320, y: 24, w: 528, h: 66 },
      { id: 'belt_label', x: 1470, y: 444, w: 232, h: 42 },
      ...planets.map((p) => ({
        id: `val_${p.id}`,
        x: p.cx + (p.valDx ?? 0) - 42,
        y: p.cy + (p.valDy ?? p.r + 36) - 36,
        w: 84,
        h: 44,
      })),
    ],
    [],
    16,
    24
  );

  const sunX = 986;
  const sunY = 746;

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000', overflow: 'hidden' }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `translate(${camPanX}px, ${camPanY}px) scale(${camZoom})`,
          transformOrigin: '50% 62%',
        }}
      >
        {/* LAYER 1: Wide Silky Solar Corona Matching Still 05 Color & B&W Luminance Profile (mean_luma ~50!) */}
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          <defs>
            <radialGradient id="solarCoronaWide" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#FFFDE4" stopOpacity="1" />
              <stop offset="20%" stopColor="#FFE824" stopOpacity="0.98" />
              <stop offset="35%" stopColor="#D6B006" stopOpacity="0.82" />
              <stop offset="52%" stopColor="#8E680A" stopOpacity="0.48" />
              <stop offset="70%" stopColor="#462F06" stopOpacity="0.24" />
              <stop offset="86%" stopColor="#1A1104" stopOpacity="0.10" />
              <stop offset="100%" stopColor="#000000" stopOpacity="0" />
            </radialGradient>

            <radialGradient id="glowUranus" cx="50%" cy="50%" r="50%">
              <stop offset="55%" stopColor="#88EAEF" stopOpacity="0.48" />
              <stop offset="100%" stopColor="#88EAEF" stopOpacity="0" />
            </radialGradient>

            <radialGradient id="glowJupiter" cx="50%" cy="50%" r="50%">
              <stop offset="68%" stopColor="#C8281C" stopOpacity="0.72" />
              <stop offset="84%" stopColor="#8E1614" stopOpacity="0.34" />
              <stop offset="100%" stopColor="#000000" stopOpacity="0" />
            </radialGradient>

            <radialGradient id="glowSaturnOuter" cx="50%" cy="50%" r="50%">
              <stop offset="70%" stopColor="#FFF0B8" stopOpacity="0.44" />
              <stop offset="100%" stopColor="#FFF0B8" stopOpacity="0" />
            </radialGradient>

            <radialGradient id="glowNeptune" cx="50%" cy="50%" r="50%">
              <stop offset="56%" stopColor="#4A5EE0" stopOpacity="0.48" />
              <stop offset="100%" stopColor="#4A5EE0" stopOpacity="0" />
            </radialGradient>

            <radialGradient id="glowVenus" cx="50%" cy="50%" r="50%">
              <stop offset="64%" stopColor="#F57418" stopOpacity="0.58" />
              <stop offset="100%" stopColor="#F57418" stopOpacity="0" />
            </radialGradient>

            <radialGradient id="fillEarthOcean" cx="42%" cy="38%" r="62%">
              <stop offset="0%" stopColor="#72B8EA" />
              <stop offset="72%" stopColor="#5696CE" />
              <stop offset="100%" stopColor="#3E7AB4" />
            </radialGradient>
            <radialGradient id="glowEarth" cx="50%" cy="50%" r="50%">
              <stop offset="62%" stopColor="#7AE6FF" stopOpacity="0.46" />
              <stop offset="100%" stopColor="#7AE6FF" stopOpacity="0" />
            </radialGradient>

            <radialGradient id="glowMars" cx="50%" cy="50%" r="50%">
              <stop offset="56%" stopColor="#F25A14" stopOpacity="0.52" />
              <stop offset="100%" stopColor="#F25A14" stopOpacity="0" />
            </radialGradient>

            <filter id="softEarthLand" x="-15%" y="-15%" width="130%" height="130%">
              <feGaussianBlur stdDeviation="1.4" />
            </filter>
            <filter id="softRingGlow" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="0" stdDeviation="3.5" floodColor="#FFF5D0" floodOpacity="0.55" />
            </filter>
            <filter id="yellowTextGlow" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="0" stdDeviation="4.0" floodColor="#D4CE12" floodOpacity="0.48" />
            </filter>
          </defs>

          <ellipse
            cx={sunX}
            cy={sunY - 36}
            rx={940 * sunPulse}
            ry={700 * sunPulse}
            fill="url(#solarCoronaWide)"
          />
        </svg>

        {/* LAYER 2: Sweeping Back Arc of 3D-Lit Rocky Kuiper Belt */}
        <Img
          src={staticFile('spacerace_assets/vector_2d01/kuiper_ring_back_1080p.png')}
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}
        />

        {/* LAYER 3: Back Outer Planets + Blazing Pure-White Sun Core + Front Inner Planets */}
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          {backPlanets.map(renderPlanetBody)}

          {/* Blazing Pure White Solar Core */}
          <circle cx={sunX} cy={sunY} r={146} fill="rgba(255,248,165,0.42)" />
          <circle cx={sunX} cy={sunY} r={136} fill="#F9FCFF" />

          {frontPlanets.map(renderPlanetBody)}
        </svg>

        {/* LAYER 4: Bold Sweeping Foreground Sunlit Rocky Kuiper Belt Arc */}
        <Img
          src={staticFile('spacerace_assets/vector_2d01/kuiper_ring_front_1080p.png')}
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}
        />

        {/* LAYER 5: Bare Floating Data Values + Animated Purple Highlight Wipe + Curved Belt Label */}
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          {planets.map(renderPlanetValue)}

          {/* Clean bare angled label hugging the upper-right sweeping belt */}
          <text
            x={1586}
            y={476}
            textAnchor="middle"
            fill={getEngineTheme(theme).signalPrimary}
            fontFamily="'Barlow Condensed', sans-serif"
            fontWeight={500}
            fontSize={38}
            letterSpacing="0.06em"
            transform="rotate(5.2, 1586, 476)"
            filter="url(#yellowTextGlow)"
          >
            {beltLabel}
          </text>
        </svg>
      </div>

      {/* CLEAN SINGLE-LINE BARE TOP-RIGHT HEADER (360px phone crisp, ZERO boxes!) */}
      <div
        style={{
          position: 'absolute',
          right: 72,
          top: 24,
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 64,
          lineHeight: 1.0,
          color: getEngineTheme(theme).signalPrimary,
          letterSpacing: '0.01em',
          textShadow: '0 2px 14px rgba(236, 234, 34, 0.28)',
        }}
      >
        {title}
      </div>
    </AbsoluteFill>
  );
};

export const Step4A_2D01_Still: React.FC = () => <V2D01_OrbitalSystem />;
