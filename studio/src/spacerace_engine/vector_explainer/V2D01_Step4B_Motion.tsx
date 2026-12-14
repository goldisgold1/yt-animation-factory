import React from 'react';
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import '@fontsource/oswald/700.css';
import '@fontsource/barlow-condensed/500.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/space-grotesk/500.css';
import '@fontsource/space-grotesk/600.css';

// Word-clock synced timing table (populated from Whisper words.json on the live 30s VO!)
export interface Step4BTiming {
  revealStartS: number;      // "Look at their orbital speeds"
  mercuryStartS: number;     // "Mercury ... forty-seven"
  earthStartS: number;       // "Earth ... thirty"
  erisRimStartS: number;     // "Eris crawls ... three point four"
  pullbackStartS: number;    // "That is barely a tenth..." (fade out numbers + camera zoom out)
  cutToTopDownS: number;     // "However, Eris does not stay..." (ONE clean cut!)
  orbitDrawStartS: number;   // "It follows a wildly stretched oval orbit..."
}

export const DEFAULT_2D01_TIMING: Step4BTiming = {
  revealStartS: 6.00,
  mercuryStartS: 8.82,
  earthStartS: 11.54,
  erisRimStartS: 14.50,
  pullbackStartS: 16.48,
  cutToTopDownS: 18.64,
  orbitDrawStartS: 22.58,
};

interface PlanetSpec {
  id: string;
  cx: number;
  cy: number;
  r: number;
  value: string;
  valDy: number;
  layer: 'back' | 'front';
  driftAmp: number;
  driftPhase: number;
}

const PLANETS: PlanetSpec[] = [
  { id: 'uranus', cx: 248, cy: 632, r: 47, value: '6.8', valDy: 78, layer: 'back', driftAmp: 4, driftPhase: 0.2 },
  { id: 'jupiter', cx: 534, cy: 544, r: 85, value: '13.1', valDy: 120, layer: 'back', driftAmp: 6, driftPhase: 1.1 },
  { id: 'saturn', cx: 1204, cy: 482, r: 68, value: '9.7', valDy: 124, layer: 'back', driftAmp: 5, driftPhase: 2.0 },
  { id: 'neptune', cx: 1354, cy: 514, r: 35, value: '5.4', valDy: 66, layer: 'back', driftAmp: 4, driftPhase: 3.1 },
  { id: 'mercury', cx: 804, cy: 738, r: 22, value: '47.4', valDy: 58, layer: 'front', driftAmp: 10, driftPhase: 0.7 },
  { id: 'venus', cx: 1106, cy: 808, r: 39, value: '35.0', valDy: 60, layer: 'front', driftAmp: 8, driftPhase: 1.9 },
  { id: 'earth', cx: 1236, cy: 826, r: 45, value: '29.8', valDy: 64, layer: 'front', driftAmp: 7, driftPhase: 2.6 },
  { id: 'mars', cx: 1498, cy: 756, r: 19, value: '24.1', valDy: 48, layer: 'front', driftAmp: 6, driftPhase: 3.8 },
];

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

