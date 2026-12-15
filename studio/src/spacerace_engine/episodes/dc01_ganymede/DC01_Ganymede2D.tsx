import React from 'react';
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { DC01_WORD_CUES } from './dc01WordCues';

const FONT_DISPLAY = "'Oswald', 'Barlow Condensed', 'Impact', sans-serif";
const FONT_SANS = "'Space Grotesk', 'Inter', sans-serif";
const FONT_MONO = "'JetBrains Mono', monospace";

const T = {
  spaceVoid: '#03050A',
  blueprintBg: '#06132B',
  blueprintGrid: 'rgba(88, 166, 255, 0.36)',
  scaleStageBg: '#1E38E8',
  scaleStageDeep: '#12229E',
  vintagePaperBg: '#EAE4D7',
};

function clamp01(v: number): number {
  return Math.max(0, Math.min(1, v));
}

function easeOut(t: number): number {
  const c = clamp01(t);
  return 1 - Math.pow(1 - c, 3);
}

/** 01. Word-Synced Planetary Diameter Ruler (24s = 576f) */
export const DC01_2D_01_PlanetScale24s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-01-PlanetScale24s'].cues;

  const camScale = interpolate(p, [0, 0.4, 0.8, 1], [1.14, 1.04, 1.0, 1.03]);
  const camX = interpolate(p, [0, 1], [40, -25]);

  const bodies = [
    { id: 'pluto', name: 'PLUTO', km: 2377, x: 290, r: 92, color: '#9DA8BE', tex: 'spacerace_assets/textures/nasa_pluto_sputnik_t8.jpg', enter: cues.pluto },
    { id: 'moon', name: "EARTH'S MOON", km: 3475, x: 640, r: 134, color: '#C9D0DC', tex: 'spacerace_assets/textures/nasa_lroc_color_2k.jpg', enter: cues.moon },
    { id: 'merc', name: 'MERCURY', km: 4879, x: 1085, r: 188, color: '#B4B9C4', tex: 'spacerace_assets/textures/planet_t1_mercury.png', enter: cues.mercury },
    { id: 'gan', name: 'GANYMEDE', km: 5268, x: 1580, r: 204, color: '#FFB800', tex: 'spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg', enter: cues.ganymede },
  ];

  const caliperP = easeOut((p - cues.caliper) / 0.12);
  const deltaOp = easeOut((p - (cues.caliper + 0.04)) / 0.10);

  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, ${T.scaleStageBg} 0%, ${T.scaleStageDeep} 100%)`, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ transform: `translateX(${camX}px) scale(${camScale})`, transformOrigin: '50% 58%' }}>
        <defs>
          <radialGradient id="sphereShade" cx="34%" cy="32%" r="68%">
            <stop offset="0%" stopColor="rgba(255,255,255,0.12)" />
            <stop offset="62%" stopColor="rgba(0,0,0,0.15)" />
            <stop offset="100%" stopColor="rgba(0,0,0,0.74)" />
          </radialGradient>
          {bodies.map((b) => {
            const prog = easeOut((p - b.enter) / 0.11);
            const curR = Math.max(1, b.r * prog);
            const cy = 890 - curR;
            return (
              <clipPath key={`cp-${b.id}`} id={`cp-${b.id}`}>
                <circle cx={b.x} cy={cy} r={curR} />
              </clipPath>
            );
          })}
        </defs>
        <line x1={120} y1={170} x2={120} y2={890} stroke="rgba(255,255,255,0.55)" strokeWidth={2} />
        {[0, 1500, 3000, 4500, 6000].map((val) => {
          const y = 890 - (val / 6000) * 690;
          return (
            <g key={val}>
              <line x1={106} y1={y} x2={132} y2={y} stroke="rgba(255,255,255,0.75)" strokeWidth={2} />
              <line x1={132} y1={y} x2={1820} y2={y} stroke="rgba(255,255,255,0.10)" strokeWidth={1} strokeDasharray="6 10" />
              <text x={96} y={y + 8} textAnchor="end" fill="#FFFFFF" fontFamily={FONT_MONO} fontSize={22} opacity={0.85}>
                {val === 0 ? '0' : `${(val / 1000).toFixed(1)}K`}
              </text>
            </g>
          );
        })}
        <text x={150} y={132} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={44} fontWeight={700} letterSpacing={2}>
          DIAMETER COMPARISON (KM)
        </text>
        {bodies.map((b) => {
          const prog = easeOut((p - b.enter) / 0.11);
          const curR = Math.max(1, b.r * prog);
          const cy = 890 - curR;
          const isHero = b.name === 'GANYMEDE';
          return (
            <g key={b.name} opacity={prog}>
              <image
                href={staticFile(b.tex)}
                x={b.x - curR * 1.15}
                y={cy - curR * 1.02}
                width={curR * 2.3}
                height={curR * 2.04}
                preserveAspectRatio="xMidYMid slice"
                clipPath={`url(#cp-${b.id})`}
              />
              <circle cx={b.x} cy={cy} r={curR} fill="url(#sphereShade)" stroke={b.color} strokeWidth={isHero ? 5 : 2.5} />
              <text x={b.x} y={945} textAnchor="middle" fill={isHero ? '#FFB800' : '#FFFFFF'} fontFamily={FONT_DISPLAY} fontSize={34} fontWeight={700}>
                {b.name}
              </text>
              <text x={b.x} y={986} textAnchor="middle" fill="#FFFFFF" fontFamily={FONT_MONO} fontSize={26} opacity={0.9}>
                {b.km.toLocaleString()} KM
              </text>
            </g>
          );
        })}
        {caliperP > 0.01 && (
          <g opacity={caliperP}>
            <line x1={1085} y1={890 - 376} x2={1085 + 540 * caliperP} y2={890 - 376} stroke="#FFFFFF" strokeWidth={2.5} strokeDasharray="10 8" />
            <line x1={1580} y1={890 - 408} x2={1580 + 180 * caliperP} y2={890 - 408} stroke="#FFB800" strokeWidth={3} />
            <line x1={1740} y1={890 - 408} x2={1740} y2={890 - 376} stroke="#FFB800" strokeWidth={4} />
          </g>
        )}
        <g opacity={deltaOp}>
          <text x={1580} y={395} textAnchor="middle" fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={54} fontWeight={700}>
            +389 KM WIDER THAN MERCURY
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** 02. Word-Synced Mass & Density Paradox Split (22s = 528f) */
export const DC01_2D_02_MassDensitySplit22s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-02-MassDensitySplit22s'].cues;

  const pBars = easeOut((p - cues.bars) / 0.18);
  const pMass = easeOut((p - cues.mass45) / 0.18);
  const pSplit = easeOut((p - cues.waterSplit) / 0.22);

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={110} y={132} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={48} fontWeight={700} letterSpacing={2}>
          THE DENSITY PARADOX: MERCURY VS GANYMEDE
        </text>
        <text x={110} y={178} fill="#18E0FF" fontFamily={FONT_MONO} fontSize={26}>
          +8% WIDER DIAMETER  |  ONLY 45% OF MERCURY'S MASS
        </text>

        {/* Left: Mercury Dense Iron Cannonball */}
        <g transform="translate(510, 560)" opacity={pBars}>
          <circle cx={0} cy={0} r={220} fill="#464E5C" stroke="#FFFFFF" strokeWidth={3} />
          <circle cx={0} cy={0} r={185 * pSplit} fill="#C86D3B" opacity={0.9} />
          <text x={0} y={-255} textAnchor="middle" fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={42} fontWeight={700}>
            MERCURY (5.43 G/CM3)
          </text>
          <text x={0} y={14} textAnchor="middle" fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={36} fontWeight={700} opacity={pSplit}>
            DENSE IRON CORE
          </text>
          <text x={0} y={275} textAnchor="middle" fill="#FFB800" fontFamily={FONT_MONO} fontSize={30}>
            100% BASELINE MASS
          </text>
        </g>

        {/* Right: Ganymede Half Water & Ice */}
        <g transform="translate(1410, 560)" opacity={pMass}>
          <circle cx={0} cy={0} r={238} fill="#18E0FF" fillOpacity={0.28} stroke="#FFB800" strokeWidth={4} />
          <circle cx={0} cy={0} r={168 * pSplit} fill="#4B5566" />
          <circle cx={0} cy={0} r={86 * pSplit} fill="#FF7A18" />
          <text x={0} y={-270} textAnchor="middle" fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={42} fontWeight={700}>
            GANYMEDE (1.94 G/CM3)
          </text>
          <text x={0} y={-190} textAnchor="middle" fill="#18E0FF" fontFamily={FONT_DISPLAY} fontSize={30} fontWeight={700} opacity={pSplit}>
            ~50% WATER & ICE
          </text>
          <text x={0} y={290} textAnchor="middle" fill="#18E0FF" fontFamily={FONT_MONO} fontSize={34} fontWeight={700}>
            ONLY 45% OF MERCURY'S MASS
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** 03. Word-Synced 1:2:4 Laplace Orbital Resonance (26s = 624f) */
export const DC01_2D_03_LaplaceResonance26s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-03-LaplaceResonance26s'].cues;

  const camZoom = interpolate(p, [0, 0.45, 1], [1.14, 1.0, 1.05]);
  const cx = 960;
  const cy = 540;
  const thetaGan = p * Math.PI * 2.5;
  const alignPulse = Math.pow(Math.max(0, Math.cos(thetaGan)), 10);

  const orbits = [
    { name: 'IO', period: '1.769 DAYS (4X)', r: 175, th: thetaGan * 4.0, color: '#FFB800', draw: easeOut((p - cues.io) / 0.16), dotR: 12 },
    { name: 'EUROPA', period: '3.551 DAYS (2X)', r: 285, th: thetaGan * 2.0, color: '#18E0FF', draw: easeOut((p - cues.eur) / 0.16), dotR: 14 },
    { name: 'GANYMEDE', period: '7.155 DAYS (1X)', r: 420, th: thetaGan, color: '#FFFFFF', draw: easeOut((p - cues.gan) / 0.16), dotR: 21 },
  ];

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ transform: `scale(${camZoom})`, transformOrigin: '50% 50%' }}>
        {Array.from({ length: 19 }).map((_, i) => (
          <line key={`v${i}`} x1={i * 108} y1={0} x2={i * 108} y2={1080} stroke={T.blueprintGrid} strokeWidth={1} opacity={0.26} />
        ))}
        {Array.from({ length: 11 }).map((_, i) => (
          <line key={`h${i}`} x1={0} y1={i * 108} x2={1920} y2={i * 108} stroke={T.blueprintGrid} strokeWidth={1} opacity={0.26} />
        ))}
        <text x={110} y={130} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={48} fontWeight={700} letterSpacing={2}>
          1 : 2 : 4 LAPLACE ORBITAL RESONANCE
        </text>
        <text x={110} y={176} fill="#18E0FF" fontFamily={FONT_MONO} fontSize={26}>
          GRAVITATIONAL TIDAL LOCK AROUND JUPITER
        </text>
        {alignPulse > 0.08 && p > cues.lock && (
          <line x1={cx} y1={cy} x2={cx + 465} y2={cy} stroke="#FFB800" strokeWidth={3.5} opacity={0.8 * alignPulse} strokeDasharray="8 6" />
        )}
        <circle cx={cx} cy={cy} r={66} fill="#C97E4A" stroke="#FFB800" strokeWidth={3} />
        <text x={cx} y={cy + 8} textAnchor="middle" fill="#03050A" fontFamily={FONT_DISPLAY} fontSize={24} fontWeight={700}>
          JUPITER
        </text>
        {orbits.map((o) => {
          const circ = 2 * Math.PI * o.r;
          const bx = cx + o.r * Math.cos(o.th);
          const by = cy + o.r * Math.sin(o.th);
          return (
            <g key={o.name}>
              <circle cx={cx} cy={cy} r={o.r} fill="none" stroke={o.color} strokeWidth={o.name === 'GANYMEDE' ? 3.5 : 2} strokeDasharray={circ} strokeDashoffset={circ * (1 - o.draw)} opacity={0.8} />
              {o.draw > 0.35 && (
                <g>
                  <circle cx={bx} cy={by} r={o.dotR} fill={o.color} />
                  <text x={bx + o.dotR + 14} y={by - 6} fill={o.color} fontFamily={FONT_DISPLAY} fontSize={30} fontWeight={700}>{o.name}</text>
                  <text x={bx + o.dotR + 14} y={by + 22} fill="#FFFFFF" fontFamily={FONT_MONO} fontSize={20} opacity={0.88}>{o.period}</text>
                </g>
              )}
            </g>
          );
        })}
        <text x={1800} y={920} textAnchor="end" fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={44} fontWeight={700}>
          1.07 MILLION KM
        </text>
        <text x={1800} y={962} textAnchor="end" fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={26} opacity={0.85}>
          GANYMEDE ORBITAL RADIUS
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/** 04. Word-Synced Two-Faced Terrain Split: 35% Galileo Regio vs 65% Uruk Sulcus (24s = 576f) */
export const DC01_2D_04_TerrainSplit24s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-04-TerrainSplit24s'].cues;

  const pDark = easeOut((p - cues.dark35) / 0.20);
  const pBright = easeOut((p - cues.bright65) / 0.20);
  const pRidge = easeOut((p - cues.ridges700m) / 0.18);

  return (
    <AbsoluteFill style={{ backgroundColor: T.spaceVoid, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={110} y={134} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={50} fontWeight={700} letterSpacing={2}>
          TWO COMPLETELY DIFFERENT WORLDS ON ONE CRUST
        </text>

        {/* Horizontal 35% / 65% surface split bar */}
        <rect x={110} y={240} width={595 * pDark} height={95} fill="#5C4C3E" />
        <rect x={705} y={240} width={1105 * pBright} height={95} fill="#18E0FF" fillOpacity={0.85} />

        <text x={130} y={302} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={42} fontWeight={700} opacity={pDark}>
          35% DARK ANCIENT CLAY (4B YRS)
        </text>
        <text x={735} y={302} fill="#03050A" fontFamily={FONT_DISPLAY} fontSize={42} fontWeight={700} opacity={pBright}>
          65% BRIGHT GROOVED ICE (URUK SULCUS)
        </text>

        {/* Tectonic rift extension schematic below */}
        <g transform="translate(110, 440)" opacity={pRidge}>
          <path d="M 0 360 L 420 360 L 460 220 L 580 220 L 620 340 L 760 340 L 800 180 L 940 180 L 980 350 L 1140 350 L 1190 210 L 1340 210 L 1390 360 L 1700 360" fill="none" stroke="#18E0FF" strokeWidth={5} />
          <line x1={800} y1={180} x2={800} y2={350} stroke="#FFB800" strokeWidth={3} strokeDasharray="8 6" />
          <text x={825} y={272} fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={44} fontWeight={700}>
            700 METER TECTONIC ICE RIDGES
          </text>
          <text x={0} y={440} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={30} opacity={0.9}>
            INTERNAL EXTENSION RIPPED ANCIENT CRUST APART AND FLOODED SEAMS WITH FRESH SLUSHY ICE
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** 05. Word-Synced 7,800 km Impact Furrow Map (26s = 624f) */
export const DC01_2D_05_ImpactFurrowMap26s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-05-ImpactFurrowMap26s'].cues;

  const panX = interpolate(p, [0, 1], [40, -60]);
  const zoom = interpolate(p, [0, 1], [1.05, 1.18]);
  const ringP = easeOut((p - cues.arcs) / 0.30);
  const dinoP = easeOut((p - cues.dino30x) / 0.16);
  const scarP = easeOut((p - cues.scar7800) / 0.16);

  return (
    <AbsoluteFill style={{ backgroundColor: '#03050A', overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translateX(${panX}px) scale(${zoom})`, opacity: 0.60 }}>
        <Img src={staticFile('spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(3,5,10,0.78) 0%, rgba(3,5,10,0.20) 45%, rgba(3,5,10,0.85) 100%)' }} />
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0 }}>
        {[140, 260, 390, 530, 680].map((r, i) => {
          const arcLen = 2 * Math.PI * r;
          const rp = easeOut((ringP - i * 0.08) / 0.55);
          return (
            <circle key={r} cx={980} cy={530} r={r} fill="none" stroke={i % 2 === 0 ? '#FFB800' : '#18E0FF'} strokeWidth={i === 4 ? 4 : 2.5} strokeDasharray={arcLen} strokeDashoffset={arcLen * (1 - rp)} opacity={0.82} />
          );
        })}
        <circle cx={980} cy={530} r={14} fill="#FF2A54" opacity={ringP} />
        <text x={110} y={134} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={50} fontWeight={700} letterSpacing={2}>
          7,800 KM MULTI-RING IMPACT SCAR
        </text>
        <text x={110} y={180} fill="#FFB800" fontFamily={FONT_MONO} fontSize={26}>
          HIRATA ET AL. (2020)  |  LARGEST IMPACT STRUCTURE IN THE SOLAR SYSTEM
        </text>
        <g opacity={dinoP}>
          <circle cx={260} cy={780} r={84} fill="rgba(255, 42, 84, 0.35)" stroke="#FF2A54" strokeWidth={3} />
          <circle cx={400} cy={836} r={8} fill="#FFFFFF" />
          <text x={260} y={910} textAnchor="middle" fill="#FF2A54" fontFamily={FONT_DISPLAY} fontSize={32} fontWeight={700}>
            300 KM IMPACTOR (30X CHICXULUB)
          </text>
        </g>
        <g opacity={scarP}>
          <line x1={980} y1={530} x2={1320} y2={310} stroke="#FFB800" strokeWidth={2.5} />
          <text x={1336} y={302} fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={38} fontWeight={700}>
            GALILEO REGIO FURROWS
          </text>
          <text x={1336} y={346} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={26}>
            CONCENTRIC RINGS SPANNING 7,800 KM
          </text>
        </g>
        <text x={110} y={1025} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={20} opacity={0.65}>
          Mosaic: NASA / JPL-Caltech / USGS Astrogeology
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/** 06. Word-Synced 3D-Tilted 1996 Nature Paper Camera Sweep + Live Highlighter & Plasma Oscilloscope (2D-06) */
export const DC01_2D_06_Galileo1996WorldShift28s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-06-Galileo1996WorldShift28s'].cues;

  const highlight1 = easeOut((p - cues.kivelson) / 0.14);
  const highlight2 = easeOut((p - cues.gurnett) / 0.14);
  const waveActive = p >= cues.plasmaStart && p <= cues.plasmaEnd;

  // Authentic Space Race 2D-06 3D perspective document sweep
  const rotX = interpolate(p, [0, 0.5, 1], [10.5, 6.5, 3.5]);
  const rotY = interpolate(p, [0, 0.5, 1], [-8.0, -3.5, 1.5]);
  const rotZ = interpolate(p, [0, 1], [-1.6, 0.4]);
  const camY = interpolate(p, [0, 0.55, 1], [35, -18, -55]);
  const camScale = interpolate(p, [0, 0.5, 1], [1.04, 1.09, 1.05]);

  const wavePath = React.useMemo(() => {
    const pts: string[] = [];
    for (let i = 0; i <= 140; i++) {
      const x = 140 + (i / 140) * 1640;
      const t = i * 0.25 + frame * 0.58;
      const amp = waveActive ? (52 + 40 * Math.sin(i * 0.15 + frame * 0.22)) : 5;
      const y = 805 + amp * Math.sin(t) * Math.cos(t * 0.37);
      pts.push(`${i === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`);
    }
    return pts.join(' ');
  }, [frame, waveActive]);

  return (
    <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 45%, #D4CEC0 0%, #B4ADA0 100%)', overflow: 'hidden', perspective: '1400px' }}>
      <div
        style={{
          width: 1920,
          height: 1080,
          backgroundColor: T.vintagePaperBg,
          boxShadow: '0 42px 95px rgba(12, 10, 8, 0.36)',
          transform: `translateY(${camY}px) scale(${camScale}) rotateX(${rotX}deg) rotateY(${rotY}deg) rotateZ(${rotZ}deg)`,
          transformOrigin: '50% 48%',
        }}
      >
        <svg width={1920} height={1080} viewBox="0 0 1920 1080">
          <line x1={110} y1={95} x2={110} y2={965} stroke="#181512" strokeWidth={3} />
          <text x={148} y={145} fill="#524B42" fontFamily={FONT_MONO} fontSize={26} fontWeight={700} letterSpacing={2}>
            NATURE  |  VOL. 384  |  12 DECEMBER 1996  |  GALILEO G1 FLYBY (835 KM)
          </text>
          <text x={148} y={228} fill="#181512" fontFamily={FONT_DISPLAY} fontSize={64} fontWeight={700} letterSpacing={1.5}>
            DISCOVERY OF GANYMEDE&apos;S MAGNETIC FIELD
          </text>
          <text x={148} y={322} fill="#181512" fontFamily={FONT_SANS} fontSize={32} fontWeight={700}>
            Kivelson, M. G. et al. (1996) - Nature 384, 537-541
          </text>
          <rect x={142} y={348} width={1210 * highlight1} height={50} fill="rgba(255, 42, 84, 0.28)" />
          <text x={148} y={384} fill="#181512" fontFamily={FONT_SANS} fontSize={30}>
            Intrinsic equatorial dipole measured at ~750 nanoteslas (3x Mercury&apos;s surface field).
          </text>
          <text x={148} y={482} fill="#181512" fontFamily={FONT_SANS} fontSize={32} fontWeight={700}>
            Gurnett, D. A. et al. (1996) - Nature 384, 535-537
          </text>
          <rect x={142} y={508} width={1290 * highlight2} height={50} fill="rgba(255, 184, 0, 0.42)" />
          <text x={148} y={544} fill="#181512" fontFamily={FONT_SANS} fontSize={30}>
            Plasma Wave Subsystem (PWS) recorded intense magnetopause radio emissions.
          </text>
          <line x1={140} y1={805} x2={1780} y2={805} stroke="rgba(24,21,18,0.25)" strokeWidth={2} />
          <path d={wavePath} fill="none" stroke={waveActive ? '#1E38E8' : '#181512'} strokeWidth={5} />
          <text x={148} y={675} fill={waveActive ? '#1E38E8' : '#524B42'} fontFamily={FONT_DISPLAY} fontSize={40} fontWeight={700} letterSpacing={1.5}>
            {waveActive ? 'REAL NASA PLASMA-WAVE MAGNETOPAUSE AUDIO (LIVE)' : 'GALILEO PWS MAGNETOPAUSE TELEMETRY'}
          </text>
          <text x={148} y={965} fill="#524B42" fontFamily={FONT_MONO} fontSize={22}>
            Audio Credit: NASA / JPL-Caltech / SwRI / University of Iowa
          </text>
        </svg>
      </div>
    </AbsoluteFill>
  );
};

/** 07. Word-Synced 700km Liquid-Iron Core & "Iron Snow" Dynamo (22s = 528f) */
export const DC01_2D_07_IronSnowDynamo22s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-07-IronSnowDynamo22s'].cues;

  const pCore = easeOut((p - cues.core700) / 0.16);
  const pSnow = easeOut((p - cues.ironSnow) / 0.18);
  const pLoops = easeOut((p - cues.dynamoLoops) / 0.18);
  const cx = 640;
  const cy = 560;

  return (
    <AbsoluteFill style={{ backgroundColor: T.spaceVoid, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={110} y={132} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={48} fontWeight={700} letterSpacing={2}>
          INSIDE THE 700 KM LIQUID-IRON DYNAMO CORE
        </text>
        <text x={110} y={178} fill="#FFB800" fontFamily={FONT_MONO} fontSize={26}>
          HOW A FROZEN MOON GENERATES A 750 NANOTESLA MAGNETIC SHIELD
        </text>

        <circle cx={cx} cy={cy} r={340} fill="none" stroke="rgba(255,255,255,0.28)" strokeWidth={3} />
        <circle cx={cx} cy={cy} r={220 * pCore} fill="rgba(255, 122, 24, 0.25)" stroke="#FF7A18" strokeWidth={4} />
        <circle cx={cx} cy={cy} r={110 * pCore} fill="#FFB800" opacity={0.85} />

        {/* Falling "iron snow" flakes sinking toward core center */}
        {pSnow > 0.01 && Array.from({ length: 18 }).map((_, i) => {
          const ang = (i / 18) * Math.PI * 2;
          const fall = ((p * 2.5 + i * 0.13) % 1.0);
          const rr = 210 - fall * 95;
          return <circle key={i} cx={cx + rr * Math.cos(ang)} cy={cy + rr * Math.sin(ang)} r={5} fill="#FFFFFF" opacity={0.85 * pSnow * (1 - fall)} />;
        })}

        {/* Animated dipole convection arcs */}
        {pLoops > 0.01 && [1, -1].map((side) => (
          <ellipse key={side} cx={cx + side * 240} cy={cy} rx={165} ry={285} fill="none" stroke="#18E0FF" strokeWidth={3.5} strokeDasharray="12 10" strokeDashoffset={-frame * 3} opacity={0.85 * pLoops} />
        ))}

        <g transform="translate(1150, 340)">
          <text x={0} y={0} fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={42} fontWeight={700} opacity={pCore}>
            1. 700 KM IRON-SULFIDE CORE
          </text>
          <text x={0} y={42} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={26} opacity={0.88 * pCore}>
            FULLY DIFFERENTIATED METALLIC ENGINE
          </text>
          <text x={0} y={145} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={42} fontWeight={700} opacity={pSnow}>
            2. CRYSTALLIZING "IRON SNOW"
          </text>
          <text x={0} y={187} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={26} opacity={0.88 * pSnow}>
            HEAVY IRON CRYSTALS SINK AND STIR CONVECTION
          </text>
          <text x={0} y={290} fill="#18E0FF" fontFamily={FONT_DISPLAY} fontSize={42} fontWeight={700} opacity={pLoops}>
            3. ACTIVE PLANETARY DYNAMO
          </text>
          <text x={0} y={332} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={26} opacity={0.88 * pLoops}>
            PERMANENT 750 nT SHIELD + POLAR UV AURORAS
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** 08. Word-Synced Hubble STIS UV Aurora Rocking Physics (26s = 624f) */
export const DC01_2D_08_AuroraRocking26s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-08-AuroraRocking26s'].cues;

  const osc = Math.sin(p * Math.PI * 7);
  const expectedDeg = 6.0 * osc;
  const observedDeg = 2.0 * osc;
  const pSix = easeOut((p - cues.sixDeg) / 0.14);
  const pTwo = easeOut((p - cues.twoDeg) / 0.14);
  const pBrake = easeOut((p - cues.oceanBrake) / 0.16);

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={110} y={132} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={48} fontWeight={700} letterSpacing={2}>
          HUBBLE SPACE TELESCOPE AURORA TEST (SAUR ET AL. 2015)
        </text>
        <text x={110} y={178} fill="#18E0FF" fontFamily={FONT_MONO} fontSize={26}>
          JUPITER'S 10-HOUR MAGNETIC SWEEP  |  7-HOUR HUBBLE STIS UV TRACKING
        </text>
        <g transform="translate(520, 560)" opacity={pSix}>
          <circle cx={0} cy={0} r={210} fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.45)" strokeWidth={3} />
          <g transform={`rotate(${expectedDeg * 3.0})`}>
            <ellipse cx={0} cy={-160} rx={122} ry={28} fill="none" stroke="#FF2A54" strokeWidth={6} strokeDasharray="12 8" />
            <ellipse cx={0} cy={160} rx={122} ry={28} fill="none" stroke="#FF2A54" strokeWidth={6} strokeDasharray="12 8" />
            <line x1={0} y1={-255} x2={0} y2={255} stroke="#FF2A54" strokeWidth={2.5} opacity={0.75} />
          </g>
          <text x={0} y={-285} textAnchor="middle" fill="#FF2A54" fontFamily={FONT_DISPLAY} fontSize={44} fontWeight={700}>
            SOLID ICE MODEL: 6.0 DEG
          </text>
          <text x={0} y={295} textAnchor="middle" fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={26} opacity={0.85}>
            NO CONDUCTIVE OCEAN TO BRAKE FIELD
          </text>
        </g>
        <g transform="translate(1400, 560)" opacity={pTwo}>
          <circle cx={0} cy={0} r={210} fill="rgba(255,255,255,0.06)" stroke="#FFFFFF" strokeWidth={3} />
          <circle cx={0} cy={0} r={175} fill="rgba(24, 224, 255, 0.25)" stroke="#18E0FF" strokeWidth={5} opacity={pBrake} />
          <g transform={`rotate(${observedDeg * 3.0})`}>
            <ellipse cx={0} cy={-160} rx={122} ry={28} fill="none" stroke="#18E0FF" strokeWidth={7} />
            <ellipse cx={0} cy={160} rx={122} ry={28} fill="none" stroke="#18E0FF" strokeWidth={7} />
            <line x1={0} y1={-255} x2={0} y2={255} stroke="#18E0FF" strokeWidth={2.5} opacity={0.85} />
          </g>
          <text x={0} y={-285} textAnchor="middle" fill="#18E0FF" fontFamily={FONT_DISPLAY} fontSize={44} fontWeight={700}>
            HUBBLE MEASURED: 2.0 DEG
          </text>
          <text x={0} y={295} textAnchor="middle" fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={34} fontWeight={700} opacity={pBrake}>
            INDUCED COUNTER-FIELD = 100 KM SALTWATER OCEAN
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** 09. Word-Synced Ocean Depth & Volume Bars (22s = 528f) */
export const DC01_2D_09_OceanVolumeBars22s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-09-OceanVolumeBars22s'].cues;

  const bars = [
    { label: 'ALL EARTH OCEANS', val: '1.33B KM3', h: 120, color: '#8FA8C8', enter: cues.earthBar },
    { label: 'EUROPA (EST.)', val: '2.60B KM3', h: 235, color: '#18E0FF', enter: (cues.earthBar + cues.ganBar) * 0.5 },
    { label: 'GANYMEDE HYDROSPHERE', val: '6B - 15B KM3', h: 590, color: '#FFB800', enter: cues.ganBar },
  ];

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={120} y={135} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={50} fontWeight={700} letterSpacing={2}>
          LIQUID WATER VOLUME COMPARISON
        </text>
        <text x={120} y={182} fill="#18E0FF" fontFamily={FONT_MONO} fontSize={26} opacity={easeOut((p - cues.depth100) / 0.14)}>
          100 KM DEEP (10X MARIANA TRENCH)  |  UNDER 150 KM ICE CRUST
        </text>
        <line x1={120} y1={860} x2={1800} y2={860} stroke="rgba(255,255,255,0.65)" strokeWidth={3} />
        {bars.map((b, i) => {
          const x = 310 + i * 520;
          const prog = easeOut((p - b.enter) / 0.22);
          const curH = b.h * prog;
          return (
            <g key={b.label}>
              <rect x={x} y={860 - curH} width={260} height={curH} fill={b.color} opacity={0.9} />
              <text x={x + 130} y={860 - curH - 22} textAnchor="middle" fill={b.color} fontFamily={FONT_DISPLAY} fontSize={44} fontWeight={700} opacity={prog}>
                {b.val}
              </text>
              <text x={x + 130} y={918} textAnchor="middle" fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={32} fontWeight={700}>
                {b.label}
              </text>
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** 10. Word-Synced Sinking High-Pressure Ice Phase Diagram (24s = 576f) */
export const DC01_2D_10_SinkingIcePhase24s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-10-SinkingIcePhase24s'].cues;

  const pGpa = easeOut((p - cues.gpa15) / 0.18);
  const pSink = easeOut((p - cues.sinkingIce) / 0.18);
  const pSalt = easeOut((p - cues.saltFlip) / 0.18);

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={110} y={132} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={48} fontWeight={700} letterSpacing={2}>
          CRUSHING PRESSURE: WHY ICE SINKS ON GANYMEDE
        </text>
        <text x={110} y={178} fill="#FFB800" fontFamily={FONT_MONO} fontSize={26} opacity={pGpa}>
          SEAFLOOR PRESSURE EXCEEDS 1.5 GIGAPASCALS (15,000 EARTH ATMOSPHERES)
        </text>

        {/* Pressure depth axis */}
        <line x1={220} y1={260} x2={220} y2={880} stroke="#FFFFFF" strokeWidth={3} />
        <text x={196} y={275} textAnchor="end" fill="#FFFFFF" fontFamily={FONT_MONO} fontSize={24}>0 MPa</text>
        <text x={196} y={500} textAnchor="end" fill="#18E0FF" fontFamily={FONT_MONO} fontSize={24}>200 MPa</text>
        <text x={196} y={875} textAnchor="end" fill="#FF2A54" fontFamily={FONT_MONO} fontSize={24}>1.5 GPa</text>

        {/* Phase bands */}
        <rect x={260} y={260} width={680 * pGpa} height={210} fill="rgba(217, 228, 242, 0.22)" stroke="#FFFFFF" strokeWidth={2} />
        <text x={300} y={355} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={40} fontWeight={700} opacity={pGpa}>
          ORDINARY ICE I (0.92 G/CM3)
        </text>
        <text x={300} y={405} fill="#18E0FF" fontFamily={FONT_SANS} fontSize={26} opacity={pGpa}>
          FLOATS ON LIQUID WATER
        </text>

        <rect x={260} y={500} width={680 * pSink} height={380} fill="rgba(255, 42, 84, 0.18)" stroke="#FF2A54" strokeWidth={3} />
        <text x={300} y={620} fill="#FF2A54" fontFamily={FONT_DISPLAY} fontSize={46} fontWeight={700} opacity={pSink}>
          ICE III, ICE V & ICE VI
        </text>
        <text x={300} y={675} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={28} opacity={pSink}>
          ULTRA-DENSE CRYSTALS (1.16 - 1.31 G/CM3)
        </text>
        <text x={300} y={735} fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={38} fontWeight={700} opacity={pSink}>
          HEAVIER THAN WATER -&gt; SINKS LIKE STONE
        </text>

        {/* Right: Vance 2014 MgSO4 Salt Flip */}
        <g transform="translate(1060, 320)" opacity={pSalt}>
          <text x={0} y={0} fill="#18E0FF" fontFamily={FONT_DISPLAY} fontSize={44} fontWeight={700}>
            VANCE ET AL. (2014) SALT FLIP
          </text>
          <text x={0} y={55} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={28}>
            DISSOLVED MAGNESIUM SULFATE MAKES
          </text>
          <text x={0} y={96} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={28}>
            BRINE DENSER THAN NEWLY FORMED ICE III:
          </text>
          <text x={0} y={190} fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={42} fontWeight={700}>
            ICE III FLOATS UP  |  HEAVY BRINE SINKS
          </text>
          <text x={0} y={248} fill="#18E0FF" fontFamily={FONT_MONO} fontSize={26}>
            CREATING STACKED OCEANS TOUCHING BARE ROCK
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** 11. Word-Synced 6-Layer Club-Sandwich Cutaway (26s = 624f) */
export const DC01_2D_11_ClubSandwichCutaway26s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-11-ClubSandwichCutaway26s'].cues;

  const camScale = interpolate(p, [0, 0.5, 1], [1.0, 1.07, 1.01]);
  const cx = 610;
  const cy = 545;

  const layers = [
    { r: 400, fill: '#D9E4F2', label: '1. ICE I CRUST (~150 KM)', sub: 'FLOATING CRYOGENIC SHELL', enter: cues.layers, yTxt: 215, accent: '#FFFFFF' },
    { r: 345, fill: '#1E38E8', label: '2. UPPER SALTWATER OCEAN', sub: 'CONDUCTIVE BRINE LAYER', enter: cues.layers + 0.08, yTxt: 325, accent: '#18E0FF' },
    { r: 292, fill: '#88C8E8', label: '3. HIGH-PRESSURE ICE III', sub: '> 200 MPa (BUOYANCY FLIP)', enter: cues.layers + 0.16, yTxt: 435, accent: '#9EE8FF' },
    { r: 245, fill: '#0A74DA', label: '4. DEEP BRINE OCEAN', sub: 'STACKED LIQUID LAYER', enter: cues.layers + 0.24, yTxt: 545, accent: '#18E0FF' },
    { r: 198, fill: '#5B6A82', label: '5. WARM SEA ON BARE ROCK', sub: 'HYDROTHERMAL SILICATE CONTACT', enter: cues.rockContact, yTxt: 655, accent: '#FFB800' },
    { r: 112, fill: '#FF7A18', label: '6. LIQUID-IRON DYNAMO CORE', sub: '~700 KM RADIUS (750 nT SHIELD)', enter: cues.rockContact + 0.08, yTxt: 765, accent: '#FFB800' },
  ];

  const pPillars = easeOut((p - cues.fourPillars) / 0.14);

  return (
    <AbsoluteFill style={{ background: 'radial-gradient(circle at 38% 52%, #091B3A 0%, #03050A 75%)', overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ transform: `scale(${camScale})`, transformOrigin: '42% 52%' }}>
        <defs>
          <radialGradient id="coreGlow" cx="42%" cy="40%" r="60%">
            <stop offset="0%" stopColor="#FFF0A8" />
            <stop offset="55%" stopColor="#FF921C" />
            <stop offset="100%" stopColor="#C43C00" />
          </radialGradient>
          <radialGradient id="layer3d" cx="35%" cy="32%" r="70%">
            <stop offset="0%" stopColor="rgba(255,255,255,0.16)" />
            <stop offset="70%" stopColor="rgba(0,0,0,0.08)" />
            <stop offset="100%" stopColor="rgba(0,0,0,0.42)" />
          </radialGradient>
        </defs>
        <text x={110} y={118} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={46} fontWeight={700} letterSpacing={2}>
          GANYMEDE &quot;CLUB SANDWICH&quot; INTERIOR (VANCE ET AL. 2014)
        </text>
        {layers.map((l, idx) => {
          const op = easeOut((p - l.enter) / 0.11);
          const isCore = idx === layers.length - 1;
          return (
            <g key={l.label} opacity={op}>
              <circle cx={cx} cy={cy} r={l.r} fill={isCore ? 'url(#coreGlow)' : l.fill} stroke="rgba(255,255,255,0.34)" strokeWidth={2.5} />
              {!isCore && <circle cx={cx} cy={cy} r={l.r} fill="url(#layer3d)" />}
              <line x1={cx + l.r * 0.72} y1={l.yTxt} x2={1125} y2={l.yTxt} stroke={l.accent} strokeWidth={2} strokeDasharray="6 6" opacity={0.85} />
              <circle cx={cx + l.r * 0.72} cy={l.yTxt} r={6} fill={l.accent} />
              <text x={1148} y={l.yTxt + 8} fill={l.accent} fontFamily={FONT_DISPLAY} fontSize={34} fontWeight={700}>{l.label}</text>
              <text x={1148} y={l.yTxt + 36} fill="#FFFFFF" fontFamily={FONT_MONO} fontSize={20} opacity={0.85}>{l.sub}</text>
            </g>
          );
        })}
        <text x={1148} y={910} fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={36} fontWeight={700} opacity={pPillars}>
          WATER  |  HEAT  |  BARE ROCK  |  MAGNETIC SHIELD
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/** 12. Word-Synced ESA JUICE 2034 Permanent Orbit Scoreboard (24s = 576f) */
export const DC01_2D_12_JuiceMissionTimeline24s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const cues = DC01_WORD_CUES['DC01-2D-12-JuiceMissionTimeline24s'].cues;

  const rows = [
    { year: '1979', mission: 'VOYAGER 1 & 2', detail: 'FIRST HIGH-SPEED FLYBY IMAGES', active: false, enter: 0.04 },
    { year: '1996', mission: 'NASA GALILEO (G1)', detail: '835 KM FLYBY  |  750 nT MAGNETOSPHERE', active: false, enter: 0.14 },
    { year: '2021', mission: 'NASA JUNO (PJ34)', detail: '1,038 KM FLYBY  |  JIRAM SALTS + HUBBLE H2O VAPOR', active: false, enter: 0.24 },
    { year: '2023', mission: 'ESA JUICE LAUNCH', detail: '6,000 KG SPACECRAFT  |  ARRIVES JUPITER JULY 2031', active: false, enter: cues.launch2023 },
    { year: '2034', mission: 'PERMANENT ORBIT', detail: 'FIRST MOON ORBITER IN HISTORY (200 KM, 9 KM RIME RADAR)', active: true, enter: cues.orbit2034 },
  ];

  const spotP = easeOut((p - cues.rime9km) / 0.16);

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={120} y={138} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={50} fontWeight={700} letterSpacing={2}>
          EXPLORATION TIMELINE: GANYMEDE
        </text>
        <line x1={120} y1={170} x2={1800} y2={170} stroke="rgba(255,255,255,0.28)" strokeWidth={2} />
        {rows.map((r, i) => {
          const y = 275 + i * 145;
          const enter = easeOut((p - r.enter) / 0.14);
          const dim = r.active ? 1.0 : interpolate(spotP, [0, 1], [0.85, 0.30]);
          const col = r.active ? '#FFB800' : '#FFFFFF';
          return (
            <g key={r.mission} opacity={enter * dim}>
              <text x={120} y={y} fill={r.active ? '#18E0FF' : '#9EB4D4'} fontFamily={FONT_MONO} fontSize={40} fontWeight={700}>{r.year}</text>
              <text x={320} y={y} fill={col} fontFamily={FONT_DISPLAY} fontSize={46} fontWeight={700}>{r.mission}</text>
              <text x={790} y={y - 4} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={28} opacity={0.92}>{r.detail}</text>
              <line x1={120} y1={y + 42} x2={1800} y2={y + 42} stroke={r.active ? '#FFB800' : 'rgba(255,255,255,0.16)'} strokeWidth={r.active ? 3 : 1} />
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
