import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from 'remotion';
import { assertSceneClearance } from './layoutGuards';
import { BrandThemeId, getEngineTheme } from '../tokens';
import '@fontsource/oswald/700.css';
import '@fontsource/barlow-condensed/500.css';
import '@fontsource/barlow-condensed/600.css';
import '@fontsource/barlow-condensed/700.css';

interface MissionDot {
  label: string;
  year: string;
  status: 'pass' | 'fail' | 'planned';
}

interface NationRow {
  name: string;
  agency: string;
  flagColors: [string, string, string];
  flagStyle: 'usa' | 'japan' | 'india' | 'russia' | 'china';
  missions: MissionDot[];
}

const ROWS: NationRow[] = [
  {
    name: 'INTUITIVE MACHINES',
    agency: 'USA · COMMERCIAL',
    flagColors: ['#B22234', '#FFFFFF', '#3C3B6E'],
    flagStyle: 'usa',
    missions: [
      { label: 'IM-1', year: '2024', status: 'fail' },
      { label: 'IM-2', year: '2025', status: 'fail' },
    ],
  },
  {
    name: 'JAPAN',
    agency: 'JAXA + ISPACE',
    flagColors: ['#FFFFFF', '#BC002D', '#FFFFFF'],
    flagStyle: 'japan',
    missions: [
      { label: 'OMOTENASHI', year: '2022', status: 'fail' },
      { label: 'HAKUTO-R', year: '2023', status: 'fail' },
      { label: 'RESILIENCE', year: '2025', status: 'fail' },
    ],
  },
  {
    name: 'INDIA',
    agency: 'ISRO',
    flagColors: ['#FF9933', '#FFFFFF', '#138808'],
    flagStyle: 'india',
    missions: [
      { label: 'VIKRAM', year: '2019', status: 'fail' },
      { label: 'CHANDRAYAAN-3', year: '2023', status: 'pass' },
    ],
  },
  {
    name: 'RUSSIA',
    agency: 'USSR / ROSCOSMOS',
    flagColors: ['#FFFFFF', '#0039A6', '#D52B1E'],
    flagStyle: 'russia',
    missions: [
      { label: 'LUNA 9', year: '1966', status: 'pass' },
      { label: 'LUNA 13', year: '1966', status: 'pass' },
      { label: 'LUNA 16', year: '1970', status: 'pass' },
      { label: 'LUNA 17', year: '1970', status: 'pass' },
      { label: 'LUNA 20', year: '1972', status: 'pass' },
      { label: 'LUNA 21', year: '1973', status: 'pass' },
      { label: 'LUNA 24', year: '1976', status: 'pass' },
      { label: 'LUNA 25', year: '2023', status: 'fail' },
    ],
  },
  {
    name: 'CHINA',
    agency: 'CNSA',
    flagColors: ['#DE2910', '#FFDE00', '#DE2910'],
    flagStyle: 'china',
    missions: [
      { label: "CHANG'E 4", year: '2019', status: 'pass' },
      { label: "CHANG'E 5", year: '2020', status: 'pass' },
      { label: "CHANG'E 6", year: '2024', status: 'pass' },
      { label: "CHANG'E 7", year: '2027', status: 'planned' },
      { label: "CHANG'E 8", year: '2029', status: 'planned' },
      { label: "CHANG'E 9", year: '?', status: 'planned' },
    ],
  },
];

// Deterministic background starfield matching Still 13 clean dark-navy starry cosmos
const SCORE_STARS = Array.from({ length: 130 }).map((_, i) => {
  const s1 = Math.sin(i * 91.7 + 12.3) * 43758.5453;
  const s2 = Math.sin(i * 193.1 + 45.9) * 29481.1234;
  const s3 = Math.sin(i * 311.3 + 77.1) * 19483.7711;
  return {
    x: (s1 - Math.floor(s1)) * 1920,
    y: (s2 - Math.floor(s2)) * 1080,
    r: 0.7 + (s3 - Math.floor(s3)) * 1.5,
    op: 0.16 + (s3 - Math.floor(s3)) * 0.45,
  };
});

