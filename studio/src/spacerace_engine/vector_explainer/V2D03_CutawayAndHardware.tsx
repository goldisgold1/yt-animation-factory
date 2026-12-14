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

/**
 * 2D-03A: Deep-Navy Planetary Concentric Cutaway + Circular Icon Link + White-Framed Archival PiP
 * Matched 1:1 to @TheSpaceRaceYT Still 03 with crisp drafting grid, feathered thermal-painterly layers,
 * luminous value separation in B&W, and continuous gentle orbital motion!
 */
export const V2D03_CutawayPiP: React.FC<{ theme?: BrandThemeId }> = ({ theme = 'spacerace_benchmark' }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const t = frame / 24.0;

  const corePulse = 1.0 + 0.022 * Math.sin(t * 2.4);
  const thermalDrift = t * 5.0; // Continuous living orbital rotation of mottled texture!
  const pipZoom = 1.03 + interpolate(t, [0, 6], [0, 0.08], { extrapolateRight: 'clamp' });
  const iconReveal = interpolate(t, [0.45, 1.05], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const dashOffset = -(frame * 2.4);

  assertSceneClearance(
    'V2D03_CutawayPiP',
    [
      { id: 'pip_frame', x: 82, y: 88, w: 664, h: 408 },
      { id: 'temp_label', x: 862, y: 244, w: 230, h: 52 },
      { id: 'icon_pair', x: 1326, y: 226, w: 382, h: 146 },
      { id: 'antifreeze_lbl', x: 1316, y: 384, w: 400, h: 54 },
    ],
    [],
    12,
    18
  );

  const cx = 975;
  const cy = 835;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: th.blueprintNavy,
        backgroundImage: `linear-gradient(to right, ${th.blueprintGrid} 1.5px, transparent 1.5px), linear-gradient(to bottom, ${th.blueprintGrid} 1.5px, transparent 1.5px)`,
        backgroundSize: '96px 96px',
        backgroundPosition: '28px 20px',
        overflow: 'hidden',
      }}
    >
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at 52% 62%, rgba(4,18,38,0) 42%, rgba(2,8,18,0.46) 100%)',
          pointerEvents: 'none',
        }}
      />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          {/* Painterly watercolor thermal texture + feathered organic layer diffusion (zero flat bullseye rings!) */}
          <filter id="painterlyThermal" x="-15%" y="-15%" width="130%" height="130%">
            <feTurbulence type="fractalNoise" baseFrequency="0.015" numOctaves="5" seed="22" result="noise" />
            <feColorMatrix
              type="matrix"
              values="0.8 0 0 0 0.15  0 0.8 0 0 0.15  0 0 0.8 0 0.15  0 0 0 0.45 0.55"
              in="noise"
              result="mineral"
            />
            <feComposite in="mineral" in2="SourceGraphic" operator="in" result="clippedNoise" />
            <feBlend in="SourceGraphic" in2="clippedNoise" mode="multiply" result="mottled" />
            <feGaussianBlur in="mottled" stdDeviation="2.5" />
          </filter>

          <clipPath id="cutawayDiscClip">
            <circle cx={cx} cy={cy} r={496} />
          </clipPath>

          <filter id="softBandEdge" x="-15%" y="-15%" width="130%" height="130%">
            <feGaussianBlur stdDeviation="11" />
          </filter>

          <filter id="crustRimBloom" x="-18%" y="-18%" width="136%" height="136%">
            <feGaussianBlur stdDeviation="8" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>

          <filter id="redIconGlow" x="-30%" y="-30%" width="160%" height="160%">
            <feDropShadow dx="0" dy="0" stdDeviation="12" floodColor="#FF1A4B" floodOpacity="0.72" />
          </filter>

          <radialGradient id="cIce" cx="50%" cy="40%" r="60%">
            <stop offset="0%" stopColor="#35D6FF" />
            <stop offset="68%" stopColor="#0E9CEB" />
            <stop offset="100%" stopColor="#0564C8" />
          </radialGradient>
          <radialGradient id="cOcean" cx="50%" cy="45%" r="55%">
            <stop offset="0%" stopColor="#2864FA" />
            <stop offset="100%" stopColor="#1236B8" />
          </radialGradient>
          <radialGradient id="cMantle" cx="50%" cy="48%" r="55%">
            <stop offset="0%" stopColor="#FFB018" />
            <stop offset="68%" stopColor="#F5660A" />
            <stop offset="100%" stopColor="#C83404" />
          </radialGradient>
          <radialGradient id="cHotRim" cx="50%" cy="50%" r="52%">
            <stop offset="0%" stopColor="#FF92F6" />
            <stop offset="100%" stopColor="#E640CF" />
          </radialGradient>
          <radialGradient id="cCore" cx="46%" cy="44%" r="58%">
            <stop offset="0%" stopColor="#F22472" />
            <stop offset="72%" stopColor="#C40C52" />
            <stop offset="100%" stopColor="#8A063A" />
          </radialGradient>
        </defs>

        {/* CONCENTRIC FEATHERED PAINTERLY PLANETARY CUTAWAY */}
        <g transform={`translate(${cx}, ${cy}) scale(${corePulse.toFixed(4)}) rotate(${thermalDrift.toFixed(2)}) translate(${-cx}, ${-cy})`}>
          {/* Soft luminous icy crust aura (no hard flat white stroke!) */}
          <circle cx={cx} cy={cy} r={512} fill="#C8E4DC" opacity={0.78} filter="url(#crustRimBloom)" />
          <g clipPath="url(#cutawayDiscClip)">
            <g filter="url(#painterlyThermal)">
              <circle cx={cx} cy={cy} r={494} fill="url(#cIce)" />
              <circle cx={cx} cy={cy} r={424} fill="url(#cOcean)" filter="url(#softBandEdge)" />
              <circle cx={cx} cy={cy} r={348} fill="url(#cMantle)" filter="url(#softBandEdge)" />
              <circle cx={cx} cy={cy} r={258} fill="url(#cHotRim)" filter="url(#softBandEdge)" />
              <circle cx={cx} cy={cy} r={192} fill="url(#cCore)" filter="url(#softBandEdge)" />
            </g>
          </g>
        </g>

        {/* BARE WARM GOLD TEMPERATURE ABOVE CRUST WITH CLEAN CLEARANCE */}
        <text
          x={cx}
          y={292}
          textAnchor="middle"
          fill={th.signalPrimary}
          fontFamily="'Barlow Condensed', sans-serif"
          fontWeight={600}
          fontSize={54}
          letterSpacing="0.06em"
        >
          -160°C
        </text>

        {/* SIGNATURE CIRCULAR CRIMSON ICON LINK */}
        <g opacity={iconReveal} transform={`translate(0, ${(1 - iconReveal) * 18})`}>
          <line
            x1={1460}
            y1={296}
            x2={1576}
            y2={296}
            stroke={th.signalPrimary}
            strokeWidth={7}
            strokeDasharray="16 14"
            strokeDashoffset={dashOffset}
          />
          <circle cx={1394} cy={296} r={66} fill={th.dangerCrimson} filter="url(#redIconGlow)" />
          <g transform="translate(1394, 296)" stroke={th.signalPrimary} strokeWidth={5} strokeLinecap="round">
            {[0, 60, 120].map((deg) => (
              <g key={deg} transform={`rotate(${deg})`}>
                <line x1={0} y1={-38} x2={0} y2={38} />
                <polyline points="-10,-26 0,-18 10,-26" fill="none" />
                <polyline points="-10,26 0,18 10,26" fill="none" />
              </g>
            ))}
          </g>
          <circle cx={1642} cy={296} r={66} fill={th.dangerCrimson} filter="url(#redIconGlow)" />
          <text x={1642} y={313} textAnchor="middle" fill={th.signalPrimary} fontFamily="'Space Grotesk', sans-serif" fontWeight={500} fontSize={46}>
            NH<tspan fontSize={32} dy={6}>3</tspan>
          </text>
          <text x={1518} y={432} textAnchor="middle" fill={th.signalPrimary} fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={52} letterSpacing="0.14em">
            ANTIFREEZE
          </text>
        </g>
      </svg>

      {/* SIGNATURE WHITE-BORDERED ARCHIVAL PiP FRAME TOP-LEFT */}
      <div
        style={{
          position: 'absolute',
          left: 82,
          top: 88,
          width: 664,
          height: 408,
          border: '11px solid #FFFFFF',
          backgroundColor: '#0A0D14',
          overflow: 'hidden',
          boxShadow: '0 10px 34px rgba(0,0,0,0.65)',
        }}
      >
        <Img
          src={staticFile('spacerace_assets/nasa_galileo_europa_hires.jpg')}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${pipZoom.toFixed(4)})`,
            filter: 'contrast(1.12) saturate(0.88)',
          }}
        />
      </div>
    </AbsoluteFill>
  );
};

export const Step4A_2D03_Still: React.FC = () => <V2D03_CutawayPiP />;
