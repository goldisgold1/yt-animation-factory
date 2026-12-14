import React from 'react';
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { assertSceneClearance } from './layoutGuards';
import { BrandThemeId, getEngineTheme } from '../tokens';
import '@fontsource/oswald/700.css';
import '@fontsource/barlow-condensed/500.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/barlow-condensed/700.css';

/**
 * 2D-04: Tactical Planetary / Lunar South Pole Surface Map Overlay
 * Matched 1:1 to @TheSpaceRaceYT Still 11 (11_2D_lunar_southpole_map_19.png)!
 * Full-bleed real NASA LROC South Pole topo mosaic, animated dual-tone yellow->orange target ring,
 * grazing solar rays from right, bare sharp crater callouts, and ONE minimal top-right 2 REASONS counter.
 */
export const V2D04_TacticalSurfaceMap: React.FC<{ activeReason?: string; reasonIndex?: string; theme?: BrandThemeId }> = ({
  activeReason = 'CONTINUOUS SUNLIGHT',
  reasonIndex = '01',
  theme = 'spacerace_benchmark',
}) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const t = frame / 24.0;

  const mapZoom = 1.02 + interpolate(t, [0, 8], [0, 0.055], { extrapolateRight: 'clamp' });
  const mapPanX = interpolate(t, [0, 8], [0, -18], { extrapolateRight: 'clamp' });

  // Target ring draws smoothly around Shackleton Crater over first 1.2s
  const ringR = 258;
  const ringPerim = 2 * Math.PI * ringR;
  const ringDraw = interpolate(t, [0.1, 1.3], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const rayProg = interpolate(t, [0.8, 1.8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });

  assertSceneClearance(
    'V2D04_TacticalSurfaceMap',
    [
      { id: 'main_title', x: 86, y: 78, w: 620, h: 74 },
      { id: 'reason_card', x: 1362, y: 58, w: 500, h: 118 },
      { id: 'crater_lbl', x: 842, y: 266, w: 230, h: 68 },
      { id: 'sunlight_lbl', x: 1554, y: 502, w: 300, h: 42 },
      { id: 'ridge_lbl', x: 1412, y: 856, w: 180, h: 44 },
    ],
    [],
    24,
    18
  );

  const ringCx = 1236;
  const ringCy = 588;

  return (
    <AbsoluteFill style={{ backgroundColor: '#161A22', overflow: 'hidden' }}>
      {/* Full-bleed Real NASA LROC Lunar South Pole Mosaic */}
      <Img
        src={staticFile('spacerace_assets/textures/lroc_shackleton_south_pole_1080p.jpg')}
        style={{
          position: 'absolute',
          inset: 0,
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `translateX(${mapPanX.toFixed(2)}px) scale(${mapZoom.toFixed(4)})`,
          filter: 'contrast(1.10) brightness(0.95)',
        }}
      />

      {/* Gentle edge darkening so bare white/yellow topography labels pop at 360px phone size */}
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at 56% 52%, rgba(0,0,0,0) 38%, rgba(0,0,0,0.44) 100%)',
          pointerEvents: 'none',
        }}
      />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          {/* Exact Still 11 dual-tone gradient ring: acid yellow on shadowed left -> bright solar orange on sunlit right! */}
          <linearGradient id="dualToneRing" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor={th.signalPrimary} />
            <stop offset="52%" stopColor={th.signalPrimary} />
            <stop offset="78%" stopColor="#FF9614" />
            <stop offset="100%" stopColor="#FF7A0A" />
          </linearGradient>
          <filter id="ringBloom" x="-15%" y="-15%" width="130%" height="130%">
            <feDropShadow dx="0" dy="0" stdDeviation="6" floodColor="#FFB018" floodOpacity="0.62" />
          </filter>
          <filter id="mapTextShadow" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="0" dy="2" stdDeviation="4" floodColor="#000000" floodOpacity="0.98" />
          </filter>
        </defs>

        {/* Dual-Tone Glowing Target Ring Drawing Around Crater */}
        <circle
          cx={ringCx}
          cy={ringCy}
          r={ringR}
          fill="none"
          stroke="url(#dualToneRing)"
          strokeWidth={6}
          strokeDasharray={ringPerim}
          strokeDashoffset={ringPerim * (1 - ringDraw)}
          transform={`rotate(-120 ${ringCx} ${ringCy})`}
          filter="url(#ringBloom)"
        />

        {/* Delicate Leader Line to Crater Name (matches Still 11 exact thin purple-white hairline!) */}
        <polyline
          points="1072,386 1018,322 860,322"
          fill="none"
          stroke="#B4B8FF"
          strokeWidth={2}
          opacity={ringDraw}
        />
        <text
          x={860}
          y={292}
          fill="#FFFFFF"
          stroke="#060A12"
          strokeWidth={5}
          paintOrder="stroke"
          fontFamily="'Barlow Condensed', sans-serif"
          fontWeight={700}
          fontSize={32}
          letterSpacing="0.06em"
        >
          SHACKLETON CRATER
        </text>
        <text
          x={860}
          y={328}
          fill="#DCE2FF"
          stroke="#060A12"
          strokeWidth={5}
          paintOrder="stroke"
          fontFamily="'Barlow Condensed', sans-serif"
          fontWeight={700}
          fontSize={26}
          letterSpacing="0.06em"
        >
          SHADOWED FLOOR
        </text>

        {/* Grazing Sun Disc & Delicate Horizontal Orange Light Rays Sweeping From Right */}
        <g opacity={rayProg}>
          <text
            x={1710}
            y={526}
            textAnchor="middle"
            fill="#FFA01C"
            fontFamily="'Barlow Condensed', sans-serif"
            fontWeight={700}
            fontSize={32}
            letterSpacing="0.06em"
            filter="url(#mapTextShadow)"
          >
            NEAR-CONSTANT SUNLIGHT
          </text>
          <circle cx={1814} cy={574} r={34} fill="#FF9814" opacity={0.28} />
          <circle cx={1814} cy={574} r={22} fill="#FFA218" />
          {[540, 560, 582, 602, 622].map((ry, i) => {
            const xEnd = 1768 - (245 + (i % 2) * 55) * rayProg;
            return <line key={ry} x1={1768} y1={ry} x2={xEnd} y2={ry} stroke="#FFA218" strokeWidth={2.5} opacity={0.92} />;
          })}
        </g>

        {/* Bare Highlighted Ridge Label + Subtle Surrounding Regional Crater Names */}
        <text x={1494} y={886} textAnchor="middle" fill={th.signalPrimary} fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36} letterSpacing="0.06em" filter="url(#mapTextShadow)">
          THE RIDGE
        </text>
        {[
          { n: 'HAWORTH', x: 416, y: 608 },
          { n: 'SHOEMAKER', x: 744, y: 862 },
          { n: 'FAUSTINI', x: 1038, y: 1026 },
          { n: 'AMUNDSEN', x: 1528, y: 1022 },
        ].map((c) => (
          <text
            key={c.n}
            x={c.x}
            y={c.y}
            textAnchor="middle"
            fill="#FFFFFF"
            stroke="#060A12"
            strokeWidth={5}
            paintOrder="stroke"
            fontFamily="'Barlow Condensed', sans-serif"
            fontWeight={700}
            fontSize={28}
            letterSpacing="0.06em"
          >
            {c.n}
          </text>
        ))}
      </svg>

      {/* BARE BOLD YELLOW TITLE TOP-LEFT */}
      <div
        style={{
          position: 'absolute',
          left: 86,
          top: 76,
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 70,
          lineHeight: 1.0,
          color: th.signalPrimary,
          letterSpacing: '0.01em',
          textShadow: '0 4px 18px rgba(0,0,0,0.85)',
        }}
      >
        THE LUNAR SOUTH POLE
      </div>

      {/* EXACT STILL 11 MINIMAL TOP-RIGHT POINT COUNTER CARD (2 REASONS / 01 CONTINUOUS SUNLIGHT) */}
      <div
        style={{
          position: 'absolute',
          right: 58,
          top: 58,
          width: 500,
          height: 118,
          backgroundColor: th.darkCardBg,
          borderRadius: 14,
          padding: '16px 26px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          boxShadow: '0 10px 28px rgba(0,0,0,0.55)',
        }}
      >
        <div style={{ textAlign: 'right', fontFamily: "'Oswald', sans-serif", fontWeight: 700, fontSize: 38, color: th.signalPrimary, lineHeight: 1.0 }}>
          2 REASONS
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
          <span style={{ fontFamily: "'Oswald', sans-serif", fontWeight: 700, fontSize: 30, color: '#FF8C14' }}>{reasonIndex}</span>
          <span style={{ fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 600, fontSize: 28, color: '#FFFFFF', letterSpacing: '0.06em' }}>
            {activeReason}
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const Step4A_2D04_Still: React.FC = () => <V2D04_TacticalSurfaceMap />;
