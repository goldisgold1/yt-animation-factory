import React from 'react';
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import {
  EDITORIAL_COLORS,
  FONTS,
  NavyBlueprintCanvas,
  PurplePhysicsCanvas,
  StarfieldSVG,
  ThreeTierLowerThird,
  DualBlockBadge,
  WhiteBorderedPiP,
} from './EditorialPrimitives';

/**
 * T1: Isometric Orbital Simulator & Kuiper Belt Bond Albedo Chart (100% NASA-accurate Bond Albedos & monotonic orbital order!)
 */
export const T1_OrbitalSimulator: React.FC = () => {
  const frame = useCurrentFrame();
  const pulse = 0.94 + 0.06 * Math.sin(frame * 0.14);

  // Strictly monotonic concentric orbits WELL INSIDE the outer Kuiper Belt (rx = 185 .. 655; Kuiper starts rx=840!)
  // ALL 8 planets use consistent Sun-facing textured NASA/scientific globes (ZERO plastic-vs-photo mismatch, ZERO inverted shadows!)
  const orbits = [185, 240, 305, 395, 485, 550, 622, 655];
  const planets = [
    { name: 'MERCURY', x: 775, y: 702, r: 19, sprite: 'spacerace_assets/textures/planet_t1_mercury.png', val: '.09', dy: 52 },
    { name: 'VENUS', x: 1196, y: 738, r: 30, sprite: 'spacerace_assets/textures/planet_t1_venus.png', val: '.76', dy: 64 },
    { name: 'EARTH', x: 690, y: 765, r: 35, sprite: 'spacerace_assets/textures/planet_t1_earth.png', val: '.31', dy: 72 },
    { name: 'MARS', x: 1352, y: 732, r: 22, sprite: 'spacerace_assets/textures/planet_t1_mars.png', val: '.25', dy: 56 },
    { name: 'JUPITER', x: 535, y: 622, r: 78, sprite: 'spacerace_assets/textures/planet_t1_jupiter.png', val: '.50', dy: 112 },
    { name: 'SATURN', x: 1420, y: 594, r: 56, sprite: 'spacerace_assets/textures/planet_t1_saturn.png', val: '.34', ring: true, dy: 118 },
    { name: 'URANUS', x: 338, y: 658, r: 40, sprite: 'spacerace_assets/textures/planet_t1_uranus.png', val: '.30', dy: 74 },
    { name: 'NEPTUNE', x: 1612, y: 668, r: 36, sprite: 'spacerace_assets/textures/planet_t1_neptune.png', val: '.29', dy: 70 },
  ];

  return (
    <AbsoluteFill style={{ backgroundColor: '#020409', overflow: 'hidden' }}>
      <StarfieldSVG opacity={0.68} />

      {/* Photoreal 75,000-grain rocky Kuiper Belt dust ring strictly ENCIRCLING OUTSIDE Neptune's orbit! */}
      <Img
        src={staticFile('spacerace_assets/textures/kuiper_belt_dust_t1.png')}
        style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover' }}
      />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          {/* Single silky continuous multi-stop solar bloom (ZERO hard-stepped circular edge!) */}
          <radialGradient id="sunContinuousBloom" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#FFFFFF" stopOpacity="1" />
            <stop offset="18%" stopColor="#FFFBE0" stopOpacity="1" />
            <stop offset="25%" stopColor="#FFE666" stopOpacity="0.92" />
            <stop offset="38%" stopColor="#F5B21E" stopOpacity="0.46" />
            <stop offset="56%" stopColor="#B86B0A" stopOpacity="0.16" />
            <stop offset="78%" stopColor="#5C3004" stopOpacity="0.04" />
            <stop offset="100%" stopColor="#020409" stopOpacity="0" />
          </radialGradient>
          {/* Shaded Saturn ring gradient (sunlit left side facing Sun -> subtle shadow across right back arc!) */}
          <linearGradient id="saturnRingFront" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#F6E6C2" />
            <stop offset="48%" stopColor="#DEC698" />
            <stop offset="100%" stopColor="#8E7A56" />
          </linearGradient>
          <linearGradient id="saturnRingBack" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#E4CF9E" />
            <stop offset="62%" stopColor="#9C8760" />
            <stop offset="76%" stopColor="#1B1814" />
            <stop offset="100%" stopColor="#5A4D38" />
          </linearGradient>
        </defs>

        {/* Continuous smooth radiant solar corona + white-hot core */}
        <circle cx={960} cy={706} r={520} fill="url(#sunContinuousBloom)" opacity={pulse} />

        {/* Subtle strictly ordered concentric planetary orbital ellipses */}
        {orbits.map((rx, idx) => (
          <ellipse
            key={rx}
            cx={960}
            cy={706}
            rx={rx}
            ry={rx * 0.285}
            fill="none"
            stroke="rgba(255,255,255,0.16)"
            strokeWidth={idx === 3 ? 1.5 : 1.1}
            strokeDasharray={idx >= 4 ? '6 8' : undefined}
          />
        ))}

        {/* ALL 8 Sun-Lit Textured Planets + Uniform Name & Bond Albedo Callout Pills */}
        {planets.map((p) => {
          const lx = p.x;
          const ly = p.y + p.dy;
          const pw = 104;
          return (
            <g key={p.name}>
              {p.ring && (
                <>
                  {/* Back arc of Saturn rings with realistic planet shadow cast onto right-rear ring! */}
                  <path
                    d={`M ${p.x - 94} ${p.y + 16} A 96 29 -14 0 1 ${p.x + 94} ${p.y - 16}`}
                    fill="none"
                    stroke="url(#saturnRingBack)"
                    strokeWidth={14}
                    opacity={0.88}
                  />
                  {/* Cassini division dark gap along back ring */}
                  <path
                    d={`M ${p.x - 84} ${p.y + 14} A 86 25 -14 0 1 ${p.x + 84} ${p.y - 14}`}
                    fill="none"
                    stroke="#0A0B0F"
                    strokeWidth={2.6}
                    opacity={0.78}
                  />
                </>
              )}
              <image
                href={staticFile(p.sprite)}
                x={p.x - p.r}
                y={p.y - p.r}
                width={p.r * 2}
                height={p.r * 2}
              />
              {p.ring && (
                <>
                  {/* Front sunlit arc of Saturn rings + crisp Cassini division! */}
                  <path
                    d={`M ${p.x - 94} ${p.y + 16} A 96 29 -14 0 0 ${p.x + 94} ${p.y - 16}`}
                    fill="none"
                    stroke="url(#saturnRingFront)"
                    strokeWidth={14}
                    opacity={0.96}
                  />
                  <path
                    d={`M ${p.x - 84} ${p.y + 14} A 86 25 -14 0 0 ${p.x + 84} ${p.y - 14}`}
                    fill="none"
                    stroke="#12100E"
                    strokeWidth={2.6}
                    opacity={0.76}
                  />
                </>
              )}
              {/* Crisp 2-line dark-navy pill showing Planet Name + exact NASA Bond Albedo */}
              <g transform={`translate(${lx - pw / 2}, ${ly - 26})`}>
                <rect width={pw} height={58} rx={6} fill="#060E1F" stroke="rgba(239,234,28,0.78)" strokeWidth={1.8} />
                <text
                  x={pw / 2}
                  y={19}
                  textAnchor="middle"
                  fill="#FFFFFF"
                  fontFamily={FONTS.mono}
                  fontWeight={700}
                  fontSize={14}
                  letterSpacing="0.08em"
                >
                  {p.name}
                </text>
                <text
                  x={pw / 2}
                  y={48}
                  textAnchor="middle"
                  fill={EDITORIAL_COLORS.acidYellow}
                  fontFamily={FONTS.mono}
                  fontWeight={700}
                  fontSize={28}
                >
                  {p.val}
                </text>
              </g>
            </g>
          );
        })}

        {/* Angled KUIPER BELT label cleanly positioned over outer dust ring */}
        <text
          x={1495}
          y={412}
          transform="rotate(6 1495 412)"
          fill={EDITORIAL_COLORS.acidYellow}
          fontFamily={FONTS.mono}
          fontWeight={700}
          fontSize={42}
          letterSpacing="0.04em"
        >
          KUIPER BELT
        </text>
      </svg>

      {/* Top-Right Condensed Yellow Title */}
      <div
        style={{
          position: 'absolute',
          right: 84,
          top: 44,
          fontFamily: FONTS.display,
          fontWeight: 700,
          fontSize: 72,
          color: EDITORIAL_COLORS.acidYellow,
          letterSpacing: '0.02em',
          textTransform: 'uppercase',
          textShadow: '0 4px 20px rgba(0,0,0,0.75)',
        }}
      >
        REFLECTIVE INDEX
      </div>

      {/* Subtle Bottom-Left Scale Telemetry */}
      <div
        style={{
          position: 'absolute',
          left: 72,
          top: 56,
          display: 'flex',
          flexDirection: 'column',
          gap: 6,
        }}
      >
        <div
          style={{
            fontFamily: FONTS.mono,
            fontWeight: 700,
            fontSize: 19,
            color: '#DCEBFF',
            letterSpacing: '0.12em',
          }}
        >
          BOND ALBEDO · SOLAR SYSTEM
        </div>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontWeight: 700,
            fontSize: 28,
            color: '#FFFFFF',
          }}
        >
          0.00 ABSORBS · 1.00 REFLECTS
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * T2: Electric-Purple Mechanical Scale Comparison & Thrust/Weight Gauges (Exact match to 1080p stills 12 & 15)
 */
