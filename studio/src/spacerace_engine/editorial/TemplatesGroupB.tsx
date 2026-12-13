import React from 'react';
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import {
  EDITORIAL_COLORS,
  FONTS,
  StarfieldSVG,
  VintagePaperCanvas,
} from './EditorialPrimitives';

/**
 * T6: 3D-Tilted Scientific Paper / Web Article Sweep with Animated Crimson Highlighter (#05, #08, #17)
 */
export const T6_PaperRedHighlightSweep: React.FC = () => {
  const frame = useCurrentFrame();
  const sweep = interpolate(frame, [10, 56], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const zoom = 1.0 + interpolate(frame, [0, 72], [0, 0.06], { extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: '#050B18', overflow: 'hidden' }}>
      {/* Blurred NASA surface backdrop */}
      <Img
        src={staticFile('spacerace_assets/textures/nasa_lroc_color_4k.jpg')}
        style={{
          position: 'absolute',
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          filter: 'blur(12px) brightness(0.32) contrast(1.1)',
          transform: 'scale(1.12)',
        }}
      />

      {/* 3D Perspective-Tilted Crisp Off-White Journal / NASA Publication Page */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          perspective: 1400,
        }}
      >
        <div
          style={{
            width: 1340,
            backgroundColor: '#F7F6F2',
            color: '#16181D',
            padding: '64px 78px 72px',
            boxShadow: '0 36px 96px rgba(0,0,0,0.78), 0 0 0 1px rgba(0,0,0,0.12)',
            transform: `scale(${zoom}) rotateX(10deg) rotateY(-6deg) rotateZ(-1.8deg)`,
            fontFamily: "'Georgia', serif",
          }}
        >
          {/* Journal masthead */}
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              borderBottom: '3px solid #16181D',
              paddingBottom: 14,
              marginBottom: 28,
              fontFamily: FONTS.mono,
              fontSize: 17,
              letterSpacing: '0.1em',
              color: '#4A5160',
            }}
          >
            <span>PNAS · PROCEEDINGS OF THE NATIONAL ACADEMY OF SCIENCES</span>
            <span>PUBLISHED: AUGUST 2018 · DOI: 10.1073/pnas.1802345115</span>
          </div>

          <div
            style={{
              fontFamily: FONTS.display,
              fontWeight: 700,
              fontSize: 54,
              lineHeight: 1.08,
              color: '#0E1117',
              marginBottom: 24,
              letterSpacing: '0.01em',
            }}
          >
            Direct Evidence of Surface Exposed Water Ice in the Lunar Polar Regions
          </div>

          <div
            style={{
              fontFamily: FONTS.sans,
              fontSize: 21,
              color: '#555E6E',
              marginBottom: 34,
            }}
          >
            Shuai Li, Paul G. Lucey et al. · Chandrayaan-1 M3 &amp; NASA Lunar Reconnaissance Orbiter (LRO) LOLA
          </div>

          {/* 2-Column Academic Body with Animated Crimson Highlighter Sweep */}
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 42, fontSize: 26, lineHeight: 1.62, color: '#242933' }}>
            <div>
              <p style={{ margin: '0 0 20px 0' }}>
                Because the Moon&apos;s rotational axis tilts by only 1.54 degrees, sunlight never reaches the deep interior floor of Shackleton Crater, keeping surface temperatures locked near 40 Kelvin.
              </p>
              <p style={{ margin: 0 }}>
                <span
                  style={{
                    backgroundColor: `rgba(217, 32, 68, ${0.28 * sweep})`,
                    borderBottom: `2.5px solid rgba(217, 32, 68, ${0.95 * sweep})`,
                    boxDecorationBreak: 'clone',
                    WebkitBoxDecorationBreak: 'clone',
                    padding: '3px 6px 0px',
                    fontWeight: 700,
                    color: '#0B0D12',
                  }}
                >
                  Combined laser reflectance and near-infrared spectra confirm exposed water-ice frost across up to 20% of the crater floor,
                </span>{' '}
                directly adjacent to elevated rim ridges bathed in near-continuous solar illumination.
              </p>
            </div>
            <div>
              <p style={{ margin: '0 0 20px 0' }}>
                This unique pairing of permanent darkness and perpetual daylight separates two mission-critical resources by less than 15 kilometers of traversable slope.
              </p>
              <div
                style={{
                  border: '1px solid #C8CDD6',
                  backgroundColor: '#ECEAE2',
                  padding: '18px 22px',
                  fontFamily: FONTS.mono,
                  fontSize: 18,
                  lineHeight: 1.55,
                  color: '#1E2430',
                }}
              >
                <strong>TABLE 1 · KEY TELEMETRY</strong>
                <br />
                Crater Diameter: 21.0 km
                <br />
                Crater Depth: 4.2 km (2.6 mi)
                <br />
                Floor Temp: -233°C (40 K)
                <br />
                Rim Sunlight: 86-92% Annual
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Bottom-Left Source Pill (darkened crimson + white border for high B&W contrast!) */}
      <div
        style={{
          position: 'absolute',
          left: 72,
          bottom: 52,
          backgroundColor: '#9E0E2E',
          border: '1.5px solid rgba(255,255,255,0.62)',
          color: '#FFFFFF',
          fontFamily: FONTS.mono,
          fontWeight: 700,
          fontSize: 19,
          letterSpacing: '0.1em',
          padding: '9px 18px',
        }}
      >
        PRIMARY SOURCE · LI ET AL. (2018) / PNAS &amp; NASA LRO
      </div>
    </AbsoluteFill>
  );
};

