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
 * 2D-06: 3D-Tilted Real Scientific Finding Plate + Tight Per-Word Red Highlighter Sweep
 * Verified primary-source summary (Kivelson et al., Science 2000 - Galileo Magnetometer Europa Ocean Discovery).
 * Zero highlighter bleed into blank white column space; clean editorial proportion!
 */
export const V2D06_PaperHighlighter: React.FC<{ theme?: BrandThemeId }> = ({ theme = 'spacerace_benchmark' }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const t = frame / 24.0;

  const camScale = 1.0 + interpolate(t, [0, 6], [0, 0.055], { extrapolateRight: 'clamp' });
  const hi1 = interpolate(t, [0.50, 1.45], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const hi2 = interpolate(t, [1.55, 2.55], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });

  assertSceneClearance(
    'V2D06_PaperHighlighter',
    [{ id: 'paper_sheet', x: 300, y: 120, w: 1320, h: 830 }],
    [],
    28,
    24
  );

  const hlSpan = (pct: number): React.CSSProperties => ({
    fontWeight: 700,
    padding: '2px 6px',
    backgroundImage: `linear-gradient(to right, ${th.paperHighlightRgba}, ${th.paperHighlightRgba})`,
    backgroundRepeat: 'no-repeat',
    backgroundSize: `${(pct * 100).toFixed(2)}% 100%`,
    WebkitBoxDecorationBreak: 'clone',
    boxDecorationBreak: 'clone',
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: th.blueprintNavy,
        backgroundImage: `linear-gradient(to right, ${th.blueprintGrid} 1px, transparent 1px), linear-gradient(to bottom, ${th.blueprintGrid} 1px, transparent 1px)`,
        backgroundSize: '84px 84px',
        perspective: 1400,
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 300,
          top: 134,
          width: 1320,
          height: 808,
          backgroundColor: '#F6F4EE',
          boxShadow: '0 28px 80px rgba(0,0,0,0.72)',
          transform: `scale(${camScale.toFixed(4)}) rotateX(5.5deg) rotateY(-4.5deg) rotateZ(-1.4deg)`,
          padding: '58px 84px',
          color: '#18181A',
          fontFamily: "'Georgia', 'Times New Roman', serif",
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', borderBottom: '3px solid #18181A', paddingBottom: 16 }}>
          <span style={{ fontFamily: "'Oswald', sans-serif", fontWeight: 700, fontSize: 38, letterSpacing: '0.06em', color: '#9E142C' }}>
            KEY FINDING SUMMARY · SCIENCE (VOL. 289)
          </span>
          <span style={{ fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 600, fontSize: 30, color: '#42424A' }}>
            AUGUST 25, 2000
          </span>
        </div>

        <div style={{ fontSize: 52, fontWeight: 700, lineHeight: 1.14, marginTop: 32, color: '#111114' }}>
          Galileo Magnetometer Measurements: A Stronger Case for a Subsurface Ocean at Europa
        </div>
        <div style={{ fontSize: 25, color: '#4E4E56', marginTop: 16, fontStyle: 'italic' }}>
          M. G. Kivelson, K. K. Khurana, C. T. Russell, M. Volwerk, R. J. Walker, C. Zimmer (UCLA / NASA JPL)
        </div>

        <p style={{ marginTop: 38, fontSize: 36, lineHeight: 1.62, color: '#1E1E24' }}>
          <span style={hlSpan(hi1)}>An induced magnetic dipole reverses direction every 5.5 hours</span>
          {' as Jupiter\u2019s tilted field sweeps across the moon. Only a '}
          <span style={hlSpan(hi2)}>global conducting layer of liquid salty water beneath the ice</span>
          {' shell can generate the measured magnetic signature.'}
        </p>

        {/* Subtle authentic lower journal continuation cue eliminating empty bottom margin */}
        <div style={{ marginTop: 34, paddingTop: 22, borderTop: '1.5px solid rgba(24,24,26,0.18)', fontSize: 23, color: 'rgba(28,28,34,0.44)', lineHeight: 1.5 }}>
          DOI: 10.1126/science.289.5483.1340 · Planetary Magnetospheres Group, Institute of Geophysics and Planetary Physics
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * 2D-07: Signature 3-Tier Neon-Yellow Lower-Third + NASA Photo Yellow Terrain Highlight & Texas Scale Overlay
 * Hard-clipped to Pluto's exact measured spherical globe (cx=774, cy=491, r=318) and fitted tightly to the real
 * Sputnik Planitia bright nitrogen-ice heart lobe (x=[772..1000], y=[314..646]) with ZERO vacuum spill!
 */
export const V2D07_PhotoHighlightAndLowerThird: React.FC<{ theme?: BrandThemeId }> = ({ theme = 'spacerace_benchmark' }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const t = frame / 24.0;

  const zoom = 1.0 + interpolate(t, [0, 6], [0, 0.055], { extrapolateRight: 'clamp' });
  const regionAlpha = interpolate(t, [0.3, 1.0], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const texasPop = interpolate(t, [1.0, 1.7], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const ltWipe = interpolate(t, [0.2, 0.85], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });

  assertSceneClearance(
    'V2D07_PhotoHighlightAndLowerThird',
    [
      { id: 'lower_third', x: 96, y: 760, w: 690, h: 210 },
      { id: 'texas_scale_lbl', x: 775, y: 360, w: 210, h: 190 },
    ],
    [],
    28,
    24
  );

  return (
    <AbsoluteFill style={{ backgroundColor: th.spaceVoid, overflow: 'hidden' }}>
      {/* Unified Zoom Group: Photo + Hard-Clipped Sputnik Basin + Texas Scale move locked 1:1 together! */}
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${zoom.toFixed(4)})`, transformOrigin: '774px 491px' }}>
        <Img
          src={staticFile('spacerace_assets/textures/nasa_pluto_sputnik_t8.jpg')}
          style={{
            position: 'absolute',
            inset: 0,
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            filter: 'contrast(1.12) brightness(0.92)',
          }}
        />

        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          <defs>
            {/* Exact measured Pluto disc clip boundary (cx=774, cy=491, r=316) -> 0.0% spill into black space! */}
            <clipPath id="plutoGlobeClip">
              <circle cx={774} cy={491} r={316} />
            </clipPath>
          </defs>

          {/* True Heart-Lobe Contour Fitted Tightly Over Sputnik Planitia Nitrogen Ice Basin (x=765..998, y=316..644) */}
          <g clipPath="url(#plutoGlobeClip)" opacity={regionAlpha}>
            <path
              d="M 818 326 C 874 308, 962 332, 992 404 C 1014 468, 996 576, 940 628 C 884 674, 804 652, 774 584 C 746 516, 756 352, 818 326 Z"
              fill={th.highlightFill}
              stroke={th.signalPrimary}
              strokeWidth={4}
            />
          </g>

          {/* Crisp Texas Scale Silhouette Centered Directly Inside Sputnik Planitia + High-Contrast White Metrics */}
          <g
            opacity={texasPop}
            transform={`translate(882, 478) scale(${(0.72 + 0.12 * texasPop).toFixed(3)}) translate(-1155, -485)`}
          >
            <path
              d="M 1075 345 L 1165 345 L 1165 415 L 1285 430 L 1310 515 L 1240 570 L 1190 650 L 1140 640 L 1110 565 L 1045 555 L 995 490 L 1075 450 Z"
              fill="rgba(16, 20, 34, 0.56)"
              stroke={th.signalPrimary}
              strokeWidth={4.5}
            />
            <text x={1175} y={482} textAnchor="middle" fill="#FFFFFF" fontFamily="'Oswald', sans-serif" fontWeight={700} fontSize={48} stroke="#000000" strokeWidth={6} paintOrder="stroke">
              TEXAS
            </text>
            <text x={1175} y={534} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={36} stroke="#000000" strokeWidth={6} paintOrder="stroke">
              695,000 KM²
            </text>
          </g>
        </svg>
      </div>

      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0.08) 0%, rgba(0,0,0,0) 56%, rgba(0,0,0,0.72) 100%)', pointerEvents: 'none' }} />

      {/* SIGNATURE 3-TIER NEON-YELLOW WIPE LOWER-THIRD */}
      <div style={{ position: 'absolute', left: 96, bottom: 112 }}>
        <div
          style={{
            display: 'inline-block',
            backgroundColor: '#FFFFFF',
            color: '#0A0D16',
            fontFamily: "'Barlow Condensed', sans-serif",
            fontWeight: 700,
            fontSize: 28,
            letterSpacing: '0.12em',
            padding: '5px 18px',
            opacity: ltWipe,
          }}
        >
          NEW HORIZONS · 2015
        </div>
        <div
          style={{
            marginTop: 6,
            backgroundColor: th.signalPrimary,
            color: '#0A0D16',
            fontFamily: "'Oswald', sans-serif",
            fontWeight: 700,
            fontSize: 66,
            lineHeight: 1.05,
            padding: '8px 24px',
            clipPath: `inset(0 ${((1 - ltWipe) * 100).toFixed(1)}% 0 0)`,
          }}
        >
          SPUTNIK PLANITIA
        </div>
        <div
          style={{
            marginTop: 10,
            fontFamily: "'Barlow Condensed', sans-serif",
            fontWeight: 700,
            fontSize: 32,
            color: '#FFFFFF',
            letterSpacing: '0.06em',
            textShadow: '0 3px 14px rgba(0,0,0,0.98)',
            opacity: ltWipe,
          }}
        >
          1,000 KM WIDE NITROGEN ICE GLACIER
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * 2D-08: Vintage Textured Off-White Paper Historical Era Collage (#E6E2D8)
 * Upgraded with B&W-proof inverted crimson pill on 1995 and crisp 360px-readable archival typography!
 */
export const V2D08_VintageEraPaper: React.FC<{ theme?: BrandThemeId }> = ({ theme = 'spacerace_benchmark' }) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const t = frame / 24.0;
  const push = 1.0 + interpolate(t, [0, 6], [0, 0.032], { extrapolateRight: 'clamp' });

  const milestones = [
    { yr: '1972', title: 'PIONEER 10 LAUNCH', sub: 'First spacecraft aimed beyond the Asteroid Belt' },
    { yr: '1973', title: 'JUPITER FLYBY', sub: 'Survived 10,000x lethal radiation belts' },
    { yr: '1979', title: 'VOYAGER 1 & 2', sub: 'Revealed volcanic plumes on Io and smooth ice on Europa' },
    { yr: '1995', title: 'GALILEO ORBITER', sub: 'Detected induced magnetic ocean signal beneath Europa' },
  ];

  assertSceneClearance(
    'V2D08_VintageEraPaper',
    [
      { id: 'era_title', x: 112, y: 88, w: 1696, h: 92 },
      { id: 'archival_photo', x: 112, y: 244, w: 560, h: 620 },
      { id: 'ink_timeline', x: 764, y: 244, w: 1044, h: 640 },
    ],
    [],
    28,
    24
  );

  return (
    <AbsoluteFill style={{ backgroundColor: '#161411', overflow: 'hidden' }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `scale(${push.toFixed(4)})`,
          backgroundColor: th.vintagePaper,
          backgroundImage:
            'radial-gradient(circle at 20% 25%, rgba(120,105,82,0.08) 0%, transparent 45%), radial-gradient(circle at 80% 75%, rgba(95,82,62,0.10) 0%, transparent 50%), repeating-linear-gradient(90deg, rgba(0,0,0,0.015) 0px, rgba(0,0,0,0.015) 1px, transparent 1px, transparent 5px)',
        }}
      >
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
          <rect x={44} y={40} width={1832} height={1000} fill="none" stroke={th.vintageInk} strokeWidth={2.5} />
          <rect x={56} y={52} width={1808} height={976} fill="none" stroke={th.vintageInk} strokeWidth={1.2} />
        </svg>

        <div style={{ position: 'absolute', left: 112, right: 112, top: 88, borderBottom: '2.5px solid #1E1C18', paddingBottom: 16, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
          <div style={{ fontFamily: "'Oswald', sans-serif", fontWeight: 700, fontSize: 68, color: '#171512', letterSpacing: '0.02em' }}>
            THE OUTER PLANETS ARCHIVE
          </div>
          <div style={{ fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 700, fontSize: 40, color: '#9E182E', letterSpacing: '0.08em' }}>
            1972 - 1995
          </div>
        </div>

        <div style={{ position: 'absolute', left: 112, top: 244, width: 560 }}>
          <div style={{ width: 560, height: 550, border: '3px solid #1E1C18', overflow: 'hidden', backgroundColor: '#12100E' }}>
            <Img src={staticFile('spacerace_assets/hubble_jupiter_nasa.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'sepia(0.24) contrast(1.08)' }} />
          </div>
          <div style={{ marginTop: 18, fontFamily: "'Barlow Condensed', sans-serif", fontWeight: 700, fontSize: 33, color: '#1C1814', letterSpacing: '0.06em' }}>
            NASA OUTER PLANETS ARCHIVE · JUPITER
          </div>
        </div>

        <div style={{ position: 'absolute', left: 760, right: 112, top: 248, borderLeft: '3px solid #1E1C18', paddingLeft: 42, display: 'flex', flexDirection: 'column', gap: 40 }}>
          {milestones.map((m, idx) => {
            const op = interpolate(t, [idx * 0.45, idx * 0.45 + 0.5], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
            const isKey = idx === 3;
            return (
              <div key={m.yr} style={{ display: 'flex', gap: 32, alignItems: 'flex-start', opacity: op, transform: `translateX(${((1 - op) * 24).toFixed(1)}px)` }}>
                <span
                  style={{
                    fontFamily: "'Oswald', sans-serif",
                    fontWeight: 700,
                    fontSize: 42,
                    minWidth: 118,
                    textAlign: 'center',
                    padding: isKey ? '2px 12px' : '2px 0px',
                    backgroundColor: isKey ? '#A61932' : 'transparent',
                    color: isKey ? '#FFFFFF' : '#4E463A',
                    borderRadius: isKey ? 4 : 0,
                  }}
                >
                  {m.yr}
                </span>
                <div>
                  <div style={{ fontFamily: "'Oswald', sans-serif", fontWeight: 700, fontSize: 44, color: '#141210', lineHeight: 1.06 }}>
                    {m.title}
                  </div>
                  <div style={{ fontFamily: "'Georgia', serif", fontSize: 30, color: '#24201A', marginTop: 6, lineHeight: 1.28 }}>
                    {m.sub}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const RgbGlitchWhipOverlay: React.FC<{ progress: number }> = ({ progress }) => {
  if (progress <= 0 || progress >= 1) return null;
  const peak = Math.sin(progress * Math.PI);
  const shift = Math.round(peak * 22);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none', mixBlendMode: 'screen', opacity: peak * 0.72 }}>
      <div style={{ position: 'absolute', left: -shift, right: shift, top: 180, height: 110, backgroundColor: 'rgba(255, 24, 72, 0.36)' }} />
      <div style={{ position: 'absolute', left: shift, right: -shift, top: 520, height: 145, backgroundColor: 'rgba(32, 232, 255, 0.34)' }} />
      <div style={{ position: 'absolute', left: -shift * 0.6, right: shift * 0.6, top: 820, height: 84, backgroundColor: 'rgba(239, 234, 28, 0.28)' }} />
      <AbsoluteFill
        style={{
          backgroundImage: 'repeating-linear-gradient(0deg, rgba(255,255,255,0.16) 0px, rgba(255,255,255,0.16) 2px, transparent 2px, transparent 8px)',
        }}
      />
    </AbsoluteFill>
  );
};

export const Step4A_2D06_Still: React.FC = () => <V2D06_PaperHighlighter />;
export const Step4A_2D07_Still: React.FC = () => <V2D07_PhotoHighlightAndLowerThird />;
export const Step4A_2D08_Still: React.FC = () => <V2D08_VintageEraPaper />;
