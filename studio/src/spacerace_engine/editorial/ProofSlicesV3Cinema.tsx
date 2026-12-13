import React from 'react';
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import {
  EDITORIAL_COLORS,
  FONTS,
  NavyBlueprintCanvas,
  PurplePhysicsCanvas,
  StarfieldSVG,
  VintagePaperCanvas,
} from './EditorialPrimitives';

const SHADOW = '0 3px 16px rgba(0,0,0,0.92)';

/**
 * V3-1 (Slice A Beat 2): Pure Minimalist Solar Distance (1:1 @TheSpaceRaceYT Still 05 / Pluto minimalism!)
 * ZERO boxes, ZERO pills, ZERO alert badges, >= 75% open deep space!
 */
export const V3_SA_Distance: React.FC = () => {
  const frame = useCurrentFrame();
  const sweep = interpolate(frame, [0, 26], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const pulse = 0.94 + 0.06 * Math.sin(frame * 0.16);
  const miles = Math.round(sweep * 400);
  const tempOp = interpolate(frame, [22, 38], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const sunX = 165;
  const lineY = 550;
  const jupX = 1485;
  const endX = sunX + 100 + (jupX - (sunX + 100)) * sweep;

  return (
    <AbsoluteFill style={{ backgroundColor: '#020408', overflow: 'hidden' }}>
      <StarfieldSVG opacity={0.62} />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <radialGradient id="v3Sun" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#FFFFFF" stopOpacity="1" />
            <stop offset="22%" stopColor="#FFF5BE" stopOpacity="0.96" />
            <stop offset="44%" stopColor="#F0A220" stopOpacity="0.44" />
            <stop offset="72%" stopColor="#7A3C06" stopOpacity="0.10" />
            <stop offset="100%" stopColor="#020408" stopOpacity="0" />
          </radialGradient>
        </defs>

        <circle cx={sunX} cy={lineY} r={330} fill="url(#v3Sun)" opacity={pulse} />

        {/* Whisper-faint concentric orbital arcs */}
        {[210, 360, 520, 720, 1320].map((r) => (
          <circle key={r} cx={sunX} cy={lineY} r={r} fill="none" stroke="rgba(255,255,255,0.10)" strokeWidth={1.3} />
        ))}

        {/* Small bare inner planets (no boxes, no cluttered pills!) */}
        <image href={staticFile('spacerace_assets/textures/planet_t1_mercury.png')} x={365} y={lineY - 12} width={24} height={24} opacity={0.85} />
        <image href={staticFile('spacerace_assets/textures/planet_t1_venus.png')} x={507} y={lineY - 18} width={36} height={36} opacity={0.9} />
        <image href={staticFile('spacerace_assets/textures/planet_t1_earth.png')} x={662} y={lineY - 22} width={44} height={44} />
        <image href={staticFile('spacerace_assets/textures/planet_t1_mars.png')} x={868} y={lineY - 16} width={32} height={32} opacity={0.9} />
        <text x={684} y={lineY + 54} textAnchor="middle" fill="rgba(255,255,255,0.72)" fontFamily={FONTS.mono} fontWeight={700} fontSize={20}>
          EARTH
        </text>

        {/* Clean thin distance caliper reaching straight to Jupiter */}
        <line x1={sunX + 100} y1={356} x2={endX} y2={356} stroke="rgba(255,255,255,0.78)" strokeWidth={2.5} />
        <line x1={sunX + 100} y1={342} x2={sunX + 100} y2={370} stroke="rgba(255,255,255,0.78)" strokeWidth={2.5} />
        <line x1={endX} y1={342} x2={endX} y2={370} stroke="rgba(255,255,255,0.78)" strokeWidth={2.5} />

        {/* Bare Floating Distance Number (ZERO BOX!) */}
        <text x={(sunX + 100 + endX) / 2} y={326} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={54} letterSpacing="0.03em">
          {miles} MILLION MILES
        </text>

        {/* Jupiter */}
        <image href={staticFile('spacerace_assets/textures/planet_t1_jupiter.png')} x={jupX - 115} y={lineY - 115} width={230} height={230} />
        <text x={jupX} y={lineY + 162} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={40} letterSpacing="0.05em">
          JUPITER
        </text>
        <text x={jupX} y={lineY + 208} textAnchor="middle" fill="#7CEEFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={30} opacity={tempOp}>
          -160°C
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/**
 * V3-2 (Slice A Beat 3a): Full-Bleed Real NASA Juno JIRAM Infrared Scan of Io
 * ZERO HUD boxes, ZERO scanning beam, ZERO crosshair reticle, ZERO badges! Just pure cinema IR + 1 bare headline!
 */
export const V3_SA_JunoIR: React.FC = () => {
  const frame = useCurrentFrame();
  const zoom = 1.48 + interpolate(frame, [0, 110], [0, 0.14], { extrapolateRight: 'clamp' });
  const panX = interpolate(frame, [0, 110], [220, 155], { extrapolateRight: 'clamp' });
  const watts = Math.min(100, Math.round(interpolate(frame, [6, 52], [18, 100], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })));
  const fade = interpolate(frame, [4, 20], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: '#040204', overflow: 'hidden' }}>
      <Img
        src={staticFile('spacerace_assets/juno_jiram_io_ir_PIA25698.jpg')}
        style={{
          position: 'absolute',
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${zoom}) translateX(${panX}px)`,
          filter: 'contrast(1.16) saturate(1.12)',
        }}
      />
      <AbsoluteFill
        style={{
          background: 'linear-gradient(180deg, rgba(0,0,0,0.18) 0%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.72) 100%)',
        }}
      />

      {/* Bare Floating Cinema Title Bottom-Left (ZERO box, ZERO border!) */}
      <div style={{ position: 'absolute', left: 100, bottom: 112, opacity: fade }}>
        <div style={{ fontFamily: FONTS.display, fontWeight: 700, fontSize: 78, color: EDITORIAL_COLORS.acidYellow, lineHeight: 1.0, textShadow: SHADOW, letterSpacing: '0.02em' }}>
          {watts} TRILLION WATTS
        </div>
        <div style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 22, color: 'rgba(255,255,255,0.78)', marginTop: 10, letterSpacing: '0.12em', textShadow: SHADOW }}>
          NASA JUNO · IO INFRARED
        </div>
      </div>
    </AbsoluteFill>
  );
};

/**
 * V3-3 (Slice A Beat 4): Full-Bleed Real Galileo Europa Mosaic + Bare Minimal Magnetometer Line
 * ZERO top boxes, ZERO alert badges, ZERO radar reticle, ZERO lower-third bar! Pure cinema!
 */
export const V3_SA_GalileoEuropa: React.FC = () => {
  const frame = useCurrentFrame();
  const zoom = 1.10 + interpolate(frame, [0, 155], [0, 0.14], { extrapolateRight: 'clamp' });
  const panX = interpolate(frame, [0, 155], [-24, 24], { extrapolateRight: 'clamp' });
  const spike = interpolate(frame, [54, 72], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const prog = interpolate(frame, [4, 130], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // One sleek minimal glowing trace line floating directly across the lower third (ZERO box around it!)
  const pts = Array.from({ length: 80 }).map((_, i) => {
    const f = i / 79;
    if (f > prog) return null;
    const x = 140 + f * 1640;
    const bump = f > 0.44 ? Math.exp(-Math.pow((f - 0.62) / 0.11, 2)) * 155 + Math.sin(i * 1.4) * 10 : Math.sin(i * 0.9) * 3;
    const y = 840 - bump;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).filter(Boolean).join(' ');

  return (
    <AbsoluteFill style={{ backgroundColor: '#03060C', overflow: 'hidden' }}>
      <Img
        src={staticFile('spacerace_assets/textures/europa_color_4k.jpg')}
        style={{
          position: 'absolute',
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `scale(${zoom}) translateX(${panX}px)`,
          filter: 'brightness(0.70) contrast(1.22)',
        }}
      />
      <AbsoluteFill
        style={{
          background: 'linear-gradient(180deg, rgba(0,0,0,0.28) 0%, rgba(0,0,0,0.05) 45%, rgba(0,0,0,0.82) 100%)',
        }}
      />

      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        {/* Whisper-thin expected baseline */}
        <line x1={140} y1={840} x2={1780} y2={840} stroke="rgba(255,255,255,0.28)" strokeWidth={1.8} strokeDasharray="8 10" />
        {/* Single clean floating magnetometer waveform */}
        {pts && <polyline points={pts} fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={4.5} strokeLinejoin="round" strokeLinecap="round" />}

        {/* Bare Floating Peak Value (appears smoothly at spike — ZERO BOX!) */}
        <text x={1156} y={648} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={56} opacity={spike}>
          +24 nT MAGNETIC SHIFT
        </text>
      </svg>

      {/* Bare Minimal Credit Top-Left (ZERO box!) */}
      <div style={{ position: 'absolute', left: 100, top: 76, fontFamily: FONTS.mono, fontWeight: 700, fontSize: 22, color: 'rgba(255,255,255,0.72)', letterSpacing: '0.14em', textShadow: SHADOW }}>
        NASA GALILEO · EUROPA 1997
      </div>
    </AbsoluteFill>
  );
};

/**
 * V3-4 (Slice A Beat 5): Pure Minimalist Tidal Flexing Blueprint (Matches @TheSpaceRaceYT Still 03!)
 * >= 70% clean open navy grid, ZERO boxes, ONLY bare floating words: TIDAL HEATING!
 */
export const V3_SA_TidalFlex: React.FC = () => {
  const frame = useCurrentFrame();
  const flex = Math.sin(frame * 0.20);
  const scaleX = 1.0 + 0.08 * flex;
  const scaleY = 1.0 - 0.06 * flex;
  const glow = 0.55 + 0.45 * Math.abs(flex);

  return (
    <NavyBlueprintCanvas gridSize={94} vignette={0.52} stars>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <radialGradient id="v3Heat" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#FFF08A" stopOpacity="1" />
            <stop offset="48%" stopColor="#FF7A18" stopOpacity="0.86" />
            <stop offset="85%" stopColor="#9C1D08" stopOpacity="0.22" />
            <stop offset="100%" stopColor="#041226" stopOpacity="0" />
          </radialGradient>
        </defs>

        {/* Left Jupiter Limb */}
        <image href={staticFile('spacerace_assets/textures/planet_t1_jupiter.png')} x={-420} y={130} width={840} height={840} />
        <text x={150} y={565} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={44} letterSpacing="0.06em">
          JUPITER
        </text>

        {/* Subtle dashed gravitational pull lines */}
        {[460, 540, 620].map((gy, idx) => (
          <line key={gy} x1={445} y1={gy} x2={990} y2={540 + (idx - 1) * 44} stroke="rgba(239,234,28,0.48)" strokeWidth={2.5} strokeDasharray="12 12" opacity={0.45 + 0.45 * Math.abs(flex)} />
        ))}

        {/* Flexing Moon with Glowing Tidal Core */}
        <g transform={`translate(1280, 540) scale(${scaleX.toFixed(4)}, ${scaleY.toFixed(4)})`}>
          <circle cx={0} cy={0} r={255} fill="url(#v3Heat)" opacity={glow} />
          <circle cx={0} cy={0} r={215} fill="#253447" stroke="#DCEEFF" strokeWidth={11} />
          <circle cx={0} cy={0} r={175} fill="#5C3B28" />
          <circle cx={0} cy={0} r={116} fill="url(#v3Heat)" />
        </g>

        {/* Single Bare Floating Label Above Moon (ZERO boxes!) */}
        <text x={1280} y={248} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={60} letterSpacing="0.04em">
          TIDAL HEATING
        </text>
      </svg>
    </NavyBlueprintCanvas>
  );
};

/**
 * V3-5 (Slice B Beat 4): Pure Minimalist Europa vs Earth Water Comparison
 * ZERO boxes, ZERO eyebrows, ZERO borders — pure open deep space + 2 globes + 2 water spheres + bare text!
 */
export const V3_SB_WaterScale: React.FC = () => {
  const frame = useCurrentFrame();
  // Time 2x water-sphere expansion right on narrator cue "holding twice as much liquid water" (frame 42..76 = 07.75..09.17s)
  const grow = interpolate(frame, [0, 28, 72], [0.25, 0.72, 1.0], { extrapolateRight: 'clamp' });
  const op = interpolate(frame, [24, 52], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  // Continuous smooth camera drift across ALL 150 frames so zero static hold ever occurs
  const drift = interpolate(frame, [0, 150], [0.985, 1.065], { extrapolateRight: 'clamp' });
  const panX = interpolate(frame, [0, 150], [-14, 14], { extrapolateRight: 'clamp' });
  // Scientifically honest visual scale: Europa clearly smaller than Earth, yet its water sphere is visibly 1.26x wider (2x volume!)
  const earthR = 54 * grow;
  const europaR = 68 * grow;

  return (
    <NavyBlueprintCanvas gridSize={94} vignette={0.62} stars>
      <div style={{ position: 'absolute', inset: 0, transform: `translateX(${panX}px) scale(${drift})`, transformOrigin: '50% 50%' }}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <radialGradient id="v3Water" cx="32%" cy="28%" r="68%">
            <stop offset="0%" stopColor="#9CEBFF" />
            <stop offset="48%" stopColor="#1B9CE5" />
            <stop offset="100%" stopColor="#052659" />
          </radialGradient>
          <radialGradient id="v3EuropaShade" cx="35%" cy="35%" r="68%">
            <stop offset="55%" stopColor="rgba(0,0,0,0)" />
            <stop offset="100%" stopColor="rgba(0,0,0,0.68)" />
          </radialGradient>
        </defs>

        {/* Left: Earth (r=210px) + proportional ocean sphere (r=54px) */}
        <g transform="translate(530, 480)">
          <image href={staticFile('spacerace_assets/textures/planet_t1_earth.png')} x={-210} y={-210} width={420} height={420} />
          <circle cx={195} cy={125} r={earthR} fill="url(#v3Water)" opacity={0.96} />
          <text x={0} y={310} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={54} letterSpacing="0.04em">
            EARTH
          </text>
          <text x={0} y={366} textAnchor="middle" fill="#7CEEFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={38} opacity={op}>
            1.3 BILLION KM³
          </text>
        </g>

        {/* Center Bare Multiplier (ZERO box!) */}
        <text x={960} y={515} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={104} opacity={op}>
          2x
        </text>

        {/* Right: Scientifically smaller Europa (r=86px) paired with LARGER 2x ocean sphere (r=68px)! */}
        <g transform="translate(1385, 480)">
          <clipPath id="v3EuClip">
            <circle cx={-68} cy={0} r={86} />
          </clipPath>
          <image href={staticFile('spacerace_assets/textures/europa_color_4k.jpg')} x={-180} y={-112} width={224} height={224} preserveAspectRatio="xMidYMid slice" clipPath="url(#v3EuClip)" />
          <circle cx={-68} cy={0} r={86} fill="url(#v3EuropaShade)" />
          <circle cx={118} cy={88} r={europaR} fill="url(#v3Water)" stroke="rgba(239,234,28,0.65)" strokeWidth={2} opacity={0.98} />
          <text x={0} y={310} textAnchor="middle" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={54} letterSpacing="0.04em">
            EUROPA
          </text>
          <text x={0} y={366} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.mono} fontWeight={700} fontSize={38} opacity={op}>
            ~2.8 BILLION KM³
          </text>
        </g>
      </svg>
      </div>
    </NavyBlueprintCanvas>
  );
};

/**
 * V3-6 (Slice B Beat 5): Authentic Vintage Archival Paper World-Shift (ZERO Dark SaaS Cards!)
 * Matches @TheSpaceRaceYT Still #17 (1851/1930 ink editorial paper): clean ink timeline + real 1973 Pioneer 10 photo!
 */
export const V3_SB_VintagePioneer: React.FC = () => {
  const frame = useCurrentFrame();
  const push = 1.0 + interpolate(frame, [0, 120], [0, 0.03], { extrapolateRight: 'clamp' });
  const items = [
    { year: '1973', label: 'PIONEER 10', sub: 'Outer Belt Crossing' },
    { year: '1979', label: 'VOYAGER 1', sub: 'Jovian Flyby' },
    { year: '1995', label: 'GALILEO', sub: 'Europa Magnetometer' },
    { year: '2017', label: "1I/'OUMUAMUA", sub: 'Interstellar Visitor' },
    { year: '2019', label: '2I/BORISOV', sub: 'Active Volatile Tail' },
  ];

  return (
    <AbsoluteFill style={{ backgroundColor: '#12100E', overflow: 'hidden' }}>
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${push})`, transformOrigin: 'center center' }}>
        <VintagePaperCanvas>
          {/* Clean Archival Ink Title */}
          <div style={{ position: 'absolute', left: 112, right: 112, top: 88, borderBottom: '2.5px solid #1C1A17', paddingBottom: 18 }}>
            <div style={{ fontFamily: FONTS.display, fontWeight: 700, fontSize: 72, color: EDITORIAL_COLORS.paperInk, letterSpacing: '0.03em' }}>
              50 YEARS OF OUTER-BELT TRACKING
            </div>
          </div>

          {/* Left: Clean Archival Photograph of Pioneer 10's 1973 Scan */}
          <div style={{ position: 'absolute', left: 112, top: 248, width: 560 }}>
            <div style={{ width: 560, height: 560, overflow: 'hidden', border: '3px solid #1C1A17', backgroundColor: '#10100E' }}>
              <Img src={staticFile('spacerace_assets/pioneer10_1973_nasa.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
            </div>
            <div style={{ marginTop: 18, fontFamily: FONTS.mono, fontWeight: 700, fontSize: 24, color: '#2B251E', letterSpacing: '0.06em' }}>
              PIONEER 10 · DECEMBER 1973
            </div>
          </div>

          {/* Right: Clean Bare Editorial Ink Timeline (ZERO SaaS Boxes, ZERO Alert Pills!) */}
          <div style={{ position: 'absolute', left: 770, right: 120, top: 256, display: 'flex', flexDirection: 'column', gap: 36, borderLeft: '3px solid #1C1A17', paddingLeft: 44 }}>
            {items.map((it, idx) => {
              const op = interpolate(frame, [idx * 12, idx * 12 + 16], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
              return (
                <div key={it.year} style={{ display: 'flex', alignItems: 'baseline', gap: 36, opacity: op, transform: `translateX(${(1 - op) * 20}px)` }}>
                  <span style={{ fontFamily: FONTS.mono, fontWeight: 700, fontSize: 36, color: idx >= 3 ? '#A81932' : '#4A4237', minWidth: 112 }}>
                    {it.year}
                  </span>
                  <div>
                    <div style={{ fontFamily: FONTS.display, fontWeight: 700, fontSize: 46, color: '#181614', lineHeight: 1.0 }}>
                      {it.label}
                    </div>
                    <div style={{ fontFamily: "'Georgia', serif", fontSize: 26, color: '#4A4237', marginTop: 4 }}>
                      {it.sub}
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </VintagePaperCanvas>
      </div>
    </AbsoluteFill>
  );
};

/**
 * V3-7 (Slice B Beat 6): Ultra-Clean Minimalist Infrared Spectrum Line (ZERO UI Boxes, ZERO Chunky Bar Chart!)
 */
export const V3_SB_Spectra: React.FC = () => {
  const frame = useCurrentFrame();
  const prog = interpolate(frame, [0, 72], [0, 1], { extrapolateRight: 'clamp' });

  const pts = Array.from({ length: 120 }).map((_, i) => {
    const f = i / 119;
    if (f > prog) return null;
    const x = 140 + f * 1640;
    const p1 = 220 * Math.exp(-Math.pow((f - 0.28) / 0.035, 2)); // NH3 2.2um
    const p2 = 340 * Math.exp(-Math.pow((f - 0.45) / 0.042, 2)); // H2O 2.7um
    const p3 = 270 * Math.exp(-Math.pow((f - 0.78) / 0.040, 2)); // CO2 4.3um
    const noise = 10 * Math.sin(i * 1.7) + 6 * Math.cos(i * 3.1);
    const y = 740 - p1 - p2 - p3 - noise;
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).filter(Boolean).join(' ');

  return (
    <NavyBlueprintCanvas gridSize={94} vignette={0.55}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <line x1={140} y1={740} x2={1780} y2={740} stroke="rgba(255,255,255,0.28)" strokeWidth={2} />
        {pts && <polyline points={pts} fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round" />}

        {/* 3 Bare Floating Chemical Labels Above Peaks (ZERO boxes!) */}
        {[
          { t: 'NH₃', x: 599, y: 472, th: 18 },
          { t: 'H₂O', x: 878, y: 350, th: 30 },
          { t: 'CO₂', x: 1419, y: 422, th: 52 },
        ].map((pk) => {
          const op = interpolate(frame, [pk.th, pk.th + 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          return (
            <text key={pk.t} x={pk.x} y={pk.y} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={58} opacity={op}>
              {pk.t}
            </text>
          );
        })}

        <text x={960} y={840} textAnchor="middle" fill="rgba(220,235,255,0.68)" fontFamily={FONTS.mono} fontWeight={700} fontSize={24} letterSpacing="0.16em">
          INFRARED VOLATILE SPECTRUM
        </text>
      </svg>
    </NavyBlueprintCanvas>
  );
};

/**
 * V3-8 (Slice B Beat 9): Ultra-Clean Minimalist Equirectangular World Tracking Map
 * ZERO boxes, ZERO alert badges, ZERO stepper bar, ZERO left telemetry HUD! Just map + trajectory + 5 glowing dots + bare agency names!
 */
export const V3_SB_GlobalTrack: React.FC = () => {
  const frame = useCurrentFrame();
  const prog = interpolate(frame, [0, 50], [0, 1], { extrapolateRight: 'clamp' });
  const pulse = 0.65 + 0.35 * Math.sin(frame * 0.35);

  const mapX = (lon: number) => 110 + ((lon + 180) / 360) * 1700;
  const mapY = (lat: number) => 170 + ((80 - lat) / 140) * 740;
  const poly = (pts: [number, number][]) => pts.map(([lon, lat]) => `${mapX(lon).toFixed(1)},${mapY(lat).toFixed(1)}`).join(' ');

  const continents: [number, number][][] = [
    [[-165,65],[-140,70],[-95,68],[-75,60],[-55,48],[-78,26],[-98,18],[-110,24],[-124,42],[-140,58]],
    [[-80,10],[-60,10],[-35,-6],[-40,-24],[-58,-38],[-68,-54],[-75,-42],[-81,-5]],
    [[-10,36],[0,44],[10,54],[28,68],[50,65],[45,45],[25,38],[10,42]],
    [[-17,15],[-5,35],[12,35],[32,31],[50,11],[40,-15],[20,-34],[12,-15],[0,5]],
    [[45,45],[60,70],[120,72],[168,65],[142,46],[122,30],[105,12],[95,20],[78,8],[66,25],[48,30]],
    [[130,32],[141,43],[145,41],[136,33]],
    [[114,-22],[130,-12],[152,-26],[146,-38],[122,-34]],
  ];

  // 100% True Geographic Lat/Lon Coordinates — BARE floating text only!
  const agencies = [
    { name: 'NASA', lat: 35.4, lon: -116.9, dx: 0, dy: 44 },
    { name: 'CSA', lat: 45.4, lon: -75.7, dx: 0, dy: -26 },
    { name: 'ESA', lat: 40.4, lon: -4.2, dx: 0, dy: -26 },
    { name: 'ISRO', lat: 12.9, lon: 77.4, dx: 0, dy: 46 },
    { name: 'JAXA', lat: 36.1, lon: 138.4, dx: 0, dy: -26 },
  ];

  return (
    <NavyBlueprintCanvas gridSize={94} vignette={0.55}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        {continents.map((c, idx) => (
          <polygon key={idx} points={poly(c)} fill="#132948" stroke="rgba(140,200,255,0.42)" strokeWidth={1.8} />
        ))}

        {/* Clean Sweeping Trajectory Arc */}
        <path d="M 140 760 C 560 560 1120 390 1790 260" fill="none" stroke="rgba(239,234,28,0.28)" strokeWidth={10} />
        <path d="M 140 760 C 560 560 1120 390 1790 260" fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3.5} strokeDasharray="14 10" />
        <circle cx={190 + prog * 1510} cy={738 - prog * 462} r={22} fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2.5} opacity={pulse} />
        <circle cx={190 + prog * 1510} cy={738 - prog * 462} r={8} fill="#FFFFFF" />

        {/* 5 Bare Glowing Agency Nodes (ZERO boxes!) */}
        {agencies.map((a, idx) => {
          const sx = mapX(a.lon);
          const sy = mapY(a.lat);
          const op = interpolate(frame, [idx * 6, idx * 6 + 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
          return (
            <g key={a.name} opacity={op}>
              <circle cx={sx} cy={sy} r={22} fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={2} opacity={0.5 * pulse} />
              <circle cx={sx} cy={sy} r={8} fill={EDITORIAL_COLORS.acidYellow} />
              <text x={sx + a.dx} y={sy + a.dy} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={36} letterSpacing="0.06em">
                {a.name}
              </text>
            </g>
          );
        })}
      </svg>
    </NavyBlueprintCanvas>
  );
};

/**
 * V3-9 (Slice C Beat 4): 1:1 EXACT MATCH to @TheSpaceRaceYT Still 11 (THE LUNAR SOUTH POLE)
 * ZERO black boxes around crater names or main title! Pure bare typography + glowing Shackleton ring + sleek tiny 2 REASONS corner card!
 */
export const V3_SC_LunarSouthPole: React.FC = () => {
  const frame = useCurrentFrame();
  // Continuous smooth motion across ALL 96 frames (ZERO frozen tail frames!)
  const zoom = 1.0 + interpolate(frame, [0, 96], [0, 0.055], { extrapolateRight: 'clamp' });
  const panX = interpolate(frame, [0, 96], [0, -18], { extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: '#0A0E16', overflow: 'hidden' }}>
      <Img
        src={staticFile('spacerace_assets/textures/lroc_shackleton_south_pole_1080p.jpg')}
        style={{
          position: 'absolute',
          width: '100%',
          height: '100%',
          objectFit: 'cover',
          transform: `translateX(${panX}px) scale(${zoom})`,
          filter: 'contrast(1.12) brightness(0.92)',
        }}
      />
      {/* Subtle dark vignette for crisp mobile legibility with ZERO boxes */}
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at 55% 55%, rgba(0,0,0,0.06) 30%, rgba(0,0,0,0.52) 100%)',
        }}
      />

      {/* Bare Yellow Title Top-Left (ZERO box!) */}
      <div
        style={{
          position: 'absolute',
          left: 88,
          top: 66,
          fontFamily: FONTS.display,
          fontWeight: 700,
          fontSize: 84,
          color: EDITORIAL_COLORS.acidYellow,
          letterSpacing: '0.02em',
          textShadow: '0 4px 20px rgba(0,0,0,1), 0 2px 6px rgba(0,0,0,1)',
        }}
      >
        THE LUNAR SOUTH POLE
      </div>

      {/* ZERO HUD BOXES + 360px Mobile-Legible Large Bare Labels Only */}
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <linearGradient id="v3CraterRing" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor={EDITORIAL_COLORS.acidYellow} />
            <stop offset="100%" stopColor="#FF8A18" />
          </linearGradient>
          <filter id="v3StrongShadow" x="-20%" y="-20%" width="140%" height="140%">
            <feDropShadow dx="0" dy="4" stdDeviation="6" floodColor="#000000" floodOpacity="1" />
          </filter>
        </defs>

        <circle cx={1052} cy={602} r={126} fill="none" stroke="url(#v3CraterRing)" strokeWidth={16} opacity={0.30} />
        <circle cx={1052} cy={602} r={126} fill="none" stroke="url(#v3CraterRing)" strokeWidth={5.5} />

        {/* Clean thin leader + BIG BARE Shackleton text (360px phone crisp!) */}
        <polyline points="962,510 885,412 806,412" fill="none" stroke="#FFFFFF" strokeWidth={3.2} filter="url(#v3StrongShadow)" />
        <text x={788} y={404} textAnchor="end" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={48} stroke="#000000" strokeWidth={6} paintOrder="stroke" filter="url(#v3StrongShadow)">
          SHACKLETON CRATER
        </text>
        <text x={788} y={452} textAnchor="end" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={40} stroke="#000000" strokeWidth={6} paintOrder="stroke" filter="url(#v3StrongShadow)">
          SHADOWED FLOOR
        </text>

        {/* Grazing Sun Rays + BIG BARE Orange Text */}
        <text x={1525} y={495} textAnchor="middle" fill="#FFA629" fontFamily={FONTS.display} fontWeight={700} fontSize={46} letterSpacing="0.03em" stroke="#000000" strokeWidth={6} paintOrder="stroke" filter="url(#v3StrongShadow)">
          NEAR-CONSTANT SUNLIGHT
        </text>
        <circle cx={1806} cy={584} r={26} fill="#FF981A" />
        <circle cx={1806} cy={584} r={42} fill="#FF981A" opacity={0.30} />
        {[544, 564, 584, 604, 624].map((ry, idx) => (
          <line key={ry} x1={1762} y1={ry} x2={1210 + (idx % 2) * 44} y2={ry} stroke="#FF981A" strokeWidth={3.5} opacity={0.92} />
        ))}

        {/* Leader + BIG BARE Sunlit Ridge Label */}
        <polyline points="964,700 885,792 810,792" fill="none" stroke={EDITORIAL_COLORS.acidYellow} strokeWidth={3.2} filter="url(#v3StrongShadow)" />
        <text x={792} y={806} textAnchor="end" fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={46} stroke="#000000" strokeWidth={6} paintOrder="stroke" filter="url(#v3StrongShadow)">
          THE RIDGE
        </text>
      </svg>
    </AbsoluteFill>
  );
};

/**
 * V3-10 (Slice C Beat 5): 1:1 EXACT MATCH to @TheSpaceRaceYT Still 12 (SIZE COMPARISON on Deep Atmospheric Purple!)
 * ZERO top-edge clipping from Frame 0 to Frame 96! 360px phone-crisp labels! ZERO sidebar!
 */
export const V3_SC_LunarScale: React.FC = () => {
  const frame = useCurrentFrame();
  // Kinetic smooth choreography with ZERO top clipping from Frame 0 to Frame 96, and every label >= 36px for 360px phone crispness!
  const stageScale = interpolate(frame, [0, 96], [0.94, 1.00], { extrapolateRight: 'clamp' });
  const panX = interpolate(frame, [0, 96], [18, -14], { extrapolateRight: 'clamp' });
  const riseG = interpolate(frame, [0, 14], [48, 0], { extrapolateRight: 'clamp' });
  const riseN = interpolate(frame, [6, 20], [54, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const riseB = interpolate(frame, [12, 28], [68, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const riseS = interpolate(frame, [16, 40], [110, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const caliperP = interpolate(frame, [28, 56], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  const ticks = [0, 10, 20, 30, 40, 50];
  const groundY = 958;
  const pxPerM = 13.4; // 50m = 670px -> 50M tick at y=288, top text safely at y=155 (ZERO top clipping!)

  return (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(ellipse at 52% 45%, #411CA6 0%, #29116B 68%, #160940 100%)',
        overflow: 'hidden',
      }}
    >
      {/* Subtle 80px mechanical blueprint grid */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage:
            'linear-gradient(to right, rgba(255,255,255,0.08) 1px, transparent 1px), linear-gradient(to bottom, rgba(255,255,255,0.08) 1px, transparent 1px)',
          backgroundSize: '80px 80px',
          backgroundPosition: '0 24px',
        }}
      />
      {/* Ground band */}
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 122, backgroundColor: 'rgba(14, 5, 42, 0.58)', borderTop: '2.5px solid rgba(255,255,255,0.72)' }} />

      <div
        style={{
          position: 'absolute',
          inset: 0,
          transform: `translateX(${panX}px) scale(${stageScale})`,
          transformOrigin: '54% 88%',
        }}
      >
        <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
          {/* Clean Left Meter Ruler (36px bold -> 360px phone razor sharp!) */}
          <line x1={182} y1={196} x2={182} y2={groundY} stroke="rgba(255,255,255,0.88)" strokeWidth={3} />
          {ticks.map((m) => {
            const y = groundY - m * pxPerM;
            return (
              <g key={m}>
                <line x1={162} y1={y} x2={182} y2={y} stroke="#FFFFFF" strokeWidth={3} />
                <text x={148} y={y + 12} textAnchor="end" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={36}>
                  {m}M
                </text>
              </g>
            );
          })}

          <defs>
            <linearGradient id="v3Gold" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#5C3906" />
              <stop offset="38%" stopColor="#FFE17A" />
              <stop offset="100%" stopColor="#3B2202" />
            </linearGradient>
            <linearGradient id="v3Hull" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#556074" />
              <stop offset="38%" stopColor="#FFFFFF" />
              <stop offset="100%" stopColor="#3E4656" />
            </linearGradient>
          </defs>

          {/* Griffin-1 (2M) - 40px bold mobile-crisp label */}
          <g transform={`translate(490, ${groundY + riseG})`}>
            <ellipse cx={0} cy={0} rx={36} ry={4} fill="rgba(12,4,34,0.55)" />
            <rect x={-26} y={-28} width={52} height={20} rx={2} fill="url(#v3Hull)" stroke="#1E2538" strokeWidth={1.4} />
            <rect x={-16} y={-24} width={32} height={12} fill="url(#v3Gold)" />
            <text x={0} y={-54} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={40}>
              GRIFFIN-1
            </text>
          </g>

          {/* Nova-C (4.3M) - 40px bold mobile-crisp label */}
          <g transform={`translate(715, ${groundY + riseN})`}>
            <ellipse cx={0} cy={0} rx={32} ry={4} fill="rgba(12,4,34,0.55)" />
            <polygon points="-13,-62 13,-62 18,-55 18,-12 -18,-12 -18,-55" fill="url(#v3Hull)" stroke="#1C2233" strokeWidth={1.4} />
            <rect x={-14} y={-48} width={28} height={22} fill="url(#v3Gold)" />
            <text x={0} y={-90} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={40}>
              NOVA-C
            </text>
          </g>

          {/* Blue Moon MK1 (8.0M) - 44px bold mobile-crisp label */}
          <g transform={`translate(970, ${groundY + riseB})`}>
            <ellipse cx={0} cy={0} rx={58} ry={5} fill="rgba(12,4,34,0.55)" />
            <text x={0} y={-160} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={44}>
              BLUE MOON MK1
            </text>
          </g>

          {/* Lunar Starship HLS (50+ M) - Safely inside top margin from Frame 0, >= 36px labels! */}
          <g transform={`translate(1310, ${groundY + riseS})`}>
            <ellipse cx={0} cy={0} rx={142} ry={9} fill="rgba(12,4,34,0.62)" />
            <text x={0} y={-772} textAnchor="middle" fill="rgba(255,255,255,0.92)" fontFamily={FONTS.display} fontWeight={700} fontSize={36} letterSpacing="0.06em">
              CONCEPT ONLY
            </text>
            <text x={0} y={-718} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={54}>
              LUNAR STARSHIP
            </text>

            {/* Animated White Height Caliper + Bare Yellow 50+ M */}
            <line x1={174} y1={-670 * caliperP} x2={174} y2={0} stroke="#FFFFFF" strokeWidth={3.5} />
            <line x1={158} y1={-670 * caliperP} x2={190} y2={-670 * caliperP} stroke="#FFFFFF" strokeWidth={3.5} opacity={caliperP} />
            <line x1={158} y1={0} x2={190} y2={0} stroke="#FFFFFF" strokeWidth={3.5} />
            <text x={208} y={-322} fill={EDITORIAL_COLORS.acidYellow} fontFamily={FONTS.display} fontWeight={700} fontSize={60} opacity={caliperP}>
              50+ M
            </text>

            {/* Clean Width Caliper 9 M */}
            <line x1={-70} y1={28} x2={70} y2={28} stroke="#FFFFFF" strokeWidth={3.5} />
            <line x1={-70} y1={16} x2={-70} y2={40} stroke="#FFFFFF" strokeWidth={3.5} />
            <line x1={70} y1={16} x2={70} y2={40} stroke="#FFFFFF" strokeWidth={3.5} />
            <text x={0} y={84} textAnchor="middle" fill="#FFFFFF" fontFamily={FONTS.display} fontWeight={700} fontSize={46}>
              9 M
            </text>
          </g>
        </svg>

        <Img
          src={staticFile('spacerace_assets/blue_moon_mk1_3d.png')}
          style={{ position: 'absolute', left: 970 - 58, top: groundY - 124 + riseB, width: 116, height: 124, objectFit: 'contain', objectPosition: 'center bottom' }}
        />
        <Img
          src={staticFile('spacerace_assets/lunar_starship_hls_3d.png')}
          style={{ position: 'absolute', left: 1310 - 152, top: groundY - 686 + riseS, width: 304, height: 688, objectFit: 'contain', objectPosition: 'center bottom' }}
        />
      </div>

      {/* Bare Yellow Title Top-Left */}
      <div style={{ position: 'absolute', left: 198, top: 68, fontFamily: FONTS.display, fontWeight: 700, fontSize: 80, color: EDITORIAL_COLORS.acidYellow, letterSpacing: '0.02em' }}>
        SIZE COMPARISON
      </div>
    </AbsoluteFill>
  );
};