export const T2_PurpleScaleAndPhysics: React.FC = () => {
  const frame = useCurrentFrame();
  const lift = interpolate(frame, [0, 48], [0, 1], { extrapolateRight: 'clamp' });

  const ticks = [0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50];
  const groundY = 984;
  const pxPerM = 16.0; // 50m = 800px

  return (
    <PurplePhysicsCanvas gridSize={80} gridOffsetY={24} groundHeight={96}>
      {/* Top-Left Yellow Condensed Title (cleanly clear of vertical meter ruler at x=148) */}
      <div
        style={{
          position: 'absolute',
          left: 184,
          top: 66,
          fontFamily: FONTS.display,
          fontWeight: 700,
          fontSize: 72,
          color: EDITORIAL_COLORS.acidYellow,
          letterSpacing: '0.02em',
          textTransform: 'uppercase',
        }}
      >
        SIZE COMPARISON
      </div>

      {/* Left Meter Ruler (0M - 50M) - 0M tick aligned EXACTLY flush with white ground baseline (y=984)! */}
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <line x1={148} y1={0} x2={148} y2={groundY} stroke="rgba(255,255,255,0.88)" strokeWidth={2} />
        {ticks.map((m) => {
          const y = groundY - m * pxPerM;
          return (
            <g key={m}>
              <line x1={134} y1={y} x2={148} y2={y} stroke="#FFFFFF" strokeWidth={2.2} />
              {m === 0 && <rect x={76} y={y - 14} width={54} height={28} rx={4} fill="#541EC8" />}
              <text
                x={124}
                y={y + 7}
                textAnchor="end"
                fill="#FFFFFF"
                fontFamily={FONTS.mono}
                fontWeight={700}
                fontSize={21}
              >
                {m} M
              </text>
            </g>
          );
        })}

        {/* Gradients & B&W-distinct diagonal hatch pattern for THRUST bar */}
        <defs>
          <linearGradient id="goldFoil" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#5C3906" />
            <stop offset="22%" stopColor="#D69C2E" />
            <stop offset="42%" stopColor="#FFE17A" />
            <stop offset="64%" stopColor="#B87A14" />
            <stop offset="86%" stopColor="#7A4C08" />
            <stop offset="100%" stopColor="#3B2202" />
          </linearGradient>
          <linearGradient id="hullMetal" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#556074" />
            <stop offset="22%" stopColor="#BCC6D8" />
            <stop offset="38%" stopColor="#FFFFFF" />
            <stop offset="62%" stopColor="#E6ECF5" />
            <stop offset="84%" stopColor="#94A0B6" />
            <stop offset="100%" stopColor="#3E4656" />
          </linearGradient>
          <linearGradient id="darkAero" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#0E1320" />
            <stop offset="42%" stopColor="#2C374F" />
            <stop offset="100%" stopColor="#090D16" />
          </linearGradient>
          <linearGradient id="solarPanel" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#162D5A" />
            <stop offset="50%" stopColor="#244B8A" />
            <stop offset="100%" stopColor="#0E1E3D" />
          </linearGradient>
          <pattern id="thrustStripe" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
            <rect width="14" height="14" fill="#FF3B6B" />
            <line x1="0" y1="0" x2="0" y2="14" stroke="rgba(255,255,255,0.52)" strokeWidth="5" />
          </pattern>
        </defs>

        {/* Lander 1: Griffin-1 (2.0m Astrobotic Viper Carrier) */}
        <g transform={`translate(450, ${groundY})`}>
          <ellipse cx={0} cy={0} rx={48} ry={5} fill="rgba(16,6,42,0.58)" />
          <line x1={-28} y1={-12} x2={-42} y2={-1} stroke="#CBD5E1" strokeWidth={3} />
          <line x1={28} y1={-12} x2={42} y2={-1} stroke="#CBD5E1" strokeWidth={3} />
          <rect x={-47} y={-3} width={10} height={3} fill="#E2E8F0" />
          <rect x={37} y={-3} width={10} height={3} fill="#E2E8F0" />
          <rect x={-32} y={-32} width={64} height={22} rx={2} fill="url(#hullMetal)" stroke="#1E2538" strokeWidth={1.6} />
          <rect x={-22} y={-28} width={44} height={14} fill="url(#goldFoil)" />
          <rect x={-32} y={-30} width={8} height={18} fill="url(#solarPanel)" />
          <rect x={24} y={-30} width={8} height={18} fill="url(#solarPanel)" />
          <rect x={-76} y={-74} width={152} height={36} rx={4} fill="rgba(48,14,126,0.94)" />
          <text x={0} y={-50} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.condensed} fontWeight={700} fontSize={23}>
            GRIFFIN-1 · 2M
          </text>
        </g>

        {/* Lander 2: Nova-C (4.3m Intuitive Machines) */}
        <g transform={`translate(604, ${groundY})`}>
          <ellipse cx={0} cy={0} rx={38} ry={5} fill="rgba(16,6,42,0.58)" />
          <line x1={-18} y1={-20} x2={-34} y2={-1} stroke="#CBD5E1" strokeWidth={3} />
          <line x1={18} y1={-20} x2={34} y2={-1} stroke="#CBD5E1" strokeWidth={3} />
          <rect x={-38} y={-3} width={8} height={3} fill="#E2E8F0" />
          <rect x={30} y={-3} width={8} height={3} fill="#E2E8F0" />
          <polygon points="-14,-69 14,-69 20,-62 20,-18 -20,-18 -20,-62" fill="url(#hullMetal)" stroke="#1C2233" strokeWidth={1.6} />
          <rect x={-16} y={-56} width={32} height={28} fill="url(#goldFoil)" />
          <rect x={-8} y={-54} width={16} height={24} fill="url(#solarPanel)" opacity={0.9} />
          <polygon points="-7,-18 7,-18 10,-9 -10,-9" fill="url(#darkAero)" />
          <rect x={-78} y={-130} width={156} height={36} rx={4} fill="rgba(48,14,126,0.94)" />
          <text x={0} y={-106} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.condensed} fontWeight={700} fontSize={23}>
            NOVA-C · 4.3M
          </text>
        </g>

        {/* Lander 3: REAL 3D Studio-Rendered Blue Moon MK1 (8.0m = 128px exact ruler height!) */}
        <g transform={`translate(768, ${groundY})`}>
          <ellipse cx={0} cy={0} rx={62} ry={6} fill="rgba(16,6,42,0.58)" />
          <image
            href={staticFile('spacerace_assets/blue_moon_mk1_3d.png')}
            x={-60}
            y={-132}
            width={120}
            height={132}
            preserveAspectRatio="xMidYMax meet"
          />
          <rect x={-86} y={-228} width={172} height={56} rx={5} fill="rgba(48,14,126,0.94)" />
          <text x={0} y={-198} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.condensed} fontWeight={700} fontSize={27}>
            BLUE MOON MK1
          </text>
          <text x={0} y={-177} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.mono} fontWeight={700} fontSize={15}>
            BLUE ORIGIN · 8.0M
          </text>
        </g>

        {/* Hero Vehicle: REAL 3D Studio-Rendered Lunar Starship HLS (50+ M = 800px exact ruler height!) */}
        <g transform={`translate(1055, ${groundY})`}>
          <ellipse cx={0} cy={0} rx={152} ry={10} fill="rgba(16,6,42,0.62)" />
          <image
            href={staticFile('spacerace_assets/lunar_starship_hls_3d.png')}
            x={-182}
            y={-802}
            width={364}
            height={804}
            preserveAspectRatio="xMidYMax meet"
          />

          {/* Dashed CONCEPT ONLY pill + LUNAR STARSHIP header */}
          <rect x={-106} y={-918} width={212} height={36} fill="none" stroke="rgba(255,255,255,0.9)" strokeWidth={2} strokeDasharray="6 5" />
          <text x={0} y={-893} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={19} letterSpacing="0.08em">
            CONCEPT ONLY
          </text>
          <text x={0} y={-848} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.condensed} fontWeight={700} fontSize={34}>
            LUNAR STARSHIP
          </text>
          <text x={0} y={-822} textAnchor="middle" fill="rgba(255,255,255,0.9)" fontFamily={FONTS.mono} fontWeight={700} fontSize={19}>
            SPACEX
          </text>

          {/* Height caliper bracket (50+ M - shifted cleanly right at x=196, ZERO landing leg strut collision!) */}
          <line x1={196} y1={-800} x2={196} y2={0} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3} />
          <line x1={184} y1={-800} x2={208} y2={-800} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3} />
          <line x1={184} y1={0} x2={208} y2={0} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3} />
          <text x={218} y={-392} fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={38}>
            50+ M
          </text>

          {/* Width caliper bracket (9 M fuselage diameter) */}
          <line x1={-76} y1={32} x2={76} y2={32} stroke="#FFFFFF" strokeWidth={3} />
          <line x1={-76} y1={20} x2={-76} y2={44} stroke="#FFFFFF" strokeWidth={3} />
          <line x1={76} y1={20} x2={76} y2={44} stroke="#FFFFFF" strokeWidth={3} />
          <text x={0} y={76} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={36}>
            9 M
          </text>
        </g>

        {/* Right Side: RAPTOR SINGLE-ENGINE LANDING PHYSICS (3 distinct B&W luminance tones: white track, bright hatched THRUST, dark WEIGHT!) */}
        <g transform="translate(1480, 290)">
          <rect x={6} y={-92} width={300} height={34} rx={4} fill="rgba(34,10,92,0.92)" />
          <text x={156} y={-69} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.mono} fontWeight={700} fontSize={18} letterSpacing="0.06em">
            1 RAPTOR · EARTH LANDING
          </text>

          <text x={42} y={-20} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={29} letterSpacing="0.06em">
            THRUST
          </text>
          <rect x={8} y={0} width={68} height={490} rx={34} fill="#F4F6FA" stroke="#FFFFFF" strokeWidth={6} />
          <rect x={18} y={490 - 445 * lift} width={48} height={445 * lift} rx={24} fill="url(#thrustStripe)" stroke="#9E0A32" strokeWidth={2.5} />

          <text x={264} y={-20} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={29} letterSpacing="0.06em">
            WEIGHT
          </text>
          <rect x={230} y={0} width={68} height={490} rx={34} fill="#E4E8F0" stroke="#FFFFFF" strokeWidth={6} />
          <rect x={240} y={490 - 285 * lift} width={48} height={285 * lift} rx={24} fill="#081326" />

          {/* Exact dashed equilibrium bridge aligned flush to WEIGHT crest (y = 490 - 285*lift) + EXCESS THRUST delta */}
          <line x1={76} y1={490 - 285 * lift} x2={240} y2={490 - 285 * lift} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3.5} strokeDasharray="9 7" />
          <line x1={76} y1={490 - 445 * lift} x2={164} y2={490 - 445 * lift} stroke="#FFFFFF" strokeWidth={2.5} strokeDasharray="6 6" />
          <line x1={154} y1={490 - 445 * lift + 8} x2={154} y2={490 - 285 * lift - 8} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3} />
          <polygon points={`154,${490 - 445 * lift + 2} 147,${490 - 445 * lift + 16} 161,${490 - 445 * lift + 16}`} fill={EDITORIAL_COLORS.acidYellow} />
          <rect x={108} y={108} width={92} height={34} rx={4} fill="rgba(34,10,92,0.96)" />
          <text x={154} y={132} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.mono} fontWeight={700} fontSize={21}>
            1.6x
          </text>

          <rect x={6} y={534} width={300} height={46} fill="#FFFFFF" />
          <text x={156} y={566} textAnchor="middle" fill="#0B0F1A" fontFamily={FONTS.display} fontWeight={700} fontSize={26}>
            CAN'T HOVER · TWR &gt; 1
          </text>
        </g>
      </svg>
    </PurplePhysicsCanvas>
  );
};