const renderBody = (p: PlanetSpec, x: number, y: number) => {
  switch (p.id) {
    case 'uranus':
      return (
        <g key={p.id}>
          <circle cx={x} cy={y} r={p.r + 18} fill="url(#mGlowUranus)" />
          <circle cx={x} cy={y} r={p.r} fill="#8CEAEF" />
        </g>
      );
    case 'jupiter':
      return (
        <g key={p.id}>
          <circle cx={x} cy={y} r={p.r + 30} fill="url(#mGlowJupiter)" />
          <circle cx={x} cy={y} r={p.r} fill="#FBDF8E" />
        </g>
      );
    case 'saturn':
      return (
        <g key={p.id}>
          <circle cx={x} cy={y} r={p.r + 42} fill="url(#mGlowSaturn)" />
          <circle cx={x} cy={y} r={p.r + 22} fill="#7C3014" opacity={0.88} />
          <circle cx={x} cy={y} r={p.r + 28} fill="none" stroke="#F8F0D4" strokeWidth={8.5} opacity={0.96} filter="url(#mSoftRing)" />
          <circle cx={x} cy={y} r={p.r} fill="#F9EEB8" />
        </g>
      );
    case 'neptune':
      return (
        <g key={p.id}>
          <circle cx={x} cy={y} r={p.r + 18} fill="url(#mGlowNeptune)" />
          <circle cx={x} cy={y} r={p.r} fill="#3642A8" />
        </g>
      );
    case 'mercury':
      return (
        <g key={p.id}>
          <circle cx={x} cy={y} r={p.r + 6} fill="rgba(198,205,212,0.22)" />
          <circle cx={x} cy={y} r={p.r} fill="#BFC4CA" />
        </g>
      );
    case 'venus':
      return (
        <g key={p.id}>
          <circle cx={x} cy={y} r={p.r + 12} fill="url(#mGlowVenus)" />
          <circle cx={x} cy={y} r={p.r} fill="#F4C916" stroke="#EA6416" strokeWidth={2.6} />
        </g>
      );
    case 'earth':
      return (
        <g key={p.id}>
          <circle cx={x} cy={y} r={p.r + 15} fill="url(#mGlowEarth)" />
          <clipPath id="mEarthClip">
            <circle cx={x} cy={y} r={p.r} />
          </clipPath>
          <circle cx={x} cy={y} r={p.r} fill="url(#mFillEarth)" />
          <g clipPath="url(#mEarthClip)" filter="url(#mSoftLand)" opacity={0.92}>
            <path
              d={`M ${x - 38} ${y - 20} C ${x - 18} ${y - 36}, ${x - 2} ${y - 24}, ${x - 8} ${y - 6} C ${x - 15} ${y + 6}, ${x - 30} ${y + 8}, ${x - 40} ${y - 4} Z`}
              fill="#72E69E"
            />
            <path
              d={`M ${x - 18} ${y + 10} C ${x - 6} ${y + 6}, ${x + 2} ${y + 18}, ${x - 6} ${y + 36} C ${x - 16} ${y + 42}, ${x - 28} ${y + 26}, ${x - 18} ${y + 10} Z`}
              fill="#62D490"
            />
            <path
              d={`M ${x + 12} ${y - 28} C ${x + 34} ${y - 34}, ${x + 48} ${y - 8}, ${x + 38} ${y + 14} C ${x + 22} ${y + 22}, ${x + 8} ${y + 4}, ${x + 10} ${y - 10} Z`}
              fill="#7EEAA6"
            />
            <ellipse cx={x + 4} cy={y - 38} rx={22} ry={8} fill="#E6FBFF" opacity={0.72} />
          </g>
          <circle cx={x} cy={y} r={p.r} fill="none" stroke="rgba(165,240,255,0.48)" strokeWidth={2} />
        </g>
      );
    case 'mars':
    default:
      return (
        <g key={p.id}>
          <circle cx={x} cy={y} r={p.r + 10} fill="url(#mGlowMars)" />
          <circle cx={x} cy={y} r={p.r} fill="#F25B16" />
        </g>
      );
  }
};

