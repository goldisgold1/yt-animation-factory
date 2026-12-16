/**
 * PRIVATE MATCH TEST (Flodit PDF section 3 step 5). Never publish, never use in an episode.
 * Rebuilds @TheSpaceRaceYT "What NASA Found on Pluto" (1ozN_0gYTBk) 3:50 to 3:58 as closely as possible:
 * tilted 2.5D solar system, glowing sun, textured Kuiper Belt ring, "REFLECTIVE INDEX" title and albedo values.
 * Colours sampled from the reference frame at 3:54 (see niches/dizzy-cosmos/reference_study).
 * Everything follows the video's frame clock with seeded randomness (PDF section 14).
 */
import React, { useEffect, useState } from 'react';
import { AbsoluteFill, Easing, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { KuiperBelt3D } from './KuiperBelt3D';
import '@fontsource/barlow-condensed/800.css';
import '@fontsource/jetbrains-mono/500.css';

const C = {
  title: '#E2EA2C', // round 13: brighter lemon (Gemini)
  sunCore: '#F5F9FB',
  glowNear: '#D2B900',
  glowMid: '#7F5D0A',
  rockLit: '#A79D6E',
  peach: '#E8CB77',
  peachRim: '#D97354',
  navy: '#333EA0',
  yellow: '#F3CA17',
  orange: '#FA8717',
  purple: '#7B44AE',
  cyan: '#7FE6E0',
  grey: '#B9B9B9',
};

const FPS = 24;
const ease3 = Easing.bezier(0.215, 0.61, 0.355, 1); // power3.out
const pop = (frame: number, startS: number, durS = 0.4) =>
  interpolate(frame, [startS * FPS, (startS + durS) * FPS], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease3 });

const useFonts = () => {
  const [handle] = useState(() => delayRender('fonts'));
  useEffect(() => {
    Promise.all([
      document.fonts.load('800 80px "Barlow Condensed"'),
      document.fonts.load('500 40px "JetBrains Mono"'),
    ]).then(() => continueRender(handle)).catch(() => continueRender(handle));
  }, [handle]);
};

const Planet: React.FC<{ x: number; y: number; r: number; fill: string; rim?: string; ring?: boolean }> = ({ x, y, r, fill, rim, ring }) => (
  <g>
    {rim && <circle cx={x} cy={y} r={r + 9} fill={rim} opacity={0.9} filter="url(#soft6)" />}
    <circle cx={x} cy={y} r={r} fill={fill} />
    {ring && <circle cx={x} cy={y} r={r * 1.26} fill="none" stroke="#FFF1D6" strokeWidth={6} opacity={1} filter="url(#soft2)" />}
    {ring && <circle cx={x} cy={y} r={r * 1.14} fill="none" stroke="#D9A36A" strokeWidth={7} opacity={0.9} filter="url(#soft2)" />}
  </g>
);

const Value: React.FC<{ x: number; y: number; text: string; t: number; box?: boolean }> = ({ x, y, text, t, box }) => (
  <g opacity={t} transform={`translate(${x}, ${y + (1 - t) * 10})`}>
    {box && <rect x={-(text.length * 25 + 12) / 2} y={-30} width={text.length * 25 + 12} height={40} fill={C.purple} />}
    <text x={0} y={0} textAnchor="middle" fill={C.title} fontFamily="JetBrains Mono" fontWeight={500} fontSize={38} filter="url(#textGlow)">{text}</text>
  </g>
);