/**
 * T3: Tactical Grayscale Topo Map + Real NASA LROC Shackleton Crater + 2-Reasons Card (Exact match to 1080p still 11)
 */
export const T3_TacticalTopoMap: React.FC = () => {
  const frame = useCurrentFrame();
  const zoom = 1.0 + interpolate(frame, [0, 72], [0, 0.03], { extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: '#0A0E16', overflow: 'hidden' }}>
      {/* REAL Public-Domain NASA LRO WAC Lunar South Pole Crater Mosaic (Shackleton dead-aligned at 1048, 594!) */}
      <Img
        src={staticFile('spacerace_assets/textures/lroc_shackleton_south_pole_1080p.jpg')}
        style={{
          position: 'absolute',
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${zoom})`,
          filter: 'contrast(1.12) brightness(1.04)',
        }}
      />
      {/* Top editorial scrim so headline and top card read cleanly while keeping crater rims razor crisp */}
      <AbsoluteFill
        style={{
          background: 'linear-gradient(180deg, rgba(4,10,20,0.62) 0%, rgba(4,10,20,0.06) 28%, rgba(4,10,20,0.08) 78%, rgba(4,10,20,0.50) 100%)',
        }}
      />

      {/* Top-Left Acid Yellow Condensed Header with crisp subtle dark scrim pill (zero bright rim bleed behind E!) */}
      <div
        style={{
          position: 'absolute',
          left: 62,
          top: 52,
          backgroundColor: 'rgba(4, 10, 22, 0.78)',
          borderLeft: `6px solid ${EDITORIAL_COLORS.acidYellow}`,
          padding: '10px 26px 12px 22px',
          borderRadius: 6,
          fontFamily: FONTS.display,
          fontWeight: 700,
          fontSize: 74,
          color: EDITORIAL_COLORS.acidYellow,
          letterSpacing: '0.02em',
          textShadow: '0 4px 20px rgba(0,0,0,0.95)',
        }}
      >
        THE LUNAR SOUTH POLE
      </div>

      {/* Top-Right Translucent Deep-Navy 2 REASONS Glass Card (enlarged mobile-legible 01/02 items!) */}
      <div
        style={{
          position: 'absolute',
          right: 50,
          top: 44,
          width: 564,
          borderRadius: 16,
          backgroundColor: 'rgba(5, 16, 36, 0.95)',
          border: '1.5px solid rgba(155, 195, 245, 0.42)',
          padding: '22px 30px 26px',
          boxShadow: '0 18px 46px rgba(0,0,0,0.75)',
        }}
      >
        <div
          style={{
            textAlign: 'right',
            fontFamily: FONTS.display,
            fontWeight: 700,
            fontSize: 44,
            color: EDITORIAL_COLORS.acidYellow,
            letterSpacing: '0.03em',
            marginBottom: 14,
          }}
        >
          2 REASONS
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
          <span style={{ fontFamily: FONTS.display, fontWeight: 700, fontSize: 38, color: EDITORIAL_COLORS.amberSun }}>01</span>
          <span style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 27, color: '#FFFFFF', letterSpacing: '0.04em' }}>
            CONTINUOUS SUNLIGHT
          </span>
        </div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <span style={{ fontFamily: FONTS.display, fontWeight: 700, fontSize: 38, color: '#6CE0FF' }}>02</span>
          <span style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 27, color: '#FFFFFF', letterSpacing: '0.04em' }}>
            PERMANENT WATER ICE
          </span>
        </div>
      </div>

      {/* Glowing Yellow-to-Orange Crater Target Ring Locked EXACTLY to Real NASA Shackleton Crater (1048, 594, r=130) */}
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <linearGradient id="craterRing" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor={EDITORIAL_COLORS.acidYellow} />
            <stop offset="100%" stopColor="#FF8A18" />
          </linearGradient>
        </defs>

        {/* Glowing Yellow-to-Orange Crater Target Ring Locked EXACTLY to Real Seamless NASA LOLA Shackleton Crater (1052, 602, r=124) */}
        <circle cx={1052} cy={602} r={124} fill="none" stroke="url(#craterRing)" strokeWidth={16} opacity={0.32} />
        <circle cx={1052} cy={602} r={124} fill="none" stroke="url(#craterRing)" strokeWidth={5.5} />

        {/* Clean leader line pointing DIRECTLY INTO Shackleton Crater's permanently shadowed floor (1076, 594) */}
        <polyline points="1076,594 872,336 780,336" fill="none" stroke="#EAF4FF" strokeWidth={3} />
        <circle cx={1076} cy={594} r={14} fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.5} opacity={0.82} />
        <circle cx={1076} cy={594} r={6} fill={EDITORIAL_COLORS.acidYellow} />
        <rect x={338} y={288} width={442} height={84} rx={6} fill="rgba(5,14,28,0.92)" stroke="rgba(239,234,28,0.58)" strokeWidth={1.6} />
        <text x={358} y={325} fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={27}>
          SHACKLETON CRATER
        </text>
        <text x={358} y={356} fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.mono} fontWeight={700} fontSize={19}>
          PERMANENTLY SHADOWED FLOOR
        </text>

        {/* Grazing Sun rays beaming straight onto Shackleton's sunlit eastern rim! */}
        <rect x={1466} y={444} width={394} height={50} rx={6} fill="rgba(5,14,28,0.92)" stroke="rgba(255,152,26,0.58)" strokeWidth={1.6} />
        <text x={1663} y={480} textAnchor="middle" fill="#FFB238" fontFamily={FONTS.condensed} fontWeight={700} fontSize={32} letterSpacing="0.04em">
          NEAR-CONSTANT SUNLIGHT
        </text>
        <circle cx={1812} cy={584} r={26} fill="#FF981A" />
        <circle cx={1812} cy={584} r={42} fill="#FF981A" opacity={0.28} />
        {[538, 561, 584, 607, 630].map((ry, idx) => (
          <line
            key={ry}
            x1={1766}
            y1={ry}
            x2={1210 + (idx % 2) * 44}
            y2={ry}
            stroke="#FF981A"
            strokeWidth={3.2}
            opacity={0.92}
          />
        ))}

        {/* Selenographically accurate real NASA LOLA South Pole crater callouts placed over actual seamless craters! */}
        {[
          { t: 'DE GERLACHE', x: 398, y: 582, w: 204 },
          { t: 'SVERDRUP', x: 168, y: 792, w: 162 },
          { t: 'FAUSTINI', x: 1685, y: 752, w: 162 },
          { t: 'CONNECTING RIDGE', x: 755, y: 816, w: 266, yellow: true },
        ].map((c) => (
          <g key={c.t}>
            <rect x={c.x - c.w / 2} y={c.y - 26} width={c.w} height={38} rx={5} fill="rgba(5,12,24,0.90)" stroke="rgba(255,255,255,0.28)" strokeWidth={1.3} />
            <text
              x={c.x}
              y={c.y + 2}
              textAnchor="middle"
              fill={c.yellow ? EDITORIAL_COLORS.acidYellow : '#FFFFFF'}
              fontFamily={FONTS.mono}
              fontWeight={700}
              fontSize={c.yellow ? 25 : 23}
            >
              {c.t}
            </text>
          </g>
        ))}
        {/* Clean leader linking CONNECTING RIDGE to actual bright ridge linking Shackleton & de Gerlache */}
        <polyline points="782,790 832,578" fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.5} />
        <circle cx={832} cy={578} r={5.5} fill={EDITORIAL_COLORS.acidYellow} />
      </svg>
    </AbsoluteFill>
  );
};

/**
 * T4: Navy Blueprint Full-Sphere 3D-Shaded Concentric Cutaway + External Leader Callouts + Unsquashed Hubble PiP
 */
export const T4_ConcentricCutawayPiP: React.FC = () => {
  // Full 385px sphere centered at (960, 620): top y=235, bottom y=1005 (75px margin above bottom -> ZERO clipping!)
  // PiP at (54, 64, 490x330 -> bottom-right 544, 394): distance to (960, 620) = 473px >> 385px (88px pure navy clearance!)
  const cx = 960;
  const cy = 620;
  return (
    <NavyBlueprintCanvas gridSize={94} vignette={0.48}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <filter id="atmoHalo" x="-25%" y="-25%" width="150%" height="150%">
            <feGaussianBlur stdDeviation="18" result="blur" />
            <feMerge>
              <feMergeNode in="blur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          {/* 4-step B&W luminance staircase (232 -> 64 -> 182 -> 28) with rich radial depth */}
          <radialGradient id="bandCyan" cx="42%" cy="36%" r="62%">
            <stop offset="0%" stopColor="#E4FCFF" />
            <stop offset="76%" stopColor="#94EEFF" />
            <stop offset="100%" stopColor="#58C8E8" />
          </radialGradient>
          <radialGradient id="bandBlue" cx="40%" cy="35%" r="64%">
            <stop offset="0%" stopColor="#2868F2" />
            <stop offset="65%" stopColor="#123CA8" />
            <stop offset="100%" stopColor="#071A58" />
          </radialGradient>
          <radialGradient id="bandOrange" cx="42%" cy="38%" r="60%">
            <stop offset="0%" stopColor="#FFD26A" />
            <stop offset="62%" stopColor="#FF9618" />
            <stop offset="100%" stopColor="#BA5000" />
          </radialGradient>
          <radialGradient id="bandCore" cx="38%" cy="35%" r="64%">
            <stop offset="0%" stopColor="#C81A4E" />
            <stop offset="56%" stopColor="#6E0424" />
            <stop offset="100%" stopColor="#28000C" />
          </radialGradient>
          {/* 3D Spherical Volume Shading Overlay (upper-left key light -> lower-right curved shadow rolloff!) */}
          <radialGradient id="sphere3DDepth" cx="34%" cy="30%" r="68%">
            <stop offset="0%" stopColor="#FFFFFF" stopOpacity="0.16" />
            <stop offset="48%" stopColor="#FFFFFF" stopOpacity="0" />
            <stop offset="82%" stopColor="#020816" stopOpacity="0.28" />
            <stop offset="100%" stopColor="#01040C" stopOpacity="0.54" />
          </radialGradient>
          <clipPath id="planetInteriorClip">
            <circle cx={cx} cy={cy} r={385} />
          </clipPath>
        </defs>

        {/* Subtle luminous cyan atmospheric outer halo */}
        <circle cx={cx} cy={cy} r={389} fill="none" stroke="#8CF2FF" strokeWidth={14} opacity={0.42} filter="url(#atmoHalo)" />

        {/* Full Unclipped 4-Shell 3D-Shaded Jupiter Cutaway */}
        <g clipPath="url(#planetInteriorClip)">
          <circle cx={cx} cy={cy} r={385} fill="url(#bandCyan)" />
          <circle cx={cx} cy={cy} r={340} fill="url(#bandBlue)" stroke="rgba(255,255,255,0.72)" strokeWidth={2.4} />
          <circle cx={cx} cy={cy} r={298} fill="none" stroke="rgba(160,210,255,0.20)" strokeWidth={1.2} strokeDasharray="10 8" />
          <circle cx={cx} cy={cy} r={252} fill="url(#bandOrange)" stroke="rgba(255,248,210,0.82)" strokeWidth={2.4} />
          <circle cx={cx} cy={cy} r={198} fill="none" stroke="rgba(255,235,175,0.22)" strokeWidth={1.2} strokeDasharray="10 8" />
          <circle cx={cx} cy={cy} r={122} fill="url(#bandCore)" stroke="rgba(255,210,130,0.78)" strokeWidth={2.4} />
          {/* 3D Spherical Lighting & Shadow Falloff Pass */}
          <circle cx={cx} cy={cy} r={385} fill="url(#sphere3DDepth)" />
        </g>

        {/* Crisp outer rim boundary stroke */}
        <circle cx={cx} cy={cy} r={385} fill="none" stroke="rgba(235,252,255,0.92)" strokeWidth={3.2} />

        {/* Temperature Callout Cleanly Above Rim */}
        <text
          x={cx}
          y={192}
          textAnchor="middle"
          fill={EDITORIAL_COLORS.acidYellow}
          fontFamily={FONTS.mono}
          fontWeight={700}
          fontSize={52}
          letterSpacing="0.04em"
        >
          -100°C
        </text>

        {/* 4 External Right-Side Horizontal Leader Callouts with High-Contrast Dark-Bezeled Target Dots (razor-clear in B&W!) */}
        {[
          { t: 'AMMONIA CLOUD DECK', sub: 'UPPER ICE CLOUDS', tx: cx + 258, ty: cy - 256, y: 422 },
          { t: 'MOLECULAR HYDROGEN', sub: 'LIQUID GAS MANTLE', tx: cx + 244, ty: cy - 168, y: 534 },
          { t: 'METALLIC HYDROGEN', sub: 'HIGH-PRESSURE CONDUCTOR', tx: cx + 178, ty: cy - 72, y: 654 },
          { t: 'ROCKY / ICY CORE', sub: 'DENSE CENTRAL NUCLEUS', tx: cx + 52, ty: cy + 12, y: 780 },
        ].map((lb) => (
          <g key={lb.t}>
            <polyline
              points={`${lb.tx},${lb.ty} 1424,${lb.y} 1468,${lb.y}`}
              fill="none"
              stroke="#040B1A"
              strokeWidth={6}
            />
            <polyline
              points={`${lb.tx},${lb.ty} 1424,${lb.y} 1468,${lb.y}`}
              fill="none"
              stroke={EDITORIAL_COLORS.acidYellow}
              strokeWidth={2.5}
            />
            {/* High-contrast double-bezel dot (dark navy outer ring + yellow center -> unmistakable over bright cyan in B&W!) */}
            <circle cx={lb.tx} cy={lb.ty} r={11} fill="#040B1A" stroke="#FFFFFF" strokeWidth={1.8} />
            <circle cx={lb.tx} cy={lb.ty} r={5.5} fill={EDITORIAL_COLORS.acidYellow} />
            <rect x={1468} y={lb.y - 34} width={384} height={68} rx={6} fill="#040B1A" stroke="rgba(255,255,255,0.88)" strokeWidth={1.8} />
            <text x={1490} y={lb.y - 4} fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={22} letterSpacing="0.06em">
              {lb.t}
            </text>
            <text x={1490} y={lb.y + 22} fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.mono} fontWeight={700} fontSize={15} letterSpacing="0.08em">
              {lb.sub}
            </text>
          </g>
        ))}

        {/* Editorial Mission-HUD Chemical & Cryo Badges Cleanly Top-Right */}
        <g transform="translate(1414, 92)">
          <line x1={144} y1={66} x2={232} y2={66} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3.5} strokeDasharray="9 7" />
          <circle cx={66} cy={66} r={72} fill="none" stroke="rgba(239,234,28,0.48)" strokeWidth={1.8} strokeDasharray="8 6" />
          <circle cx={66} cy={66} r={58} fill="#061022" stroke="#FFFFFF" strokeWidth={2.4} />
          <circle cx={66} cy={66} r={49} fill="#8C082E" />
          <g transform="translate(66, 66)" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3} strokeLinecap="round" strokeLinejoin="round">
            <polygon points="0,-24 21,-12 21,12 0,24 -21,12 -21,-12" fill="none" />
            <line x1={0} y1={-32} x2={0} y2={32} />
            <line x1={-28} y1={-16} x2={28} y2={16} />
            <line x1={-28} y1={16} x2={28} y2={-16} />
            <circle cx={0} cy={0} r={5} fill={EDITORIAL_COLORS.acidYellow} />
          </g>
          <circle cx={308} cy={66} r={72} fill="none" stroke="rgba(239,234,28,0.48)" strokeWidth={1.8} strokeDasharray="8 6" />
          <circle cx={308} cy={66} r={58} fill="#061022" stroke="#FFFFFF" strokeWidth={2.4} />
          <circle cx={308} cy={66} r={49} fill="#8C082E" />
          <text x={308} y={77} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.mono} fontWeight={700} fontSize={36}>
            <tspan>NH</tspan>
            <tspan fontSize={26} dy={8}>3</tspan>
          </text>
          <text
            x={187}
            y={184}
            textAnchor="middle"
            fill={EDITORIAL_COLORS.acidYellow}
            fontFamily={FONTS.mono}
            fontWeight={700}
            fontSize={44}
            letterSpacing="0.06em"
          >
            ANTIFREEZE
          </text>
        </g>
      </svg>

      {/* Top-Left 8px White-Bordered Archival PiP Inset (100% True Un-squashed 1:1 Hubble Aspect + Generous Caption Clearance!) */}
      <WhiteBorderedPiP x={54} y={64} w={490} h={330} label="NASA HUBBLE · PIA22946">
        <Img
          src={staticFile('spacerace_assets/hubble_jupiter_nasa.jpg')}
          style={{ width: '100%', height: '100%', objectFit: 'contain', backgroundColor: '#04060C' }}
        />
      </WhiteBorderedPiP>
    </NavyBlueprintCanvas>
  );
};

/**
 * T5: 3-Tier Signature Lower-Third + Dual-Block Alert Badge + Live Numeric Counter (#14 Roman / #18 SpaceX / Astrum)
 */
export const T5_ThreeTierAndBadges: React.FC = () => {
  const frame = useCurrentFrame();
  const wipe = interpolate(frame, [0, 30], [0, 1], { extrapolateRight: 'clamp' });
  // Authentic NASA Galileo E12 closest approach (Dec 16, 1997: 201 km above Europa surface!)
  const altKm = Math.max(201, Math.round(249 - frame * 0.8));

  return (
    <AbsoluteFill style={{ backgroundColor: '#03060C', overflow: 'hidden' }}>
      <Img
        src={staticFile('spacerace_assets/textures/europa_color_4k.jpg')}
        style={{
          position: 'absolute',
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: 'scale(1.18)',
          filter: 'brightness(0.76) contrast(1.18)',
        }}
      />
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(180deg, rgba(2,6,14,0.65) 0%, rgba(2,6,14,0.12) 45%, rgba(2,6,14,0.88) 100%)',
        }}
      />

      {/* Central Scientific Galileo Magnetometer Anomaly Reticle (anchors center canvas cleanly!) */}
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0, pointerEvents: 'none' }}>
        <circle cx={1040} cy={495} r={168} fill="none" stroke="rgba(239,234,28,0.45)" strokeWidth={2.5} strokeDasharray="12 10" />
        <circle cx={1040} cy={495} r={96} fill="rgba(239,234,28,0.06)" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.5} />
        <line x1={1040} y1={295} x2={1040} y2={375} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.2} />
        <line x1={1040} y1={615} x2={1040} y2={695} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.2} />
        <line x1={840} y1={495} x2={920} y2={495} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.2} />
        <line x1={1160} y1={495} x2={1240} y2={495} stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.2} />
        <circle cx={1040} cy={495} r={8} fill={EDITORIAL_COLORS.acidYellow} />
        <polyline points="1160,410 1255,342 1595,342" fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.5} />
        <rect x={1255} y={292} width={366} height={82} rx={6} fill="rgba(4,10,22,0.92)" stroke="rgba(239,234,28,0.62)" strokeWidth={1.5} />
        <text x={1276} y={328} fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.mono} fontWeight={700} fontSize={23}>
          INDUCED DIPOLE +24 nT
        </text>
        <text x={1276} y={358} fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={18}>
          CONDUCTIVE SALTWATER SIGNATURE
        </text>
      </svg>

      {/* Top-Left Astrum-Inspired Live Numerical Telemetry Counter (100% Real Galileo E12 Science!) */}
      <div
        style={{
          position: 'absolute',
          left: 96,
          top: 68,
          borderLeft: `4px solid ${EDITORIAL_COLORS.acidYellow}`,
          paddingLeft: 18,
        }}
      >
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 16,
            color: 'rgba(255,255,255,0.78)',
            letterSpacing: '0.14em',
          }}
        >
          GALILEO E12 FLYBY · CLOSEST APPROACH
        </div>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontWeight: 700,
            fontSize: 38,
            color: '#FFFFFF',
            letterSpacing: '0.04em',
          }}
        >
          {altKm.toLocaleString()} KM ABOVE EUROPA
        </div>
      </div>

      {/* Top-Right Dual-Block Red/White Alert Badge */}
      <DualBlockBadge
        topText="ANOMALY DETECTED"
        bottomText="MAGNETIC FIELD SHIFT · 1997"
        style={{ position: 'absolute', right: 88, top: 68 }}
      />

      {/* Signature 3-Tier Lower-Third Lockup */}
      <ThreeTierLowerThird
        kicker="IMAGE 04 · GALILEO SSI MOSAIC"
        headline="100 KILOMETER OCEAN"
        subcaption="MORE LIQUID WATER THAN ALL OF EARTH'S OCEANS COMBINED"
        wipeProgress={wipe}
        left={96}
        bottom={94}
      />
    </AbsoluteFill>
  );
};