// =========================================================================
// SHOT 1 (0.0s -> cutToTopDownS): Continuous Isometric Orbital Vector Scene
// =========================================================================
const Shot1_IsometricOrbital: React.FC<{ t: number; timing: Step4BTiming }> = ({ t, timing }) => {
  const { revealStartS, mercuryStartS, earthStartS, erisRimStartS, pullbackStartS, cutToTopDownS } = timing;

  // Smooth continuous virtual 2D camera choreography (ZERO static frames, ZERO hard cuts!)
  // Phase A (0 -> revealStart): slightly zoomed right-leaning view framing Sun + Kuiper + Eris
  // Phase B (revealStart -> erisRimStart): smooth silky pan across inner Solar System (bringing Uranus + Mercury + Earth center stage)
  // Phase C (erisRimStart -> pullbackStart): subtle pan right toward glowing Eris on the outer rim
  // Phase D (pullbackStart -> cutToTopDownS): wide cinematic pull-back (1.12 -> 0.78) revealing the ENTIRE sweeping oval belt!
  const pbEnd = Math.max(pullbackStartS + 0.5, cutToTopDownS - 0.35);
  const camZoom = interpolate(
    t,
    [0, revealStartS, erisRimStartS, pullbackStartS, pbEnd, cutToTopDownS],
    [1.14, 1.12, 1.07, 1.06, 0.80, 0.78],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) }
  );

  const camPanX = interpolate(
    t,
    [0, revealStartS, mercuryStartS + 1.5, erisRimStartS, pullbackStartS, pbEnd, cutToTopDownS],
    [-68, -42, 62, 18, -58, 0, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) }
  );

  const camPanY = interpolate(
    t,
    [0, pullbackStartS, pbEnd, cutToTopDownS],
    [12, 6, -34, -38],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) }
  );

  // Title & numbers reveal + clean fade-out right before zoom-out pullback (exact @TheSpaceRaceYT Slice B choreography!)
  const titleIn = interpolate(t, [revealStartS, revealStartS + 0.42], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const titleOut = interpolate(t, [pullbackStartS - 0.1, pullbackStartS + 0.45], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const titleAlpha = titleIn * titleOut;
  const titleShiftY = (1 - titleIn) * -18;

  const valuesIn = interpolate(t, [revealStartS + 0.2, revealStartS + 0.65], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const valuesAlpha = valuesIn * titleOut;

  // Word-synced purple active wipe progress (0..1 left-to-right sweep!)
  const mercWipe = interpolate(t, [mercuryStartS, mercuryStartS + 0.35], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const earthWipe = interpolate(t, [earthStartS, earthStartS + 0.35], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const erisWipe = interpolate(t, [erisRimStartS, erisRimStartS + 0.35], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });

  const sunPulse = 1.0 + 0.018 * Math.sin(t * 2.1);
  const sunX = 986;
  const sunY = 746;

  // Eris glowing icy point on outer right Kuiper Belt rim (matches Pluto's glowing dot on right rim of Slice B!)
  const erisX = 1692;
  const erisY = 592;
  const erisGlowPulse = 0.88 + 0.12 * Math.sin(t * 3.2);

  const posOf = (p: PlanetSpec) => ({
    x: p.cx + Math.sin(t * 0.45 + p.driftPhase) * p.driftAmp,
    y: p.cy + Math.cos(t * 0.38 + p.driftPhase) * (p.driftAmp * 0.32),
  });

  const wipeFor = (id: string) => {
    if (id === 'mercury') return mercWipe;
    if (id === 'earth') return earthWipe;
    return 0;
  };

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000', overflow: 'hidden' }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `translate(${camPanX.toFixed(2)}px, ${camPanY.toFixed(2)}px) scale(${camZoom.toFixed(4)})`,
          transformOrigin: '50% 62%',
        }}
      >
        {/* LAYER 1: Wide Golden Solar Corona */}
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          <defs>
            <radialGradient id="mSolarCorona" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#FFFDE4" stopOpacity="1" />
              <stop offset="20%" stopColor="#FFE824" stopOpacity="0.98" />
              <stop offset="35%" stopColor="#D6B006" stopOpacity="0.82" />
              <stop offset="52%" stopColor="#8E680A" stopOpacity="0.48" />
              <stop offset="70%" stopColor="#462F06" stopOpacity="0.24" />
              <stop offset="86%" stopColor="#1A1104" stopOpacity="0.10" />
              <stop offset="100%" stopColor="#000000" stopOpacity="0" />
            </radialGradient>
            <radialGradient id="mGlowUranus" cx="50%" cy="50%" r="50%">
              <stop offset="55%" stopColor="#88EAEF" stopOpacity="0.48" />
              <stop offset="100%" stopColor="#88EAEF" stopOpacity="0" />
            </radialGradient>
            <radialGradient id="mGlowJupiter" cx="50%" cy="50%" r="50%">
              <stop offset="68%" stopColor="#C8281C" stopOpacity="0.72" />
              <stop offset="84%" stopColor="#8E1614" stopOpacity="0.34" />
              <stop offset="100%" stopColor="#000000" stopOpacity="0" />
            </radialGradient>
            <radialGradient id="mGlowSaturn" cx="50%" cy="50%" r="50%">
              <stop offset="70%" stopColor="#FFF0B8" stopOpacity="0.44" />
              <stop offset="100%" stopColor="#FFF0B8" stopOpacity="0" />
            </radialGradient>
            <radialGradient id="mGlowNeptune" cx="50%" cy="50%" r="50%">
              <stop offset="56%" stopColor="#4A5EE0" stopOpacity="0.48" />
              <stop offset="100%" stopColor="#4A5EE0" stopOpacity="0" />
            </radialGradient>
            <radialGradient id="mGlowVenus" cx="50%" cy="50%" r="50%">
              <stop offset="64%" stopColor="#F57418" stopOpacity="0.58" />
              <stop offset="100%" stopColor="#F57418" stopOpacity="0" />
            </radialGradient>
            <radialGradient id="mFillEarth" cx="42%" cy="38%" r="62%">
              <stop offset="0%" stopColor="#72B8EA" />
              <stop offset="72%" stopColor="#5696CE" />
              <stop offset="100%" stopColor="#3E7AB4" />
            </radialGradient>
            <radialGradient id="mGlowEarth" cx="50%" cy="50%" r="50%">
              <stop offset="62%" stopColor="#7AE6FF" stopOpacity="0.46" />
              <stop offset="100%" stopColor="#7AE6FF" stopOpacity="0" />
            </radialGradient>
            <radialGradient id="mGlowMars" cx="50%" cy="50%" r="50%">
              <stop offset="56%" stopColor="#F25A14" stopOpacity="0.52" />
              <stop offset="100%" stopColor="#F25A14" stopOpacity="0" />
            </radialGradient>
            <radialGradient id="mGlowEris" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#FFFFFF" stopOpacity="1" />
              <stop offset="28%" stopColor="#DCEEFF" stopOpacity="0.88" />
              <stop offset="62%" stopColor="#8CC6FF" stopOpacity="0.32" />
              <stop offset="100%" stopColor="#000000" stopOpacity="0" />
            </radialGradient>
            <filter id="mSoftLand" x="-15%" y="-15%" width="130%" height="130%">
              <feGaussianBlur stdDeviation="1.4" />
            </filter>
            <filter id="mSoftRing" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="0" stdDeviation="3.5" floodColor="#FFF5D0" floodOpacity="0.55" />
            </filter>
            <filter id="mYellowGlow" x="-25%" y="-25%" width="150%" height="150%">
              <feDropShadow dx="0" dy="1.8" stdDeviation="3.4" floodColor="#140E00" floodOpacity="0.92" />
              <feDropShadow dx="0" dy="0" stdDeviation="2.0" floodColor="#2A1D00" floodOpacity="0.65" />
            </filter>
          </defs>

          <ellipse cx={sunX} cy={sunY - 36} rx={840 * sunPulse} ry={630 * sunPulse} fill="url(#mSolarCorona)" />
        </svg>

        {/* LAYER 2: Unclipped Wide Back Sweeping Rocky Kuiper Belt (full closed oval on zoom-out!) */}
        <Img
          src={staticFile('spacerace_assets/vector_2d01/kuiper_ring_back_wide_2880.png')}
          style={{ position: 'absolute', left: -480, top: -180, width: 2880, height: 1440 }}
        />

        {/* LAYER 3: Back Planets + White Sun Core + Front Planets + Glowing Eris on Right Rim */}
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          {PLANETS.filter((p) => p.layer === 'back').map((p) => {
            const { x, y } = posOf(p);
            return renderBody(p, x, y);
          })}

          <circle cx={sunX} cy={sunY} r={146 * sunPulse} fill="rgba(255,248,165,0.42)" />
          <circle cx={sunX} cy={sunY} r={136} fill="#F9FCFF" />

          {PLANETS.filter((p) => p.layer === 'front').map((p) => {
            const { x, y } = posOf(p);
            return renderBody(p, x, y);
          })}

          {/* Radiant Icy Dwarf Planet Eris on the Outer Kuiper Rim */}
          <circle cx={erisX} cy={erisY} r={34 * erisGlowPulse} fill="url(#mGlowEris)" />
          <circle cx={erisX} cy={erisY} r={7.5} fill="#FFFFFF" />
        </svg>

        {/* LAYER 4: Unclipped Wide Foreground Sunlit Rocky Kuiper Belt */}
        <Img
          src={staticFile('spacerace_assets/vector_2d01/kuiper_ring_front_wide_2880.png')}
          style={{ position: 'absolute', left: -480, top: -180, width: 2880, height: 1440 }}
        />

        {/* LAYER 5: Bare Floating Data Values + Word-Synced Purple Wipes + Belt & Eris Labels */}
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          {PLANETS.map((p) => {
            const { x, y } = posOf(p);
            const vy = y + p.valDy;
            const hp = clamp01(wipeFor(p.id));
            const pillW = Math.max(78, p.value.length * 22 + 18);
            return (
              <g key={`${p.id}-v`} opacity={valuesAlpha}>
                {hp > 0.01 && <rect x={x - pillW / 2} y={vy - 38} width={pillW * hp} height={52} fill="#621EC0" />}
                <text
                  x={x}
                  y={vy}
                  textAnchor="middle"
                  fill="#F4F236"
                  fontFamily="'Barlow Condensed', sans-serif"
                  fontWeight={500}
                  fontSize={44}
                  letterSpacing="0.02em"
                  filter="url(#mYellowGlow)"
                >
                  {p.value}
                </text>
              </g>
            );
          })}

          {/* Eris Bare Name Above Rim + Word-Synced 3.4 Value Below Rim */}
          <text
            x={erisX}
            y={erisY - 58}
            textAnchor="middle"
            fill="#F4F236"
            fontFamily="'Barlow Condensed', sans-serif"
            fontWeight={600}
            fontSize={36}
            letterSpacing="0.06em"
            filter="url(#mYellowGlow)"
          >
            ERIS
          </text>
          <g opacity={valuesAlpha}>
            {erisWipe > 0.01 && <rect x={erisX - 42} y={erisY + 12} width={84 * erisWipe} height={50} fill="#621EC0" />}
            <text
              x={erisX}
              y={erisY + 49}
              textAnchor="middle"
              fill="#F4F236"
              fontFamily="'Barlow Condensed', sans-serif"
              fontWeight={500}
              fontSize={42}
              filter="url(#mYellowGlow)"
            >
              3.4
            </text>
          </g>

          {/* Angled Bare Kuiper Belt Label */}
          <text
            x={1524}
            y={472}
            textAnchor="middle"
            fill="#F4F236"
            fontFamily="'Barlow Condensed', sans-serif"
            fontWeight={500}
            fontSize={38}
            letterSpacing="0.06em"
            transform="rotate(5.0, 1524, 472)"
            filter="url(#mYellowGlow)"
          >
            KUIPER BELT
          </text>
        </svg>
      </div>

      {/* CLEAN SINGLE-LINE BARE TOP-RIGHT HEADER */}
      <div
        style={{
          position: 'absolute',
          right: 72,
          top: 24,
          opacity: titleAlpha,
          transform: `translateY(${titleShiftY.toFixed(2)}px)`,
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 64,
          lineHeight: 1.0,
          color: '#ECEA22',
          letterSpacing: '0.01em',
          textShadow: '0 2px 14px rgba(236, 234, 34, 0.28)',
        }}
      >
        ORBITAL SPEED (KM/S)
      </div>
    </AbsoluteFill>
  );
};