export const MT2D_PlutoKuiper: React.FC = () => {
  useFonts();
  const frame = useCurrentFrame();

  // Round 12, MEASURED on the reference (big planet tracked at 4 fps): the scene drifts 12 px over the first
  // 1.75 s (easing out), holds still, then pans steadily right at about 105 px/s from 6.35 s.
  const t = frame / FPS;
  const pan = 12 * interpolate(t, [0, 1.75], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.quad) })
    + (t <= 6.35 ? 0 : t < 6.55 ? 105 * (t - 6.35) ** 2 / 0.4 : 105 * (t - 6.45));
  // Round 12 (Gemini watched the pair): the title wipes on left to right around 2.85 to 3.2 s and all values are
  // already on screen at 3.0 s, together.
  const titleT = pop(frame, 2.85, 0.35);
  const voidT = pop(frame, 2.0, 0.35);
  const vals: [number, number, string, number, boolean?][] = [
    [134, 667, '.503', 2.9], [801, 593, '.41', 2.9], [950, 570, '.35', 2.92], [403, 795, '.14', 2.92],
    [704, 886, '.75', 2.94], [831, 906, '.30', 2.94], [1096, 804, '.15', 2.96], [1569, 640, '.72', 2.96, true],
  ];

  return (
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 40% 70%, #08080B 0%, #050507 45%, #020203 100%)' /* round 8: near-black, not navy */ }}>
      {/* back half of the 3D Kuiper Belt (KuiperBelt3D.tsx), behind the sun glow */}
      <KuiperBelt3D half="back" panX={pan} />
      <AbsoluteFill>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <defs>
          <radialGradient id="glow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#FFF6B0" stopOpacity={1} />
            <stop offset="20%" stopColor="#F2D800" stopOpacity={0.98} />
            <stop offset="34%" stopColor={C.glowNear} stopOpacity={0.86} />
            <stop offset="52%" stopColor="#9C7A06" stopOpacity={0.42} />
            <stop offset="72%" stopColor="#3A2C00" stopOpacity={0.15} />
            <stop offset="100%" stopColor="#000" stopOpacity={0} />
          </radialGradient>
          <radialGradient id="haze" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#E0A800" stopOpacity={0.5} />
            <stop offset="45%" stopColor="#B07A00" stopOpacity={0.28} />
            <stop offset="75%" stopColor="#4A3000" stopOpacity={0.1} />
            <stop offset="100%" stopColor="#000" stopOpacity={0} />
          </radialGradient>
          <filter id="soft2"><feGaussianBlur stdDeviation="2" /></filter>
          <filter id="soft6"><feGaussianBlur stdDeviation="6" /></filter>
          <filter id="soft14"><feGaussianBlur stdDeviation="14" /></filter>
          <filter id="textGlow" x="-20%" y="-40%" width="140%" height="180%">
            <feGaussianBlur in="SourceGraphic" stdDeviation="3" result="b" />
            <feColorMatrix in="b" type="matrix" values="1 0 0 0 0.1  0 1 0 0 0.05  0 0 0.4 0 0  0 0 0 0.9 0" result="warm" />
            <feMerge><feMergeNode in="warm" /><feMergeNode in="SourceGraphic" /></feMerge>
          </filter>
          <clipPath id="earthClip"><circle cx={831} cy={827} r={45} /></clipPath>
          <filter id="earthLift"><feColorMatrix type="matrix" values="1.2 0 0 0 0.12  0 2.7 0 0 0.3  0 0 2.6 0 0.38  0 0 0 1 0" /></filter>
        </defs>
        <g transform={`translate(${pan}, 0)`}>
          <ellipse cx={583} cy={740} rx={1150} ry={640} fill="url(#haze)" /> {/* round 13: wide amber-gold spill (Gemini) */}
          <ellipse cx={583} cy={735} rx={780} ry={560} fill="url(#glow)" /> {/* round 12: wider and flatter (Gemini) */}
          <circle cx={583} cy={752} r={138} fill={C.sunCore} filter="url(#soft2)" />
          <Planet x={134} y={545} r={86} fill={C.peach} rim="#C9302A" />
          <Planet x={801} y={483} r={74} fill="#F3D9A8" ring />
          <Planet x={950} y={502} r={34} fill={C.navy} />
          <Planet x={403} y={738} r={23} fill={C.grey} />
          <Planet x={704} y={812} r={40} fill={C.yellow} rim="#E07A2A" />
          <circle cx={831} cy={827} r={52} fill="#7FE6FF" opacity={0.55} filter="url(#soft6)" />
          {/* round 9: a real Earth (DC-01's planet_t1_earth.png), brightened to the reference's sunlit blue-green globe */}
          <image href={staticFile('spacerace_assets/textures/planet_t1_earth.png')} x={831 - 46} y={827 - 46} width={92} height={92}
            clipPath="url(#earthClip)" filter="url(#earthLift)" />
          <Planet x={1096} y={755} r={15} fill={C.orange} />
          <circle cx={1569} cy={589} r={24} fill="#DDEBFF" opacity={0.8 * (1 - voidT)} filter="url(#soft6)" />
          <circle cx={1569} cy={589} r={34} fill="#8E72D6" opacity={0.85 * voidT} filter="url(#soft14)" /> {/* rounds 13 to 16: a soft violet haze from 2 s, between round 14 (too tight) and 15 (too wide) */}
          <circle cx={1569} cy={589} r={9} fill="#FFFFFF" />
        </g>
      </svg>
      </AbsoluteFill>
      {/* front half of the 3D Kuiper Belt, in front of the sun and planets */}
      <KuiperBelt3D half="front" panX={pan} />
      <AbsoluteFill>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <g transform={`translate(${pan}, 0)`}>
          <text x={1135} y={482} fill={C.title} fontFamily="JetBrains Mono" fontWeight={500} fontSize={42}
            transform="rotate(3 1135 482)">KUIPER BELT</text>
          <text x={1525} y={470} fill={C.title} fontFamily="JetBrains Mono" fontWeight={500} fontSize={35}>VOID</text>
          {vals.map(([x, y, txt, s, box]) => <Value key={txt} x={x} y={y} text={txt} t={pop(frame, s, 0.2)} box={box} />)}
        </g>
        {/* title is fixed on screen while the scene drifts */}
        <clipPath id="titleWipe"><rect x={1840 - 700} y={0} width={700 * titleT} height={130} /></clipPath>
        <g clipPath="url(#titleWipe)"><g transform="translate(1840, 78)">
          <text x={0} y={0} textAnchor="end" fill={C.title} fontFamily="Barlow Condensed" fontWeight={800} fontSize={82}
            style={{ paintOrder: 'stroke' }} stroke="#E2EA2C" strokeWidth={1}>REFLECTIVE INDEX</text>
        </g></g>
      </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
