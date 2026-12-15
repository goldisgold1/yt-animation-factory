import React from 'react';
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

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

function easeOutCubic(t: number): number {
  const c = clamp01(t);
  return 1 - Math.pow(1 - c, 3);
}

/** 1. Live-Rescaling Planetary Diameter Comparison Stage (18s = 432f) */
export const DC01_2D_PlanetScale18s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);

  const camScale = interpolate(p, [0, 0.35, 0.72, 1], [1.14, 1.04, 1.0, 1.03]);
  const camX = interpolate(p, [0, 1], [35, -25]);

  const bodies = [
    { name: 'PLUTO', km: 2377, x: 290, r: 92, color: '#9DA8BE', enter: 0.04 },
    { name: "EARTH'S MOON", km: 3475, x: 640, r: 134, color: '#C9D0DC', enter: 0.16 },
    { name: 'MERCURY', km: 4879, x: 1085, r: 188, color: '#B4B9C4', enter: 0.32 },
    { name: 'GANYMEDE', km: 5268, x: 1580, r: 204, color: '#FFB800', enter: 0.50 },
  ];

  const caliperP = easeOutCubic((p - 0.64) / 0.18);
  const deltaOp = easeOutCubic((p - 0.72) / 0.12);

  return (
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, ${T.scaleStageBg} 0%, ${T.scaleStageDeep} 100%)`, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ transform: `translateX(${camX}px) scale(${camScale})`, transformOrigin: '50% 58%' }}>
        {/* Clean vertical scale ruler on left */}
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
          const prog = easeOutCubic((p - b.enter) / 0.14);
          const curR = b.r * prog;
          const cy = 890 - curR;
          const isHero = b.name === 'GANYMEDE';
          return (
            <g key={b.name} opacity={prog}>
              <circle
                cx={b.x}
                cy={cy}
                r={Math.max(1, curR)}
                fill={isHero ? 'rgba(255, 184, 0, 0.22)' : 'rgba(255,255,255,0.12)'}
                stroke={b.color}
                strokeWidth={isHero ? 5 : 3}
              />
              <text x={b.x} y={945} textAnchor="middle" fill={isHero ? '#FFB800' : '#FFFFFF'} fontFamily={FONT_DISPLAY} fontSize={34} fontWeight={700} letterSpacing={1.5}>
                {b.name}
              </text>
              <text x={b.x} y={986} textAnchor="middle" fill="#FFFFFF" fontFamily={FONT_MONO} fontSize={26} opacity={0.9}>
                {b.km.toLocaleString()} KM
              </text>
            </g>
          );
        })}

        {/* Animated dashed caliper sweep comparing Mercury top vs Ganymede top */}
        {caliperP > 0.01 && (
          <g opacity={caliperP}>
            <line x1={1085} y1={890 - 376} x2={1085 + 540 * caliperP} y2={890 - 376} stroke="#FFFFFF" strokeWidth={2.5} strokeDasharray="10 8" />
            <line x1={1580} y1={890 - 408} x2={1580 + 180 * caliperP} y2={890 - 408} stroke="#FFB800" strokeWidth={3} />
            <line x1={1740} y1={890 - 408} x2={1740} y2={890 - 376} stroke="#FFB800" strokeWidth={4} />
          </g>
        )}

        <g opacity={deltaOp}>
          <text x={1580} y={395} textAnchor="middle" fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={54} fontWeight={700} letterSpacing={2}>
            +389 KM WIDER THAN MERCURY
          </text>
          <text x={1580} y={442} textAnchor="middle" fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={28} opacity={0.9}>
            ONLY 45% OF MERCURY'S MASS (HALF WATER & ICE)
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** 2. Continuous Top-Down 1:2:4 Laplace Orbital Resonance System (18s = 432f) */
export const DC01_2D_LaplaceResonance18s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);

  const camZoom = interpolate(p, [0, 0.45, 1], [1.18, 1.0, 1.06]);
  const cx = 960;
  const cy = 540;
  const draw1 = easeOutCubic(p / 0.22);
  const draw2 = easeOutCubic((p - 0.12) / 0.22);
  const draw3 = easeOutCubic((p - 0.24) / 0.22);

  // Exact 4 : 2 : 1 angular velocity ratio
  const thetaGan = p * Math.PI * 2.0;
  const thetaEur = thetaGan * 2.0;
  const thetaIo = thetaGan * 4.0;

  const orbits = [
    { name: 'IO', period: '1.77 DAYS (4X)', r: 175, th: thetaIo, color: '#FFB800', draw: draw1, dotR: 12 },
    { name: 'EUROPA', period: '3.55 DAYS (2X)', r: 285, th: thetaEur, color: '#18E0FF', draw: draw2, dotR: 14 },
    { name: 'GANYMEDE', period: '7.15 DAYS (1X)', r: 420, th: thetaGan, color: '#FFFFFF', draw: draw3, dotR: 21 },
  ];

  const alignPulse = Math.pow(Math.max(0, Math.cos(thetaGan)), 10);

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ transform: `scale(${camZoom})`, transformOrigin: '50% 50%' }}>
        {/* Clean subtle blueprint grid */}
        {Array.from({ length: 19 }).map((_, i) => (
          <line key={`v${i}`} x1={i * 108} y1={0} x2={i * 108} y2={1080} stroke={T.blueprintGrid} strokeWidth={1} opacity={0.28} />
        ))}
        {Array.from({ length: 11 }).map((_, i) => (
          <line key={`h${i}`} x1={0} y1={i * 108} x2={1920} y2={i * 108} stroke={T.blueprintGrid} strokeWidth={1} opacity={0.28} />
        ))}

        {/* Bare top-left header */}
        <text x={110} y={130} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={48} fontWeight={700} letterSpacing={2}>
          1 : 2 : 4 LAPLACE ORBITAL RESONANCE
        </text>
        <text x={110} y={175} fill="#18E0FF" fontFamily={FONT_MONO} fontSize={26} opacity={0.9}>
          GRAVITATIONAL TIDAL LOCK AROUND JUPITER
        </text>

        {/* Alignment laser line when moons align */}
        {alignPulse > 0.08 && (
          <line x1={cx} y1={cy} x2={cx + 460} y2={cy} stroke="#FFB800" strokeWidth={3} opacity={0.7 * alignPulse} strokeDasharray="8 6" />
        )}

        {/* Jupiter central sphere */}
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
              <circle
                cx={cx}
                cy={cy}
                r={o.r}
                fill="none"
                stroke={o.color}
                strokeWidth={o.name === 'GANYMEDE' ? 3 : 2}
                strokeDasharray={circ}
                strokeDashoffset={circ * (1 - o.draw)}
                opacity={0.75}
              />
              {o.draw > 0.5 && (
                <g>
                  <circle cx={bx} cy={by} r={o.dotR} fill={o.color} />
                  <text x={bx + o.dotR + 14} y={by - 6} fill={o.color} fontFamily={FONT_DISPLAY} fontSize={30} fontWeight={700}>
                    {o.name}
                  </text>
                  <text x={bx + o.dotR + 14} y={by + 22} fill="#FFFFFF" fontFamily={FONT_MONO} fontSize={20} opacity={0.85}>
                    {o.period}
                  </text>
                </g>
              )}
            </g>
          );
        })}

        {/* Bare right-side distance anchor */}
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

/** 3. Tactical Galileo Regio 7,800km Multi-Ring Impact Furrow Map (16s = 384f) */
export const DC01_2D_GalileoRegioMap16s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);

  const panX = interpolate(p, [0, 1], [40, -60]);
  const zoom = interpolate(p, [0, 1], [1.06, 1.18]);
  const ringP = easeOutCubic((p - 0.14) / 0.35);
  const labelP = easeOutCubic((p - 0.32) / 0.18);

  return (
    <AbsoluteFill style={{ backgroundColor: '#03050A', overflow: 'hidden' }}>
      <AbsoluteFill style={{ transform: `translateX(${panX}px) scale(${zoom})`, opacity: 0.62 }}>
        <Img src={staticFile('spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(3,5,10,0.75) 0%, rgba(3,5,10,0.18) 45%, rgba(3,5,10,0.82) 100%)' }} />

      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0 }}>
        {/* Concentric multi-ring furrow arcs radiating from ancient 300km impactor bullseye */}
        {[140, 260, 390, 530, 680].map((r, i) => {
          const arcLen = 2 * Math.PI * r;
          const rp = easeOutCubic((ringP - i * 0.08) / 0.55);
          return (
            <circle
              key={r}
              cx={980}
              cy={530}
              r={r}
              fill="none"
              stroke={i % 2 === 0 ? '#FFB800' : '#18E0FF'}
              strokeWidth={i === 4 ? 4 : 2.5}
              strokeDasharray={arcLen}
              strokeDashoffset={arcLen * (1 - rp)}
              opacity={0.78}
            />
          );
        })}

        <circle cx={980} cy={530} r={14} fill="#FF2A54" opacity={ringP} />

        {/* Bare typography */}
        <text x={110} y={134} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={50} fontWeight={700} letterSpacing={2}>
          7,800 KM MULTI-RING IMPACT SCAR
        </text>
        <text x={110} y={180} fill="#FFB800" fontFamily={FONT_MONO} fontSize={26}>
          HIRATA ET AL. (2020)  |  ~300 KM ASTEROID IMPACT (~4 BILLION YEARS AGO)
        </text>

        <g opacity={labelP}>
          <line x1={980} y1={530} x2={1320} y2={310} stroke="#FFB800" strokeWidth={2.5} />
          <text x={1336} y={302} fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={36} fontWeight={700}>
            GALILEO REGIO FURROWS
          </text>
          <text x={1336} y={342} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={24}>
            30X LARGER THAN DINOSAUR IMPACTOR
          </text>

          <line x1={620} y1={680} x2={340} y2={820} stroke="#18E0FF" strokeWidth={2.5} />
          <text x={120} y={860} fill="#18E0FF" fontFamily={FONT_DISPLAY} fontSize={36} fontWeight={700}>
            URUK SULCUS GROOVED ICE (65% OF SURFACE)
          </text>
        </g>

        <text x={110} y={1025} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={20} opacity={0.65}>
          Mosaic: NASA / JPL-Caltech / USGS Astrogeology
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/** 4. Minute 6 Historical World Shift: 1996 Galileo Telemetry + Live Plasma Oscilloscope (22s = 528f) */
export const DC01_2D_Galileo1996WorldShift22s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);

  const highlight1 = easeOutCubic((p - 0.14) / 0.16);
  const highlight2 = easeOutCubic((p - 0.36) / 0.16);
  const waveActive = p > 0.48;

  // Deterministic live plasma-wave oscilloscope trace
  const wavePath = React.useMemo(() => {
    const pts: string[] = [];
    for (let i = 0; i <= 140; i++) {
      const x = 140 + (i / 140) * 1640;
      const t = i * 0.25 + frame * 0.55;
      const amp = waveActive ? (42 + 34 * Math.sin(i * 0.13 + frame * 0.19)) : 4;
      const y = 805 + amp * Math.sin(t) * Math.cos(t * 0.37);
      pts.push(`${i === 0 ? 'M' : 'L'} ${x.toFixed(1)} ${y.toFixed(1)}`);
    }
    return pts.join(' ');
  }, [frame, waveActive]);

  return (
    <AbsoluteFill style={{ backgroundColor: T.vintagePaperBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        {/* Crisp 1px museum editorial vertical rule */}
        <line x1={110} y1={105} x2={110} y2={955} stroke="#181512" strokeWidth={3} />

        <text x={148} y={155} fill="#181512" fontFamily={FONT_MONO} fontSize={26} fontWeight={700} letterSpacing={2}>
          JUNE 27, 1996  |  NASA GALILEO G1 FLYBY (835 KM ALTITUDE)
        </text>
        <text x={148} y={232} fill="#181512" fontFamily={FONT_DISPLAY} fontSize={62} fontWeight={700} letterSpacing={1.5}>
          DISCOVERY OF GANYMEDE'S MAGNETIC FIELD
        </text>

        {/* Verified primary-source citation sweep (ZERO fabricated quotes!) */}
        <text x={148} y={325} fill="#181512" fontFamily={FONT_SANS} fontSize={32} fontWeight={700}>
          Kivelson et al. (1996) - Nature, Vol. 384, pp. 537-541
        </text>
        <rect x={144} y={352} width={1180 * highlight1} height={46} fill="rgba(255, 42, 84, 0.26)" />
        <text x={148} y={386} fill="#181512" fontFamily={FONT_SANS} fontSize={30}>
          Intrinsic equatorial dipole measured at ~750 nanoteslas (3x Mercury's surface field).
        </text>

        <text x={148} y={482} fill="#181512" fontFamily={FONT_SANS} fontSize={32} fontWeight={700}>
          Gurnett et al. (1996) - Nature, Vol. 384, pp. 535-537
        </text>
        <rect x={144} y={508} width={1260 * highlight2} height={46} fill="rgba(255, 184, 0, 0.38)" />
        <text x={148} y={542} fill="#181512" fontFamily={FONT_SANS} fontSize={30}>
          Plasma Wave Subsystem (PWS) recorded intense magnetopause radio emissions.
        </text>

        {/* Live Oscilloscope Baseline & Trace */}
        <line x1={140} y1={805} x2={1780} y2={805} stroke="rgba(24,21,18,0.25)" strokeWidth={2} />
        <path d={wavePath} fill="none" stroke={waveActive ? '#1E38E8' : '#181512'} strokeWidth={4} />

        <text x={148} y={675} fill={waveActive ? '#1E38E8' : '#524B42'} fontFamily={FONT_DISPLAY} fontSize={36} fontWeight={700} letterSpacing={1.5}>
          {waveActive ? 'NASA PLASMA-WAVE MAGNETOPAUSE AUDIO (FREQUENCY SHIFTED)' : 'MAGNETOMETER TELEMETRY STREAMING...'}
        </text>
        <text x={148} y={965} fill="#524B42" fontFamily={FONT_MONO} fontSize={22}>
          Audio Credit: NASA / JPL-Caltech / SwRI / University of Iowa
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/** 5. Hubble STIS UV Aurora Rocking-Angle Damping Physics Diagram (18s = 432f) */
export const DC01_2D_AuroraRocking18s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);

  const osc = Math.sin(p * Math.PI * 6);
  const expectedDeg = 6.0 * osc;
  const observedDeg = 2.0 * osc;
  const oceanReveal = easeOutCubic((p - 0.45) / 0.2);

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={110} y={132} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={48} fontWeight={700} letterSpacing={2}>
          HUBBLE SPACE TELESCOPE AURORA TEST (SAUR ET AL. 2015)
        </text>
        <text x={110} y={178} fill="#18E0FF" fontFamily={FONT_MONO} fontSize={26}>
          JUPITER'S 10-HOUR MAGNETIC SWEEP  |  EXPECTED VS OBSERVED ROCKING
        </text>

        {/* Left Side: Solid Ice Model (6.0 deg rocking) */}
        <g transform="translate(520, 560)">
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

        {/* Right Side: Observed Hubble STIS (2.0 deg damped by conductive ocean) */}
        <g transform="translate(1400, 560)">
          <circle cx={0} cy={0} r={210} fill="rgba(255,255,255,0.06)" stroke="#FFFFFF" strokeWidth={3} />
          {oceanReveal > 0.01 && (
            <circle cx={0} cy={0} r={175} fill="rgba(24, 224, 255, 0.25)" stroke="#18E0FF" strokeWidth={5} opacity={oceanReveal} />
          )}
          <g transform={`rotate(${observedDeg * 3.0})`}>
            <ellipse cx={0} cy={-160} rx={122} ry={28} fill="none" stroke="#18E0FF" strokeWidth={7} />
            <ellipse cx={0} cy={160} rx={122} ry={28} fill="none" stroke="#18E0FF" strokeWidth={7} />
            <line x1={0} y1={-255} x2={0} y2={255} stroke="#18E0FF" strokeWidth={2.5} opacity={0.85} />
          </g>
          <text x={0} y={-285} textAnchor="middle" fill="#18E0FF" fontFamily={FONT_DISPLAY} fontSize={44} fontWeight={700}>
            HUBBLE MEASURED: 2.0 DEG
          </text>
          <text x={0} y={295} textAnchor="middle" fill="#FFB800" fontFamily={FONT_DISPLAY} fontSize={34} fontWeight={700} opacity={oceanReveal}>
            INDUCED COUNTER-FIELD = 100 KM SALTWATER OCEAN
          </text>
        </g>
      </svg>
    </AbsoluteFill>
  );
};

/** 6. Minimalist Ocean Volume Bar Stage (15s = 360f) */
export const DC01_2D_OceanVolumeBars15s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);

  const bars = [
    { label: 'ALL EARTH OCEANS', val: '1.33B KM3', h: 120, color: '#8FA8C8', enter: 0.06 },
    { label: 'EUROPA (EST.)', val: '2.60B KM3', h: 235, color: '#18E0FF', enter: 0.26 },
    { label: 'GANYMEDE HYDROSPHERE', val: '6B - 15B KM3', h: 590, color: '#FFB800', enter: 0.46 },
  ];

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={120} y={135} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={50} fontWeight={700} letterSpacing={2}>
          LIQUID WATER VOLUME COMPARISON
        </text>
        <text x={120} y={182} fill="#18E0FF" fontFamily={FONT_MONO} fontSize={26}>
          10X DEEPER THAN EARTH'S MARIANA TRENCH
        </text>

        <line x1={120} y1={860} x2={1800} y2={860} stroke="rgba(255,255,255,0.65)" strokeWidth={3} />

        {bars.map((b, i) => {
          const x = 310 + i * 520;
          const prog = easeOutCubic((p - b.enter) / 0.26);
          const curH = b.h * prog;
          return (
            <g key={b.label}>
              <rect x={x} y={860 - curH} width={260} height={curH} fill={b.color} opacity={0.9} />
              <text x={x + 130} y={860 - curH - 22} textAnchor="middle" fill={b.color} fontFamily={FONT_DISPLAY} fontSize={44} fontWeight={700} opacity={prog}>
                {b.val}
              </text>
              <text x={x + 130} y={918} textAnchor="middle" fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={32} fontWeight={700} letterSpacing={1.2}>
                {b.label}
              </text>
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** 7. Continuous Zooming 6-Layer Club-Sandwich Planetary Cutaway (22s = 528f) */
export const DC01_2D_ClubSandwichCutaway22s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);

  const camScale = interpolate(p, [0, 0.5, 1], [1.0, 1.08, 1.02]);
  const cx = 640;
  const cy = 545;

  const layers = [
    { r: 410, fill: '#D9E4F2', label: '1. ICE I CRUST (~150 KM)', sub: 'FLOATING CRYOGENIC SHELL', enter: 0.04, yTxt: 215, accent: '#FFFFFF' },
    { r: 355, fill: '#1E38E8', label: '2. UPPER SALTWATER OCEAN', sub: 'CONDUCTIVE BRINE LAYER', enter: 0.16, yTxt: 335, accent: '#18E0FF' },
    { r: 300, fill: '#88C8E8', label: '3. HIGH-PRESSURE ICE III', sub: '> 200 MPa (ICE THAT SINKS)', enter: 0.30, yTxt: 455, accent: '#9EE8FF' },
    { r: 255, fill: '#0A74DA', label: '4. DEEP BRINE OCEAN', sub: 'STACKED LIQUID LAYER', enter: 0.44, yTxt: 575, accent: '#18E0FF' },
    { r: 210, fill: '#5B6A82', label: '5. ICE V / VI & ROCK CONTACT', sub: '> 1.5 GPa (15,000 ATM)', enter: 0.58, yTxt: 695, accent: '#FFB800' },
    { r: 120, fill: '#FF7A18', label: '6. LIQUID-IRON DYNAMO CORE', sub: '~700 KM RADIUS (750 nT SHIELD)', enter: 0.72, yTxt: 815, accent: '#FFB800' },
  ];

  return (
    <AbsoluteFill style={{ backgroundColor: '#03050A', overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ transform: `scale(${camScale})`, transformOrigin: '42% 52%' }}>
        <text x={110} y={118} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={46} fontWeight={700} letterSpacing={2}>
          GANYMEDE "CLUB SANDWICH" INTERIOR (VANCE ET AL. 2014)
        </text>

        {layers.map((l) => {
          const op = easeOutCubic((p - l.enter) / 0.14);
          return (
            <g key={l.label} opacity={op}>
              <circle cx={cx} cy={cy} r={l.r} fill={l.fill} stroke="rgba(255,255,255,0.28)" strokeWidth={2} />
              <line x1={cx + l.r * 0.72} y1={l.yTxt} x2={1145} y2={l.yTxt} stroke={l.accent} strokeWidth={2} strokeDasharray="6 6" opacity={0.8} />
              <circle cx={cx + l.r * 0.72} cy={l.yTxt} r={6} fill={l.accent} />
              <text x={1168} y={l.yTxt + 8} fill={l.accent} fontFamily={FONT_DISPLAY} fontSize={34} fontWeight={700} letterSpacing={1.2}>
                {l.label}
              </text>
              <text x={1168} y={l.yTxt + 38} fill="#FFFFFF" fontFamily={FONT_MONO} fontSize={21} opacity={0.82}>
                {l.sub}
              </text>
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};

/** 8. Spotlight Ocean-World Mission Scoreboard (16s = 384f) */
export const DC01_2D_JuiceScoreboard16s: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);

  const rows = [
    { year: '1996', mission: 'NASA GALILEO (G1)', detail: '835 KM FLYBY  |  750 nT MAGNETOSPHERE', active: false },
    { year: '2015', mission: 'HUBBLE STIS UV', detail: '2.0 DEG AURORA ROCKING  |  100 KM OCEAN', active: false },
    { year: '2021', mission: 'NASA JUNO (PJ34)', detail: '1,038 KM FLYBY  |  SALTS & ORGANICS', active: false },
    { year: '2030', mission: 'EUROPA CLIPPER', detail: '49 FLYBY PASSES AROUND EUROPA', active: false },
    { year: '2034', mission: 'ESA JUICE ORBITER', detail: 'FIRST PERMANENT MOON ORBIT (200 KM, 9 KM RADAR)', active: true },
  ];

  const spotP = easeOutCubic((p - 0.35) / 0.25);

  return (
    <AbsoluteFill style={{ backgroundColor: T.blueprintBg, overflow: 'hidden' }}>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <text x={120} y={138} fill="#FFFFFF" fontFamily={FONT_DISPLAY} fontSize={50} fontWeight={700} letterSpacing={2}>
          EXPLORATION TIMELINE: GANYMEDE
        </text>
        <line x1={120} y1={170} x2={1800} y2={170} stroke="rgba(255,255,255,0.28)" strokeWidth={2} />

        {rows.map((r, i) => {
          const y = 275 + i * 145;
          const enter = easeOutCubic((p - i * 0.08) / 0.14);
          const dim = r.active ? 1.0 : interpolate(spotP, [0, 1], [0.85, 0.32]);
          const col = r.active ? '#FFB800' : '#FFFFFF';
          return (
            <g key={r.mission} opacity={enter * dim}>
              <text x={120} y={y} fill={r.active ? '#18E0FF' : '#9EB4D4'} fontFamily={FONT_MONO} fontSize={40} fontWeight={700}>
                {r.year}
              </text>
              <text x={320} y={y} fill={col} fontFamily={FONT_DISPLAY} fontSize={46} fontWeight={700} letterSpacing={1.5}>
                {r.mission}
              </text>
              <text x={820} y={y - 4} fill="#FFFFFF" fontFamily={FONT_SANS} fontSize={30} opacity={0.92}>
                {r.detail}
              </text>
              <line x1={120} y1={y + 42} x2={1800} y2={y + 42} stroke={r.active ? '#FFB800' : 'rgba(255,255,255,0.16)'} strokeWidth={r.active ? 3 : 1} />
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