const FlagIcon: React.FC<{ row: NationRow; x: number; y: number }> = ({ row, x, y }) => {
  const w = 96;
  const h = 62;
  if (row.flagStyle === 'china') {
    return (
      <g>
        <rect x={x} y={y} width={w} height={h} rx={5} fill="#DE2910" />
        <polygon points={`${x + 20},${y + 10} ${x + 23},${y + 18} ${x + 31},${y + 18} ${x + 24},${y + 23} ${x + 27},${y + 31} ${x + 20},${y + 26} ${x + 13},${y + 31} ${x + 16},${y + 23} ${x + 9},${y + 18} ${x + 17},${y + 18}`} fill="#FFDE00" />
        <circle cx={x + 38} cy={y + 12} r={2.4} fill="#FFDE00" />
        <circle cx={x + 43} cy={y + 20} r={2.4} fill="#FFDE00" />
        <circle cx={x + 42} cy={y + 29} r={2.4} fill="#FFDE00" />
        <circle cx={x + 36} cy={y + 36} r={2.4} fill="#FFDE00" />
      </g>
    );
  }
  if (row.flagStyle === 'japan') {
    return (
      <g>
        <rect x={x} y={y} width={w} height={h} rx={5} fill="#F2F4F8" />
        <circle cx={x + w / 2} cy={y + h / 2} r={16} fill="#BC002D" />
      </g>
    );
  }
  if (row.flagStyle === 'usa') {
    return (
      <g>
        <rect x={x} y={y} width={w} height={h} rx={5} fill="#FFFFFF" />
        {[0, 2, 4, 6, 8].map((s) => (
          <rect key={s} x={x} y={y + s * 6.8} width={w} height={6.8} fill="#B22234" />
        ))}
        <rect x={x} y={y} width={44} height={34} rx={3} fill="#3C3B6E" />
      </g>
    );
  }
  return (
    <g>
      <clipPath id={`fl_${row.flagStyle}`}>
        <rect x={x} y={y} width={w} height={h} rx={5} />
      </clipPath>
      <g clipPath={`url(#fl_${row.flagStyle})`}>
        <rect x={x} y={y} width={w} height={h / 3} fill={row.flagColors[0]} />
        <rect x={x} y={y + h / 3} width={w} height={h / 3} fill={row.flagColors[1]} />
        <rect x={x} y={y + (2 * h) / 3} width={w} height={h / 3} fill={row.flagColors[2]} />
      </g>
    </g>
  );
};

/**
 * 2D-05: Spotlight Mission Scoreboard Matrix (1:1 @TheSpaceRaceYT Still 13 `13_2D_5nation_scoreboard_19.png`!)
 * Open starry deep-navy canvas, ZERO card boxes, authentic spotlight dimming (0.30 on inactive rows -> 1.0 on active row!).
 */