/**
 * T7: 5-Nation Moon Landing Track Record Scoreboard (Exact match to 1080p still 13!)
 */
export const T7_FiveNationScoreboard: React.FC = () => {
  type Token = { kind: 'fail' | 'pass' | 'plan'; name: string; year: string };
  const rows: {
    country: string;
    sub: string;
    flag: 'usa' | 'japan' | 'india' | 'russia' | 'china';
    active?: boolean;
    tokens: Token[];
  }[] = [
    {
      country: 'INTUITIVE MACHINES',
      sub: 'USA · COMMERCIAL',
      flag: 'usa',
      tokens: [
        { kind: 'pass', name: 'IM-1', year: '2024' },
        { kind: 'fail', name: 'IM-2', year: '2025' },
      ],
    },
    {
      country: 'JAPAN',
      sub: 'JAXA + ISPACE',
      flag: 'japan',
      tokens: [
        { kind: 'fail', name: 'OMOTENASHI', year: '2022' },
        { kind: 'fail', name: 'HAKUTO-R', year: '2023' },
        { kind: 'pass', name: 'SLIM', year: '2024' },
        { kind: 'fail', name: 'RESILIENCE', year: '2025' },
      ],
    },
    {
      country: 'INDIA',
      sub: 'ISRO',
      flag: 'india',
      tokens: [
        { kind: 'fail', name: 'VIKRAM', year: '2019' },
        { kind: 'pass', name: 'CHANDRAYAAN-3', year: '2023' },
      ],
    },
    {
      country: 'RUSSIA',
      sub: 'USSR / ROSCOSMOS',
      flag: 'russia',
      tokens: [
        { kind: 'pass', name: 'LUNA 9', year: '1966' },
        { kind: 'pass', name: 'LUNA 13', year: '1966' },
        { kind: 'pass', name: 'LUNA 16', year: '1970' },
        { kind: 'pass', name: 'LUNA 17', year: '1970' },
        { kind: 'pass', name: 'LUNA 20', year: '1972' },
        { kind: 'pass', name: 'LUNA 21', year: '1973' },
        { kind: 'pass', name: 'LUNA 24', year: '1976' },
        { kind: 'fail', name: 'LUNA 25', year: '2023' },
      ],
    },
    {
      country: 'CHINA',
      sub: 'CNSA',
      flag: 'china',
      active: true,
      tokens: [
        { kind: 'pass', name: "CHANG'E 3", year: '2013' },
        { kind: 'pass', name: "CHANG'E 4", year: '2019' },
        { kind: 'pass', name: "CHANG'E 5", year: '2020' },
        { kind: 'pass', name: "CHANG'E 6", year: '2024' },
        { kind: 'plan', name: "CHANG'E 7", year: '2026' },
        { kind: 'plan', name: "CHANG'E 8", year: '2028' },
        { kind: 'plan', name: "CHANG'E 9", year: 'TBD' },
      ],
    },
  ];

  const renderFlag = (f: string, dim: boolean) => (
    <svg
      width={94}
      height={60}
      viewBox="0 0 94 60"
      style={{
        opacity: dim ? 0.72 : 1,
        flexShrink: 0,
        borderRadius: 4,
        border: '1.5px solid rgba(255,255,255,0.34)',
        boxShadow: '0 4px 12px rgba(0,0,0,0.45)',
      }}
    >
      <defs>
        <linearGradient id={`flagSheen-${f}`} x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.18" />
          <stop offset="45%" stopColor="#FFFFFF" stopOpacity="0" />
          <stop offset="100%" stopColor="#000000" stopOpacity="0.22" />
        </linearGradient>
      </defs>
      {f === 'usa' && (
        <>
          <rect width={94} height={60} fill="#FFFFFF" />
          {[0, 2, 4, 6, 8, 10, 12].map((i) => (
            <rect key={i} y={i * 4.62} width={94} height={4.62} fill="#B22234" />
          ))}
          <rect width={40} height={32} fill="#3C3B6E" />
        </>
      )}
      {f === 'japan' && (
        <>
          <rect width={94} height={60} fill="#FFFFFF" />
          <circle cx={47} cy={30} r={17} fill="#BC002D" />
        </>
      )}
      {f === 'india' && (
        <>
          <rect width={94} height={20} fill="#FF9933" />
          <rect y={20} width={94} height={20} fill="#FFFFFF" />
          <rect y={40} width={94} height={20} fill="#138808" />
          <circle cx={47} cy={30} r={7} fill="none" stroke="#000080" strokeWidth={2} />
        </>
      )}
      {f === 'russia' && (
        <>
          <rect width={94} height={20} fill="#FFFFFF" />
          <rect y={20} width={94} height={20} fill="#0039A6" />
          <rect y={40} width={94} height={20} fill="#D52B1E" />
        </>
      )}
      {f === 'china' && (
        <>
          <rect width={94} height={60} fill="#DE2910" />
          <polygon points="18,10 21,19 30,19 23,24 26,33 18,28 10,33 13,24 6,19 15,19" fill="#FFDE00" />
        </>
      )}
      <rect width={94} height={60} fill={`url(#flagSheen-${f})`} />
    </svg>
  );

  return (
    <AbsoluteFill style={{ backgroundColor: '#030C20', overflow: 'hidden' }}>
      <StarfieldSVG opacity={0.28} />

      {/* Header + Legend */}
      <div
        style={{
          position: 'absolute',
          left: 88,
          right: 88,
          top: 66,
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
        }}
      >
        <div
          style={{
            fontFamily: FONTS.display,
            fontWeight: 700,
            fontSize: 66,
            color: EDITORIAL_COLORS.acidYellow,
            letterSpacing: '0.02em',
          }}
        >
          MOON LANDING TRACK RECORD
        </div>

        <div style={{ display: 'flex', gap: 36, alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <div style={{ width: 42, height: 42, borderRadius: 21, backgroundColor: '#A60B36', border: '2.5px solid rgba(255,255,255,0.85)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#FFF', fontFamily: FONTS.sans, fontWeight: 700, fontSize: 22 }}>
              ✕
            </div>
            <span style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 19, color: '#FFFFFF' }}>CRASHED / FAILED</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <div style={{ width: 42, height: 42, borderRadius: 21, backgroundColor: EDITORIAL_COLORS.limePass, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#050A14', fontFamily: FONTS.sans, fontWeight: 700, fontSize: 24 }}>
              ✓
            </div>
            <span style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 19, color: '#FFFFFF' }}>LANDED</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <div style={{ width: 42, height: 42, borderRadius: 21, border: `3px dashed ${EDITORIAL_COLORS.acidYellow}`, display: 'flex', alignItems: 'center', justifyContent: 'center', color: EDITORIAL_COLORS.acidYellow, fontFamily: FONTS.mono, fontWeight: 700, fontSize: 22 }}>
              ?
            </div>
            <span style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 19, color: '#FFFFFF' }}>PLANNED</span>
          </div>
        </div>
      </div>

      {/* 5 Horizontal Scoreboard Rows */}
      <div style={{ position: 'absolute', left: 88, right: 88, top: 204, display: 'flex', flexDirection: 'column' }}>
        {rows.map((r) => {
          const dim = !r.active;
          return (
            <div
              key={r.country}
              style={{
                height: 158,
                display: 'flex',
                alignItems: 'center',
                borderBottom: '1px solid rgba(140, 178, 228, 0.14)',
                position: 'relative',
              }}
            >
              {/* Flag + Country Column (B&W + 360px mobile high contrast!) */}
              <div style={{ width: 550, display: 'flex', alignItems: 'center', gap: 28 }}>
                {renderFlag(r.flag, dim)}
                <div>
                  <div
                    style={{
                      fontFamily: FONTS.display,
                      fontWeight: 700,
                      fontSize: 40,
                      color: dim ? 'rgba(220,234,255,0.68)' : '#FFFFFF',
                      lineHeight: 1.05,
                    }}
                  >
                    {r.country}
                  </div>
                  <div
                    style={{
                      fontFamily: FONTS.mono,
                      fontWeight: 700,
                      fontSize: 18,
                      color: dim ? 'rgba(205,222,248,0.64)' : 'rgba(235,244,255,0.88)',
                      letterSpacing: '0.09em',
                      marginTop: 4,
                    }}
                  >
                    {r.sub}
                  </div>
                </div>
              </div>

              {/* Mission Tokens */}
              <div style={{ display: 'flex', gap: 38, alignItems: 'center', position: 'relative' }}>
                {r.active && (
                  <div
                    style={{
                      position: 'absolute',
                      left: 560,
                      top: -42,
                      width: 382,
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                    }}
                  >
                    <span style={{ fontFamily: FONTS.display, fontWeight: 700, fontSize: 24, color: EDITORIAL_COLORS.acidYellow, letterSpacing: '0.05em' }}>
                      NEXT: THE SOUTH POLE
                    </span>
                    <div style={{ width: '100%', height: 10, borderTop: `3px solid ${EDITORIAL_COLORS.acidYellow}`, borderLeft: `3px solid ${EDITORIAL_COLORS.acidYellow}`, borderRight: `3px solid ${EDITORIAL_COLORS.acidYellow}`, marginTop: 4 }} />
                  </div>
                )}

                {r.tokens.map((tk) => (
                  <div
                    key={tk.name}
                    style={{
                      width: 102,
                      display: 'flex',
                      flexDirection: 'column',
                      alignItems: 'center',
                      opacity: dim ? 0.84 : 1,
                    }}
                  >
                    {tk.kind === 'fail' && (
                      <div style={{ width: 52, height: 52, borderRadius: 26, backgroundColor: '#A60B36', border: '2.5px solid rgba(255,255,255,0.88)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#FFFFFF', fontFamily: FONTS.sans, fontWeight: 700, fontSize: 24 }}>
                        ✕
                      </div>
                    )}
                    {tk.kind === 'pass' && (
                      <div style={{ width: 52, height: 52, borderRadius: 26, backgroundColor: EDITORIAL_COLORS.limePass, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#050A14', fontFamily: FONTS.sans, fontWeight: 700, fontSize: 26 }}>
                        ✓
                      </div>
                    )}
                    {tk.kind === 'plan' && (
                      <div style={{ width: 52, height: 52, borderRadius: 26, border: `3.5px dashed ${EDITORIAL_COLORS.acidYellow}`, display: 'flex', alignItems: 'center', justifyContent: 'center', color: EDITORIAL_COLORS.acidYellow, fontFamily: FONTS.mono, fontWeight: 700, fontSize: 24 }}>
                        ?
                      </div>
                    )}
                    <div style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 19, color: '#FFFFFF', marginTop: 10, whiteSpace: 'nowrap' }}>
                      {tk.name}
                    </div>
                    <div style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 17, color: '#DCEBFF' }}>
                      {tk.year}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/**
 * T8: Official NASA New Horizons Pluto (PIA19952) + Pixel-Measured Exact 1:1 Texas Scale Over Sputnik Planitia
 */
export const T8_NasaPhotoYellowMask: React.FC = () => {
  const frame = useCurrentFrame();
  const op = interpolate(frame, [0, 28], [0, 1], { extrapolateRight: 'clamp' });

  // Pixel-measured exact Pluto visible disk on nasa_pluto_sputnik_t8.jpg:
  // x = 448..1102 (exact diameter = 654 px = 2,377 km, center cx=775, cy=488)!
  // Exact 53.43% Texas width = 654 * (1270 / 2377) = 350.0 px!
  // Texas SVG path spans x=8..182 (174 units) -> scale = 350 / 174 = 2.0115 -> EXACT 350.0 px wide!
  return (
    <AbsoluteFill style={{ backgroundColor: '#000000', overflow: 'hidden' }}>
      <Img
        src={staticFile('spacerace_assets/textures/nasa_pluto_sputnik_t8.jpg')}
        style={{
          position: 'absolute',
          width: '100%',
          height: '100%',
          objectFit: 'cover',
        }}
      />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0, opacity: op }}>
        {/* Top-Left Pluto Disc Telemetry Title */}
        <text x={88} y={108} fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={64} letterSpacing="0.02em">
          PLUTO SCALE COMPARISON
        </text>
        <text x={88} y={146} fill="#DCEBFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={21} letterSpacing="0.08em">
          NASA NEW HORIZONS · PIA19952 · DIAMETER: 2,377 KM
        </text>

        {/* Exact Pixel-Aligned Pluto Diameter Caliper (x=448..1102 = EXACT 654 px disk diameter = 2,377 km!) */}
        <line x1={448} y1={888} x2={1102} y2={888} stroke="rgba(255,255,255,0.62)" strokeWidth={2.2} />
        <line x1={448} y1={874} x2={448} y2={902} stroke="#FFFFFF" strokeWidth={2.8} />
        <line x1={1102} y1={874} x2={1102} y2={902} stroke="#FFFFFF" strokeWidth={2.8} />
        <rect x={651} y={870} width={248} height={36} rx={4} fill="rgba(5,10,20,0.94)" stroke="rgba(255,255,255,0.42)" strokeWidth={1.4} />
        <text x={775} y={895} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={19}>
          PLUTO · 2,377 KM
        </text>

        {/* Distinct Electric-Cyan Dashed Basin Outline Hugging Real Sputnik Planitia (1,050 km - zero visual merge with yellow Texas!) */}
        <path
          d="M 738 386 C 818 352 940 374 988 456 C 1022 518 1018 626 958 692 C 898 756 802 746 754 676 C 708 606 672 414 738 386 Z"
          fill="#2AC7FF"
          fillOpacity={0.14}
          stroke="#040B18"
          strokeWidth={8}
        />
        <path
          d="M 738 386 C 818 352 940 374 988 456 C 1022 518 1018 626 958 692 C 898 756 802 746 754 676 C 708 606 672 414 738 386 Z"
          fill="none"
          stroke="#38D8FF"
          strokeWidth={4.2}
          strokeDasharray="13 8"
        />

        {/* Scientifically & Pixel-Measured Exact TEXAS (1,270 KM = EXACTLY 350.0 px wide = 53.4% of Pluto's 654 px diameter!) */}
        <g transform="translate(650, 326) scale(2.0115)">
          <path
            d="M 55 5 L 92 5 L 92 52 L 138 66 L 168 62 L 182 88 L 178 122 L 154 148 L 134 176 L 122 212 L 96 204 L 78 164 L 54 152 L 34 166 L 8 128 L 28 112 L 55 112 Z"
            fill={EDITORIAL_COLORS.acidYellow}
            fillOpacity={0.30}
            stroke="#040B18"
            strokeWidth={5.4}
          />
          <path
            d="M 55 5 L 92 5 L 92 52 L 138 66 L 168 62 L 182 88 L 178 122 L 154 148 L 134 176 L 122 212 L 96 204 L 78 164 L 54 152 L 34 166 L 8 128 L 28 112 L 55 112 Z"
            fill="none"
            stroke={EDITORIAL_COLORS.acidYellow}
            strokeWidth={2.8}
          />
          <rect x={26} y={90} width={140} height={54} rx={5} fill="rgba(5,12,24,0.94)" stroke="rgba(239,234,28,0.82)" strokeWidth={1.3} />
          <text x={96} y={116} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={24} letterSpacing="0.06em">
            TEXAS
          </text>
          <text x={96} y={136} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={13}>
            1,270 KM WIDE
          </text>
        </g>

        {/* Right-Bottom 1:1 Scale Caliper Bar: EXACTLY 350 px wide (x=28..378 -> 100.0% pixel-identical to Texas width & 53.4% of Pluto!) */}
        <g transform="translate(1224, 836)">
          <rect x={0} y={0} width={614} height={106} rx={8} fill="rgba(5,12,24,0.94)" stroke="rgba(255,255,255,0.40)" strokeWidth={1.6} />
          <line x1={28} y1={38} x2={378} y2={38} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={4.5} />
          <line x1={28} y1={24} x2={28} y2={52} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3.2} />
          <line x1={378} y1={24} x2={378} y2={52} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3.2} />
          <text x={398} y={46} fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.mono} fontWeight={700} fontSize={23}>
            1,270 KM (1:1)
          </text>
          <text x={28} y={84} fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={18}>
            EXACT 1:1 RATIO · TEXAS = 53.4% OF PLUTO DIAMETER
          </text>
        </g>

        {/* Cyan-Accented Callout Leader Pointing Directly Into Sputnik Planitia Nitrogen Ice Glacier */}
        <polyline points="942,438 1224,274 1838,274" fill="none" stroke="#38D8FF" strokeWidth={3.5} />
        <circle cx={942} cy={438} r={10} fill="#040B1A" stroke="#FFFFFF" strokeWidth={1.8} />
        <circle cx={942} cy={438} r={5.5} fill="#38D8FF" />
        <rect x={1224} y={194} width={614} height={144} rx={8} fill="rgba(5,12,24,0.94)" stroke="#38D8FF" strokeWidth={1.8} />
        <text x={1252} y={256} fill="#38D8FF" fontFamily={FONTS.display} fontWeight={700} fontSize={52} letterSpacing="0.02em">
          SPUTNIK PLANITIA
        </text>
        <text x={1252} y={308} fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={23}>
          1,050 KM · NITROGEN ICE GLACIER
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/**
 * T9: Dark Mission-Control Orbital Globe Telemetry HUD & 5-Node Scrub Bar (Exact match to #18 SpaceX 10:26 & #10 Venus)
 */
export const T9_LiveTelemetryHUD: React.FC = () => {
  const frame = useCurrentFrame();
  const alt = (412.4 - frame * 0.45).toFixed(1);
  const vel = Math.round(27540 - frame * 12);

  const nodes = ['LAUNCH', 'LEO COAST', 'ORBITAL CHECK', 'DEORBIT BURN', 'SPLASHDOWN'];

  return (
    <AbsoluteFill style={{ backgroundColor: '#05070C', overflow: 'hidden' }}>
      <StarfieldSVG opacity={0.5} />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <clipPath id="globeClip">
            <circle cx={960} cy={510} r={318} />
          </clipPath>
        </defs>

        {/* LAYER 1 (BEHIND EARTH): Dimmed back-hemisphere orbital arcs (true 3D planetary horizon occlusion!) */}
        {[-22, 24, 38].map((rot) => (
          <path
            key={`back-${rot}`}
            d="M 565 510 A 395 148 0 0 1 1355 510"
            transform={`rotate(${rot} 960 510)`}
            fill="none"
            stroke="rgba(180,210,250,0.22)"
            strokeWidth={1.6}
            strokeDasharray="5 7"
          />
        ))}
        {/* Back return half of active yellow Starship orbit passing BEHIND Earth! */}
        <path
          d="M 675 369 A 410 175 24 0 1 1246 635"
          fill="none"
          stroke={EDITORIAL_COLORS.acidYellow}
          strokeWidth={2.2}
          strokeDasharray="7 8"
          opacity={0.32}
        />

        {/* LAYER 2 (REAL NASA ORTHOGRAPHIC EARTH GLOBE): Speckle-free coastlines centered lat=-5, lon=-12! */}
        <image
          href={staticFile('spacerace_assets/textures/earth_hud_globe_t9.png')}
          x={642}
          y={192}
          width={636}
          height={636}
        />

        {/* Subtle B&W-safe lat/lon wireframe grid overlaid on real Earth globe */}
        <g clipPath="url(#globeClip)">
          {[-140, 0, 140].map((dy) => (
            <ellipse
              key={`lat${dy}`}
              cx={960}
              cy={510 + dy}
              rx={Math.sqrt(Math.max(1, 318 * 318 - dy * dy))}
              ry={34}
              fill="none"
              stroke="rgba(180,214,255,0.20)"
              strokeWidth={1.2}
            />
          ))}
          {[112, 224].map((rx) => (
            <ellipse
              key={`lon${rx}`}
              cx={960}
              cy={510}
              rx={rx}
              ry={318}
              fill="none"
              stroke="rgba(180,214,255,0.20)"
              strokeWidth={1.2}
            />
          ))}
        </g>

        {/* Crisp atmospheric limb rim so globe reads sharply in B&W */}
        <circle cx={960} cy={510} r={318} fill="none" stroke="rgba(195,226,255,0.76)" strokeWidth={3} />

        {/* LAYER 3 (IN FRONT OF EARTH): Front-hemisphere orbital arcs passing across visible ocean/continents */}
        {[-22, 38].map((rot) => (
          <path
            key={`front-${rot}`}
            d="M 565 510 A 395 148 0 0 0 1355 510"
            transform={`rotate(${rot} 960 510)`}
            fill="none"
            stroke="rgba(220,235,255,0.34)"
            strokeWidth={1.6}
            strokeDasharray="6 6"
          />
        ))}
        {/* Exact Geodesic Starship Flight Trajectory on Front Hemisphere: Starbase TX (675,369) -> South Atlantic (971,582) -> Cape South (1106,673) -> Indian Ocean (1213,664 -> 1246,635)! */}
        <path
          d="M 675 369 C 780 432 888 518 971 582 C 1038 634 1098 672 1152 674 C 1188 675 1218 666 1246 635"
          fill="none"
          stroke="rgba(239,234,28,0.28)"
          strokeWidth={10}
          strokeLinecap="round"
        />
        <path
          d="M 675 369 C 780 432 888 518 971 582 C 1038 634 1098 672 1152 674 C 1188 675 1218 666 1246 635"
          fill="none"
          stroke={EDITORIAL_COLORS.acidYellow}
          strokeWidth={3.8}
          strokeLinecap="round"
        />

        {/* Active spacecraft marker EXACTLY IN THE INDIAN OCEAN east of Madagascar (lat=-31S, lon=+56E -> 1213, 664)! */}
        <circle cx={1213} cy={664} r={24} fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.5} opacity={0.82} />
        <circle cx={1213} cy={664} r={8} fill={EDITORIAL_COLORS.acidYellow} />
        <polyline points="1213,664 1344,368 1686,368" fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.5} />
        <rect x={1346} y={302} width={346} height={92} rx={6} fill="rgba(6,12,24,0.94)" stroke="rgba(239,234,28,0.65)" strokeWidth={1.6} />
        <text x={1366} y={342} fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.mono} fontWeight={700} fontSize={24}>
          STARSHIP S38
        </text>
        <text x={1366} y={376} fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={18}>
          EASTWARD · INDIAN OCEAN ENTRY
        </text>

        {/* 100% Mathematically Projected Real-Earth Waypoints (Starbase TX 26N 97W -> South Atlantic 18S 10W -> Indian Ocean 24S 68E!) */}
        {[
          { l: 'STARBASE TX', x: 675, y: 369, bx: 454, by: 342, w: 178 },
          { l: 'SOUTH ATLANTIC', x: 971, y: 582, bx: 604, by: 642, w: 204 },
          { l: 'INDIAN OCEAN', x: 1246, y: 635, bx: 1326, by: 674, w: 196 },
        ].map((g) => (
          <g key={g.l}>
            <circle cx={g.x} cy={g.y} r={7} fill="#FFFFFF" stroke="#050914" strokeWidth={2} />
            <line x1={g.x} y1={g.y} x2={g.bx + (g.bx < g.x ? g.w : 0)} y2={g.by + 18} stroke="rgba(255,255,255,0.76)" strokeWidth={1.8} />
            <rect x={g.bx} y={g.by} width={g.w} height={36} rx={5} fill="rgba(5,10,20,0.94)" stroke="rgba(255,255,255,0.44)" strokeWidth={1.5} />
            <text x={g.bx + g.w / 2} y={g.by + 25} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={19}>
              {g.l}
            </text>
          </g>
        ))}

        {/* Bottom 5-Node Timeline Scrub Bar synced to Stage 4 (DEORBIT BURN -> matching INDIAN OCEAN ENTRY!) */}
        <line x1={220} y1={956} x2={1700} y2={956} stroke="rgba(255,255,255,0.34)" strokeWidth={3} />
        <line x1={220} y1={956} x2={1330} y2={956} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={4.5} />
        {nodes.map((n, i) => {
          const nx = 220 + i * 370;
          const active = i <= 3;
          return (
            <g key={n}>
              <circle cx={nx} cy={956} r={active ? 11 : 8} fill={active ? EDITORIAL_COLORS.acidYellow : '#2A3548'} stroke="#FFFFFF" strokeWidth={2.5} />
              <text x={nx} y={1004} textAnchor="middle" fill={active ? '#FFFFFF' : 'rgba(232,242,255,0.82)'} fontFamily={FONTS.mono} fontWeight={700} fontSize={21}>
                {n}
              </text>
            </g>
          );
        })}
      </svg>

      {/* Left Live Telemetry Column */}
      <div style={{ position: 'absolute', left: 78, top: 72, display: 'flex', flexDirection: 'column', gap: 22 }}>
        <div>
          <div style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 18, color: EDITORIAL_COLORS.acidYellow, letterSpacing: '0.14em' }}>MISSION ELAPSED TIME</div>
          <div style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 52, color: '#FFFFFF' }}>T+ 21:35:39</div>
        </div>
        {[
          { k: 'ALTITUDE', v: `${alt} KM` },
          { k: 'VELOCITY', v: `${vel.toLocaleString()} KM/H` },
          { k: 'CONTINGENCY OPTIONS', v: '5 ACTIVE' },
        ].map((row) => (
          <div key={row.k} style={{ borderLeft: '3px solid rgba(255,255,255,0.45)', paddingLeft: 16 }}>
            <div style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 17, color: 'rgba(222,236,255,0.78)', letterSpacing: '0.12em' }}>{row.k}</div>
            <div style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 32, color: '#FFFFFF' }}>{row.v}</div>
          </div>
        ))}
      </div>

      {/* Top-Right Wireframe Vehicle Status Box */}
      <div
        style={{
          position: 'absolute',
          right: 78,
          top: 72,
          width: 318,
          border: '1.5px solid rgba(255,255,255,0.38)',
          backgroundColor: 'rgba(10,16,28,0.88)',
          padding: '20px 24px',
          fontFamily: FONTS.mono,
        }}
      >
        <div style={{ fontSize: 16, fontWeight: 700, color: EDITORIAL_COLORS.acidYellow, letterSpacing: '0.12em', marginBottom: 8 }}>VEHICLE TELEMETRY</div>
        <div style={{ fontSize: 25, color: '#FFFFFF', fontWeight: 700 }}>NOMINAL · 6 / 6</div>
        <div style={{ fontSize: 18, color: '#DCEBFF', fontWeight: 700, marginTop: 8 }}>THERMAL SHIELD: LOCKED</div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * T10: Vintage Speckled Archival Paper Editorial Grid (Exact match to #17 New Planet 07:03 "THE 23 PLANETS OF 1851"!)
 */
export const T10_VintagePaperHistorical: React.FC = () => {
  const bodies: { name: string; year: string; planet: boolean; seal?: boolean }[] = [
    { name: 'MERCURY', year: 'ANCIENT', planet: true },
    { name: 'VENUS', year: 'ANCIENT', planet: true },
    { name: 'EARTH', year: 'ANCIENT', planet: true },
    { name: 'MARS', year: 'ANCIENT', planet: true },
    { name: 'CERES', year: '1801', planet: false },
    { name: 'PALLAS', year: '1802', planet: false },
    { name: 'JUNO', year: '1804', planet: false },
    { name: 'VESTA', year: '1807', planet: false },
    { name: 'ASTRAEA', year: '1845', planet: false },
    { name: 'HEBE', year: '1847', planet: false },
    { name: 'IRIS', year: '1847', planet: false },
    { name: 'FLORA', year: '1847', planet: false },
    { name: 'METIS', year: '1848', planet: false },
    { name: 'HYGIEA', year: '1849', planet: false },
    { name: 'PARTHENOPE', year: '1850', planet: false },
    { name: 'VICTORIA', year: '1850', planet: false },
    { name: 'EGERIA', year: '1850', planet: false },
    { name: 'IRENE', year: '1851', planet: false },
    { name: 'EUNOMIA', year: '1851', planet: false },
    { name: 'JUPITER', year: 'ANCIENT', planet: true },
    { name: 'SATURN', year: 'ANCIENT', planet: true },
    { name: 'URANUS', year: '1781', planet: true },
    { name: 'NEPTUNE', year: '1846', planet: true },
    { name: '1851 ARCHIVE', year: '8 + 15 = 23', planet: true, seal: true },
  ];

  return (
    <VintagePaperCanvas>
      {/* Header */}
      <div style={{ position: 'absolute', left: 108, right: 108, top: 88, textAlign: 'center' }}>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 20,
            letterSpacing: '0.22em',
            color: '#4E473D',
            marginBottom: 8,
          }}
        >
          THE EARLY DAYS OF ASTRONOMY · 1781-1851
        </div>
        <div
          style={{
            fontFamily: FONTS.display,
            fontWeight: 700,
            fontSize: 74,
            color: EDITORIAL_COLORS.paperInk,
            letterSpacing: '0.03em',
          }}
        >
          THE 23 PLANETS OF 1851
        </div>
      </div>

      {/* 6 x 4 Archival Ink Catalog Grid */}
      <div
        style={{
          position: 'absolute',
          left: 112,
          right: 112,
          top: 256,
          display: 'grid',
          gridTemplateColumns: 'repeat(6, 1fr)',
          gap: 18,
        }}
      >
        {bodies.map((b) => (
          <div
            key={b.name}
            style={{
              height: 132,
              backgroundColor: b.seal ? 'transparent' : b.planet ? '#181816' : '#F4F1E9',
              border: b.seal ? '2px dashed #4A443B' : b.planet ? '3px solid #181816' : '2px solid #8A2438',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              position: 'relative',
              overflow: 'hidden',
            }}
          >
            {/* Subtle watermark red X BEHIND dark archival ink text + crisp top-right crimson X badge (100% B&W legible!) */}
            {!b.planet && !b.seal && (
              <>
                <svg width="100%" height="100%" style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
                  <line x1="8%" y1="14%" x2="92%" y2="86%" stroke="#C82040" strokeWidth={3} opacity={0.26} />
                  <line x1="92%" y1="14%" x2="8%" y2="86%" stroke="#C82040" strokeWidth={3} opacity={0.26} />
                </svg>
                <div
                  style={{
                    position: 'absolute',
                    top: 6,
                    right: 6,
                    width: 24,
                    height: 24,
                    backgroundColor: '#B81D38',
                    color: '#FFFFFF',
                    fontFamily: FONTS.sans,
                    fontWeight: 700,
                    fontSize: 15,
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                  }}
                >
                  ✕
                </div>
              </>
            )}
            <div
              style={{
                position: 'relative',
                zIndex: 1,
                fontFamily: FONTS.display,
                fontWeight: 700,
                fontSize: b.seal ? 24 : 31,
                color: b.seal ? '#2B261F' : b.planet ? '#F7F4EC' : '#181512',
                letterSpacing: '0.03em',
              }}
            >
              {b.name}
            </div>
            <div
              style={{
                position: 'relative',
                zIndex: 1,
                fontFamily: FONTS.mono,
                fontSize: 19,
                color: b.seal ? '#9E0E2E' : b.planet ? '#FFF052' : '#1E1A16',
                fontWeight: 700,
                marginTop: 5,
              }}
            >
              {b.year}
            </div>
          </div>
        ))}
      </div>

      {/* Bottom Summary Stamps */}
      <div
        style={{
          position: 'absolute',
          left: 112,
          right: 112,
          bottom: 84,
          display: 'flex',
          justifyContent: 'center',
          gap: 54,
        }}
      >
        <div
          style={{
            border: '3px solid #B81D38',
            color: '#B81D38',
            fontFamily: FONTS.display,
            fontWeight: 700,
            fontSize: 38,
            padding: '10px 30px',
            letterSpacing: '0.04em',
          }}
        >
          15 = RECLASSIFIED AS ASTEROIDS
        </div>
        <div
          style={{
            backgroundColor: '#181816',
            color: '#F7F4EC',
            fontFamily: FONTS.display,
            fontWeight: 700,
            fontSize: 38,
            padding: '10px 30px',
            letterSpacing: '0.04em',
          }}
        >
          8 = THE MAJOR PLANETS
        </div>
      </div>
    </VintagePaperCanvas>
  );
};