// =========================================================================
// SHOT 2 (cutToTopDownS -> 30.0s): Top-Down Live-Drawing Elliptical Orbit
// =========================================================================
const Shot2_TopDownOrbit: React.FC<{ localT: number; orbitDrawOffset: number }> = ({ localT, orbitDrawOffset }) => {
  const camScale = 1.0 + interpolate(localT, [0, 12], [0, 0.035], { extrapolateRight: 'clamp' });
  const ringRot = interpolate(localT, [0, 12], [0, -7.2], { extrapolateRight: 'clamp' });
  const sunBreath = 1.0 + 0.025 * Math.sin(localT * 2.4);

  // Eccentric oval orbit (Sun sits offset at right-center focus so Eris whips close to Sun on left/perihelion!)
  const sunX = 960;
  const sunY = 540;
  const orbCx = 876; // Shifted left so Sun is near right-center focus -> visually dramatic stretched oval!
  const orbCy = 540;
  const orbRx = 724;
  const orbRy = 358;
  // Ramanujan ellipse circumference approximation for exact strokeDashoffset drawing!
  const hEll = Math.pow(orbRx - orbRy, 2) / Math.pow(orbRx + orbRy, 2);
  const orbPerim = Math.PI * (orbRx + orbRy) * (1 + (3 * hEll) / (10 + Math.sqrt(4 - 3 * hEll)));

  // Smooth 1.5s white orbit draw starting right on "stretched oval orbit" cue
  const drawProg = interpolate(localT, [orbitDrawOffset, orbitDrawOffset + 1.55], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
    easing: Easing.inOut(Easing.cubic),
  });

  // Bare yellow "Eris" label fades in cleanly on cut, then fades out smoothly right as the orbit draws
  const lblIn = interpolate(localT, [0.15, 0.6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const lblOut = interpolate(localT, [orbitDrawOffset - 0.1, orbitDrawOffset + 0.45], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const lblAlpha = lblIn * lblOut;

  // Kepler-inspired eccentric orbital sweep (starts sitting calmly on right rim at angle=0, accelerates smoothly along oval!)
  const orbitMotionT = Math.max(0, localT - (orbitDrawOffset + 0.18));
  const ramp = interpolate(orbitMotionT, [0, 0.85], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.in(Easing.quad) });
  // Mean anomaly M advances smoothly; apply slight Kepler eccentricity boost near perihelion (angle ~ PI)
  const M = -1.28 * (orbitMotionT * (0.35 + 0.65 * ramp));
  const ecc = 0.24;
  const theta = M + ecc * Math.sin(M); // Physically accelerates near Sun!

  const erisX = orbCx + orbRx * Math.cos(theta);
  const erisY = orbCy + orbRy * Math.sin(theta);

  // Compute Sun-facing highlight offset on Eris globe so light always points straight toward the Sun!
  const dxS = sunX - erisX;
  const dyS = sunY - erisY;
  const distS = Math.hypot(dxS, dyS) + 1e-6;
  const gxPct = 50 + (dxS / distS) * 26;
  const gyPct = 50 + (dyS / distS) * 26;

  // Start SVG ellipse path at (orbCx + orbRx, orbCy) = exact starting spot of Eris on right rim!
  const ellipsePath = `M ${orbCx + orbRx} ${orbCy} A ${orbRx} ${orbRy} 0 1 0 ${orbCx - orbRx} ${orbCy} A ${orbRx} ${orbRy} 0 1 0 ${orbCx + orbRx} ${orbCy}`;

  return (
    <AbsoluteFill style={{ backgroundColor: '#020612', overflow: 'hidden' }}>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `scale(${camScale.toFixed(4)})`,
          transformOrigin: '50% 50%',
        }}
      >
        {/* Deep Sapphire-Indigo Starry Cosmos with Soft Bokeh Depth */}
        <Img
          src={staticFile('spacerace_assets/vector_2d01/topdown_deep_cosmos_1080p.jpg')}
          style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }}
        />

        {/* Slowly Rotating Top-Down Burnt-Bronze Asteroid Ring (sparse & moody so white orbit + Sun dominate!) */}
        <Img
          src={staticFile('spacerace_assets/vector_2d01/topdown_kuiper_ring_1600.png')}
          style={{
            position: 'absolute',
            left: 960 - 980,
            top: 540 - 720,
            width: 1960,
            height: 1440,
            transform: `rotate(${ringRot.toFixed(3)}deg)`,
            transformOrigin: '50% 50%',
            filter: 'brightness(0.84) contrast(1.12)',
            opacity: 0.88,
          }}
        />

        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          <defs>
            <radialGradient id="tdSunGlow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#FFFFFF" stopOpacity="1" />
              <stop offset="16%" stopColor="#FFFBE0" stopOpacity="1" />
              <stop offset="28%" stopColor="#FFE126" stopOpacity="0.95" />
              <stop offset="48%" stopColor="#C98A08" stopOpacity="0.46" />
              <stop offset="75%" stopColor="#5C3604" stopOpacity="0.14" />
              <stop offset="100%" stopColor="#000000" stopOpacity="0" />
            </radialGradient>
            <radialGradient id="tdErisShade" cx={`${gxPct.toFixed(1)}%`} cy={`${gyPct.toFixed(1)}%`} r="68%">
              <stop offset="0%" stopColor="#FFFFFF" />
              <stop offset="38%" stopColor="#DCE8F5" />
              <stop offset="76%" stopColor="#7C8FA6" />
              <stop offset="100%" stopColor="#1E2836" />
            </radialGradient>
            <filter id="tdOrbitGlow" x="-10%" y="-10%" width="120%" height="120%">
              <feDropShadow dx="0" dy="0" stdDeviation="4.5" floodColor="#B8DCFF" floodOpacity="0.65" />
            </filter>
            <filter id="tdErisLblShadow" x="-30%" y="-30%" width="160%" height="160%">
              <feDropShadow dx="0" dy="2" stdDeviation="5" floodColor="#000000" floodOpacity="0.96" />
            </filter>
          </defs>

          {/* Radiant Centered Sun */}
          <circle cx={sunX} cy={sunY} r={136 * sunBreath} fill="url(#tdSunGlow)" />
          <circle cx={sunX} cy={sunY} r={24} fill="#FFFFFF" />

          {/* Crisp Live-Drawing White Elliptical Orbit Path (ZERO boxes!) */}
          {drawProg > 0.002 && (
            <path
              d={ellipsePath}
              fill="none"
              stroke="#F4F8FF"
              strokeWidth={3.8}
              strokeLinecap="round"
              strokeDasharray={orbPerim}
              strokeDashoffset={orbPerim * (1 - drawProg)}
              filter="url(#tdOrbitGlow)"
            />
          )}

          {/* Orbiting Icy Dwarf Planet Eris with Sun-Tracked Illumination */}
          <circle cx={erisX} cy={erisY} r={22} fill="rgba(180,220,255,0.22)" />
          <circle cx={erisX} cy={erisY} r={16} fill="url(#tdErisShade)" />

          {/* Clean Bare Yellow Label (48px mobile-crisp over dark gap, fades out cleanly as orbit draws) */}
          <text
            x={erisX + 36}
            y={erisY + 16}
            textAnchor="start"
            fill="#F4F236"
            fontFamily="'Space Grotesk', sans-serif"
            fontWeight={600}
            fontSize={48}
            filter="url(#tdErisLblShadow)"
            opacity={lblAlpha}
          >
            Eris
          </text>
        </svg>
      </div>
    </AbsoluteFill>
  );
};

export const Step4B_2D01_Motion30s: React.FC<{ timing?: Step4BTiming }> = ({ timing = DEFAULT_2D01_TIMING }) => {
  const frame = useCurrentFrame();
  const t = frame / 24.0;
  const cutFrame = Math.round(timing.cutToTopDownS * 24);

  if (frame < cutFrame) {
    return <Shot1_IsometricOrbital t={t} timing={timing} />;
  }
  const localT = (frame - cutFrame) / 24.0;
  const orbitDrawOffset = Math.max(0.5, timing.orbitDrawStartS - timing.cutToTopDownS);
  return <Shot2_TopDownOrbit localT={localT} orbitDrawOffset={orbitDrawOffset} />;
};