export const V2D05_SpotlightScoreboard: React.FC<{ activeRowIndex?: number; theme?: BrandThemeId }> = ({
  activeRowIndex = 4,
  theme = 'spacerace_benchmark',
}) => {
  const th = getEngineTheme(theme);
  const frame = useCurrentFrame();
  const t = frame / 24.0;
  const bracketReveal = interpolate(t, [0.4, 1.0], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const inactiveOp = interpolate(t, [0.0, 0.7], [0.85, 0.30], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const plannedPulse = 1.0 + 0.045 * Math.sin(t * 3.4);
  const starDriftX = t * 5.0;

  assertSceneClearance(
    'V2D05_SpotlightScoreboard',
    [
      { id: 'header_title', x: 88, y: 74, w: 860, h: 74 },
      { id: 'legend_row', x: 1220, y: 118, w: 620, h: 58 },
    ],
    [],
    28,
    24
  );

  return (
    <AbsoluteFill style={{ backgroundColor: th.blueprintNavy, overflow: 'hidden' }}>
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        {/* Starry deep space canvas with gentle continuous parallax */}
        {SCORE_STARS.map((s, idx) => (
          <circle
            key={idx}
            cx={(s.x + starDriftX * (0.4 + (idx % 3) * 0.25)) % 1920}
            cy={s.y}
            r={s.r}
            fill="#BFD8FF"
            opacity={s.op * (0.75 + 0.25 * Math.sin(t * 2.2 + idx))}
          />
        ))}

        {/* Top-Right Bare Icon Legend (generous 16px+ uniform icon-to-label padding, zero collision!) */}
        <g transform="translate(1236, 150)">
          <circle cx={0} cy={0} r={24} fill={th.dangerCrimson} />
          <path d="M -8 -8 L 8 8 M 8 -8 L -8 8" stroke="#FFFFFF" strokeWidth={4.5} strokeLinecap="round" />
          <text x={38} y={8} fill="rgba(255,255,255,0.92)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={24} letterSpacing="0.06em">
            CRASHED / FAILED
          </text>

          <circle cx={264} cy={0} r={24} fill={th.signalPrimary} />
          <polyline points="253,1 261,9 276,-8" fill="none" stroke="#081428" strokeWidth={4.5} strokeLinecap="round" strokeLinejoin="round" />
          <text x={302} y={8} fill="rgba(255,255,255,0.92)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={24} letterSpacing="0.06em">
            LANDED
          </text>

          <circle cx={452} cy={0} r={24} fill="none" stroke={th.signalPrimary} strokeWidth={3.2} strokeDasharray="7 5" />
          <text x={452} y={9} textAnchor="middle" fill={th.signalPrimary} fontFamily="'Oswald', sans-serif" fontWeight={700} fontSize={24}>?</text>
          <text x={492} y={8} fill="rgba(255,255,255,0.92)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={24} letterSpacing="0.06em">
            PLANNED
          </text>
        </g>

        {/* 5 Nation Rows With Uniform 118px 8-Column Alignment & Animated Spotlight Dim */}
        {ROWS.map((row, rIdx) => {
          const yCenter = rIdx < 4 ? 252 + rIdx * 136 : 876;
          const isActive = rIdx === activeRowIndex;
          const rowOp = isActive ? 1.0 : inactiveOp;
          return (
            <g key={row.name} opacity={rowOp}>
              <line x1={88} y1={yCenter + 66} x2={1832} y2={yCenter + 66} stroke="rgba(255,255,255,0.16)" strokeWidth={1.2} />

              <FlagIcon row={row} x={88} y={yCenter - 32} />

              <text x={212} y={yCenter - 2} fill="#FFFFFF" fontFamily="'Oswald', sans-serif" fontWeight={700} fontSize={36} letterSpacing="0.02em">
                {row.name}
              </text>
              <text x={212} y={yCenter + 28} fill="rgba(215,228,248,0.82)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={23} letterSpacing="0.08em">
                {row.agency}
              </text>

              {row.missions.map((m, mIdx) => {
                const mx = 758 + mIdx * 118;
                const my = yCenter - 10;
                const pop = isActive
                  ? interpolate(t, [0.1 + mIdx * 0.08, 0.35 + mIdx * 0.08], [0.75, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) })
                  : 1.0;
                const extraScale = isActive && m.status === 'planned' ? plannedPulse : 1.0;
                return (
                  <g key={m.label} transform={`translate(${mx}, ${my}) scale(${(pop * extraScale).toFixed(3)}) translate(${-mx}, ${-my})`}>
                    {m.status === 'fail' && (
                      <>
                        <circle cx={mx} cy={my} r={27} fill={th.dangerCrimson} />
                        <path d={`M ${mx - 10} ${my - 10} L ${mx + 10} ${my + 10} M ${mx + 10} ${my - 10} L ${mx - 10} ${my + 10}`} stroke="#FFFFFF" strokeWidth={4.5} strokeLinecap="round" />
                      </>
                    )}
                    {m.status === 'pass' && (
                      <>
                        <circle cx={mx} cy={my} r={27} fill={th.signalPrimary} />
                        <polyline points={`${mx - 11},${my + 1} ${mx - 2},${my + 10} ${mx + 13},${my - 9}`} fill="none" stroke="#081428" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
                      </>
                    )}
                    {m.status === 'planned' && (
                      <>
                        <circle cx={mx} cy={my} r={26} fill="none" stroke={th.signalPrimary} strokeWidth={3.5} strokeDasharray="7 6" />
                        <text x={mx} y={my + 9} textAnchor="middle" fill={th.signalPrimary} fontFamily="'Oswald', sans-serif" fontWeight={700} fontSize={26}>?</text>
                      </>
                    )}
                    <text x={mx} y={my + 48} textAnchor="middle" fill="#FFFFFF" fontFamily="'Barlow Condensed', sans-serif" fontWeight={700} fontSize={isActive ? 23 : 19} letterSpacing="0.04em">
                      {m.label}
                    </text>
                    <text x={mx} y={my + 70} textAnchor="middle" fill="rgba(220,232,250,0.84)" fontFamily="'Barlow Condensed', sans-serif" fontWeight={600} fontSize={isActive ? 21 : 18}>
                      {m.year}
                    </text>
                  </g>
                );
              })}

              {/* Signature Accent Bracket Spanning Uniformly Over Columns 3..5 */}
              {isActive && (
                <g opacity={bracketReveal}>
                  <polyline points="1076,824 1076,812 1384,812 1384,824" fill="none" stroke={th.signalPrimary} strokeWidth={3.2} />
                  <text x={1230} y={798} textAnchor="middle" fill={th.signalPrimary} fontFamily="'Oswald', sans-serif" fontWeight={700} fontSize={28} letterSpacing="0.04em">
                    NEXT: THE SOUTH POLE
                  </text>
                </g>
              )}
            </g>
          );
        })}
      </svg>

      {/* BARE BOLD TITLE TOP-LEFT */}
      <div
        style={{
          position: 'absolute',
          left: 88,
          top: 70,
          fontFamily: "'Oswald', sans-serif",
          fontWeight: 700,
          fontSize: 70,
          lineHeight: 1.0,
          color: th.signalPrimary,
          letterSpacing: '0.01em',
        }}
      >
        MOON LANDING TRACK RECORD
      </div>
    </AbsoluteFill>
  );
};

export const Step4A_2D05_Still: React.FC = () => <V2D05_SpotlightScoreboard />;
