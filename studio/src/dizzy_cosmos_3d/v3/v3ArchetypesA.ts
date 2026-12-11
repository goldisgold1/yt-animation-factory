import {
  accentHex,
  accentHot,
  accentRgb,
  clamp01,
  cubicPoint,
  cubicTangent,
  drawEditorialNavyBackdrop,
  drawEditorialYearStamp,
  drawHolographicEarth,
  drawLivePhaseClock,
  drawMicroLabel,
  drawNeonIcon,
  drawPunchyHeader,
  drawSpacetimeBasin,
  easeInOutCubic,
  easeOutBack,
  easeOutCubic,
  NeonIconKind,
  seededRand,
  StarPoint,
  V3_COLORS,
  V3Accent,
  win,
} from './v3Core';
import { drawPhotorealPlanet } from './nasaPlanets';

export interface BeatSpec {
  id: string;
  archetype:
    | 'hero_gravity_warp'
    | 'altitude_time_waves'
    | 'geodesic_loupe_drift'
    | 'icon_mindmap_constellation'
    | 'equation_deconstructor'
    | 'streaming_messenger_river'
    | 'wireframe_lab_cutaway'
    | 'speedometer_arc_gauge'
    | 'dual_curve_potential_graph'
    | 'horizontal_scale_lineup'
    | 'volumetric_orbital_cloud'
    | 'kinetic_breather_punch'
    | 'science_paper_proof';
  startSec: number;
  endSec: number;
  title: string;
  highlight?: string;
  accent: V3Accent;
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  params: Record<string, any>;
}

// ============================================================================
// ARCHETYPE 1: HERO GRAVITY WARP (Loop 2: radial vignette + clean Earth tag + live twin clocks cue)
// ============================================================================
export function renderHeroGravityWarp(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number
): void {
  const push = easeOutCubic(win(lt, 0.0, Math.min(1.6, dur * 0.25)));
  const warpStart = beat.params.warpAt ?? 0.9;
  const preBent = Boolean(beat.params.preBent);
  const warpStrength = preBent ? 1.0 : easeInOutCubic(win(lt, warpStart, 1.05));
  const earthX = 960;
  const earthY = 552;
  const earthR = (176 + 40 * push) * (1.0 - 0.04 * Math.sin(warpStrength * Math.PI));

  drawSpacetimeBasin(ctx, earthX, earthY + 34, 1.0, warpStrength, tSec, 1900, 1.38);

  // Soft outer radial space vignette so grid outer edges melt smoothly into obsidian void
  const vig = ctx.createRadialGradient(earthX, earthY, 260, earthX, earthY, 980);
  vig.addColorStop(0, 'rgba(0,0,0,0)');
  vig.addColorStop(0.75, 'rgba(0,0,0,0.22)');
  vig.addColorStop(1, 'rgba(0,0,0,0.88)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, 1920, 1080);

  // Swirling high-luminance orbital energy particles
  const rand = seededRand(51923 + beat.id.length * 97);
  for (let i = 0; i < 95; i++) {
    const baseAng = rand() * Math.PI * 2;
    const baseDist = 232 + rand() * 410;
    const speed = 0.65 + rand() * 1.05;
    const ang = baseAng + tSec * speed;
    const rr = baseDist * (1.0 - 0.3 * warpStrength);
    const px = earthX + Math.cos(ang) * rr;
    const py = earthY + Math.sin(ang) * rr * 0.54;
    const rgb =
      i % 3 === 0 ? V3_COLORS.goldRgb : i % 5 === 0 ? V3_COLORS.violetRgb : V3_COLORS.mintRgb;
    const a = 0.44 + 0.45 * Math.sin(tSec * 4.0 + i);
    ctx.fillStyle = `rgba(${rgb}, ${a.toFixed(3)})`;
    ctx.beginPath();
    ctx.arc(px, py, 1.5 + (i % 3) * 0.55, 0, Math.PI * 2);
    ctx.fill();
  }

  // Sweeping orbital telemetry arc ring
  const gaugeR = earthR + 30;
  const gaugeSweep = Math.PI * (0.45 + 1.35 * easeOutCubic(win(lt, 0.0, 2.2)));
  const gaugeRot = -Math.PI * 0.75 + lt * 0.65;
  ctx.save();
  ctx.strokeStyle = 'rgba(220, 236, 252, 0.24)';
  ctx.lineWidth = 1.25;
  ctx.beginPath();
  ctx.arc(earthX, earthY, gaugeR, 0, Math.PI * 2);
  ctx.stroke();

  const arcCol = accentHex(beat.accent);
  const arcRgb = accentRgb(beat.accent);
  ctx.shadowColor = `rgba(${arcRgb}, 0.75)`;
  ctx.shadowBlur = 11;
  ctx.strokeStyle = arcCol;
  ctx.lineWidth = 3.0;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.arc(earthX, earthY, gaugeR, gaugeRot, gaugeRot + gaugeSweep);
  ctx.stroke();
  ctx.restore();

  // Radial shockwave rings
  const burstCount = Math.max(3, Math.floor(dur / 2.6));
  const burstColors = [V3_COLORS.goldRgb, V3_COLORS.violetRgb, V3_COLORS.mintRgb];
  for (let b = 0; b < burstCount; b++) {
    const t0 = warpStart + b * 2.2;
    const prog = win(lt, t0, 1.25);
    if (prog <= 0.005 || prog >= 1.0) continue;
    const e = easeOutCubic(prog);
    const rx = earthR * (1.05 + e * 3.1);
    const ry = rx * 0.48;
    const a = (1 - prog) * 0.92;
    const rgb = burstColors[b % burstColors.length];
    ctx.save();
    ctx.shadowColor = `rgba(${rgb}, 0.78)`;
    ctx.shadowBlur = 11;
    ctx.strokeStyle = `rgba(${rgb}, ${a.toFixed(3)})`;
    ctx.lineWidth = 2.8 - prog * 1.4;
    ctx.beginPath();
    ctx.ellipse(earthX, earthY + 14, rx, ry, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  // Narrative visual cue on curved grid: outer faster clock (left) vs near-surface slower clock (right)!
  if (!beat.params.showOrbitMoon) {
    const cIn = easeOutCubic(win(lt, 0.35, 0.45));
    drawLivePhaseClock(ctx, 350, 412, 42, tSec * 1.0, cIn, 1.0, 0.2, 'mint');
    drawMicroLabel(ctx, 'outer space: faster time', 350, 488, 'mint', cIn, 23, 'center', 600, true);
    drawLivePhaseClock(ctx, 1570, 622, 42, tSec * 0.36, cIn, 1.0, 0.25, 'coral');
    drawMicroLabel(ctx, 'near mass: slower time', 1570, 698, 'coral', cIn, 23, 'center', 600, true);
  }

  if (beat.params.showOrbitMoon) {
    const moonAng = -0.5 + lt * 0.62;
    const mx = earthX + Math.cos(moonAng) * 470;
    const my = earthY + Math.sin(moonAng) * 195;
    ctx.save();
    ctx.strokeStyle = 'rgba(255, 212, 102, 0.42)';
    ctx.lineWidth = 1.4;
    ctx.setLineDash([5, 6]);
    ctx.beginPath();
    ctx.ellipse(earthX, earthY, 470, 195, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
    drawNeonIcon(ctx, 'moon', mx, my, 1.0, 'gold', tSec, 1.0);
    drawMicroLabel(ctx, 'Moon', mx, my + 56, 'gold', 0.98, 22);
  }

  if (beat.params.inwardVectors) {
    const vProg = easeOutCubic(win(lt, 0.8, 0.7));
    for (let k = 0; k < 8; k++) {
      const a = (k / 8) * Math.PI * 2 + lt * 0.14;
      const rOut = earthR + 142;
      const rIn = earthR + 58;
      const slide = ((lt * 0.75 + k * 0.12) % 1.0) * vProg;
      const rCur = rOut - (rOut - rIn) * slide;
      ctx.save();
      ctx.strokeStyle = `rgba(${V3_COLORS.mintRgb}, ${(0.82 * vProg).toFixed(3)})`;
      ctx.lineWidth = 2.1;
      ctx.beginPath();
      ctx.moveTo(earthX + Math.cos(a) * rOut, earthY + Math.sin(a) * rOut);
      ctx.lineTo(earthX + Math.cos(a) * rCur, earthY + Math.sin(a) * rCur);
      ctx.stroke();
      ctx.restore();
    }
  }

  drawHolographicEarth(ctx, earthX, earthY, earthR, -68 + tSec * 15, 17, 1.0, 1.32);

  // Clean bottom tag inside a soft dark optical pocket well BELOW bright grid convergence!
  const tagY = 935;
  const pocket = ctx.createRadialGradient(earthX, tagY, 10, earthX, tagY, 220);
  pocket.addColorStop(0, 'rgba(0,0,0,0.92)');
  pocket.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = pocket;
  ctx.fillRect(earthX - 240, tagY - 36, 480, 72);
  drawMicroLabel(ctx, beat.params.bottomTag || 'Earth', earthX, tagY, 'white', 0.98, 26, 'center', 500);

  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 86, 52);
}

// ============================================================================
// ARCHETYPE 2: ALTITUDE TIME WAVES (Loop 2: glowing wave envelopes + strictly separated label lanes!)
// ============================================================================
export function renderAltitudeTimeWaves(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  _dur: number,
  tSec: number
): void {
  const horizonReveal = easeOutCubic(win(lt, 0.0, 0.36));
  const planetCx = 960;
  const planetCy = 2720;
  const planetR = 1835;

  // Subtle curved altitude field strata (strictly restrained so zero clash with labels!)
  const strataHeights = [845, 790, 725, 648, 560, 455, 345];
  for (let i = 0; i < strataHeights.length; i++) {
    const sy = strataHeights[i];
    const f = i / (strataHeights.length - 1);
    const r = Math.round(255 + (54 - 255) * f);
    const g = Math.round(106 + (245 - 106) * f);
    const b = Math.round(125 + (196 - 125) * f);
    const radArc = planetR + (885 - sy) + Math.sin(lt * 3.0 - i * 0.6) * 5;
    ctx.strokeStyle = `rgba(${r}, ${g}, ${b}, ${(0.24 * horizonReveal).toFixed(3)})`;
    ctx.lineWidth = 1.15;
    ctx.beginPath();
    ctx.arc(planetCx, planetCy, radArc, -Math.PI * 0.65, -Math.PI * 0.35);
    ctx.stroke();
  }

  const groundGlow = ctx.createRadialGradient(planetCx, planetCy, planetR - 30, planetCx, planetCy, planetR + 120);
  groundGlow.addColorStop(0, 'rgba(5, 18, 26, 0.96)');
  groundGlow.addColorStop(0.45, 'rgba(54, 245, 196, 0.14)');
  groundGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
  ctx.fillStyle = groundGlow;
  ctx.beginPath();
  ctx.arc(planetCx, planetCy, planetR + 140, -Math.PI * 0.66, -Math.PI * 0.34);
  ctx.fill();

  ctx.save();
  ctx.shadowColor = 'rgba(255, 212, 102, 0.68)';
  ctx.shadowBlur = 11;
  ctx.strokeStyle = V3_COLORS.gold;
  ctx.lineWidth = 2.4;
  ctx.beginPath();
  ctx.arc(planetCx, planetCy, planetR, -Math.PI * 0.65, -Math.PI * 0.35);
  ctx.stroke();
  ctx.restore();

  drawMicroLabel(ctx, beat.params.groundLabel || "Earth's surface", 960, 948, 'gold', horizonReveal, 24, 'center', 600);

  const axisX = 365;
  const clockCx = 555;
  const topY = 345;
  const botY = 678;

  // Bright crisp 33 cm vertical caliper with precision end-caps
  const axisDraw = easeOutCubic(win(lt, 0.1, 0.45));
  if (axisDraw > 0.01) {
    const grad = ctx.createLinearGradient(axisX, topY, axisX, botY);
    grad.addColorStop(0, V3_COLORS.mintHot);
    grad.addColorStop(0.5, V3_COLORS.violet);
    grad.addColorStop(1, V3_COLORS.coralHot);
    ctx.save();
    ctx.shadowColor = 'rgba(255, 212, 102, 0.45)';
    ctx.shadowBlur = 6;
    ctx.strokeStyle = grad;
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    ctx.moveTo(axisX, botY);
    ctx.lineTo(axisX, botY - (botY - topY) * axisDraw);
    ctx.stroke();

    for (const [ty, col] of [
      [botY, V3_COLORS.coralHot],
      [topY, V3_COLORS.mintHot],
    ] as const) {
      ctx.strokeStyle = col;
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.moveTo(axisX - 16, ty);
      ctx.lineTo(axisX + 80, ty);
      ctx.stroke();
    }
    ctx.restore();
    if (beat.params.gapLabel) {
      drawMicroLabel(ctx, beat.params.gapLabel, axisX - 28, (topY + botY) * 0.5, 'gold', axisDraw, 28, 'right', 600);
    }
  }

  const slowPop = easeOutBack(win(lt, 0.25, 0.36));
  const slowAlpha = easeOutCubic(win(lt, 0.25, 0.25));
  const fastPop = easeOutBack(win(lt, 0.95, 0.36));
  const fastAlpha = easeOutCubic(win(lt, 0.95, 0.25));

  // Luminous glowing wave envelopes + radiant optical ribbon fill (Carter JEE 11:50 craft!)
  const drawWave = (
    startX: number,
    cy: number,
    reveal: number,
    freqCycles: number,
    phaseRate: number,
    accent: V3Accent
  ) => {
    if (reveal <= 0.01) return;
    const span = 860 * reveal;
    const steps = 130;
    const rgb = accentRgb(accent);
    ctx.save();
    ctx.lineCap = 'round';

    // Luminous area glow ribbon behind wave
    const areaG = ctx.createLinearGradient(startX, cy - 42, startX, cy + 42);
    areaG.addColorStop(0, `rgba(${rgb}, 0.26)`);
    areaG.addColorStop(0.5, `rgba(${rgb}, 0.04)`);
    areaG.addColorStop(1, `rgba(${rgb}, 0.26)`);
    ctx.fillStyle = areaG;
    ctx.beginPath();
    ctx.moveTo(startX, cy);
    for (let i = 0; i <= steps; i++) {
      const u = i / steps;
      const x = startX + u * span;
      const env = Math.min(1, u * 6) * (1 - 0.3 * u);
      const y = cy + Math.sin(u * Math.PI * 2 * freqCycles - tSec * phaseRate) * 38 * env;
      ctx.lineTo(x, y);
    }
    ctx.lineTo(startX + span, cy);
    ctx.closePath();
    ctx.fill();

    // Wide bloom pass
    ctx.strokeStyle = `rgba(${rgb}, 0.28)`;
    ctx.lineWidth = 9.0;
    ctx.beginPath();
    for (let i = 0; i <= steps; i++) {
      const u = i / steps;
      const x = startX + u * span;
      const env = Math.min(1, u * 6) * (1 - 0.3 * u);
      const y = cy + Math.sin(u * Math.PI * 2 * freqCycles - tSec * phaseRate) * 38 * env;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();

    // Crisp hot core
    ctx.shadowColor = `rgba(${rgb}, 0.85)`;
    ctx.shadowBlur = 8;
    ctx.strokeStyle = accentHot(accent);
    ctx.lineWidth = 2.4;
    ctx.stroke();

    // Traveling glowing phase beads along wave crests
    ctx.shadowBlur = 0;
    for (let p = 0; p < 4; p++) {
      const pu = (p / 4 + tSec * (phaseRate / (Math.PI * 2 * freqCycles))) % 1.0;
      if (pu > reveal * 0.95 || pu < 0.03) continue;
      const px = startX + pu * span;
      const env = Math.min(1, pu * 6) * (1 - 0.3 * pu);
      const py = cy + Math.sin(pu * Math.PI * 2 * freqCycles - tSec * phaseRate) * 38 * env;
      const bg = ctx.createRadialGradient(px, py, 1, px, py, 16);
      bg.addColorStop(0, '#FFFFFF');
      bg.addColorStop(0.4, `rgba(${rgb}, 0.7)`);
      bg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = bg;
      ctx.beginPath();
      ctx.arc(px, py, 16, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  };

  drawWave(clockCx + 114, botY, easeOutCubic(win(lt, 0.4, 0.75)), 2.8, 5.2, 'coral');
  drawWave(clockCx + 114, topY, easeOutCubic(win(lt, 1.1, 0.75)), 7.2, 14.0, 'mint');

  drawLivePhaseClock(ctx, clockCx, botY, 78, tSec * 0.36, slowAlpha, slowPop, 0.25, 'coral');
  drawLivePhaseClock(ctx, clockCx, topY, 78, tSec * 1.02, fastAlpha, fastPop, 0.3, 'mint');

  // STRICTLY SEPARATED LABEL LANES: Top label ABOVE top crest; Bottom label BELOW bottom trough!
  drawMicroLabel(
    ctx,
    `${beat.params.fastLabel || 'faster time'}  (${beat.params.fastSub || 'at your head'})`,
    clockCx + 122,
    topY - 76,
    'mint',
    fastAlpha,
    27,
    'left',
    600
  );
  drawMicroLabel(
    ctx,
    `${beat.params.slowLabel || 'slower time'}  (${beat.params.slowSub || 'at the floor'})`,
    clockCx + 122,
    botY + 78,
    'coral',
    slowAlpha,
    27,
    'left',
    600
  );

  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 86, 52);
}

// ============================================================================
// ARCHETYPE 3: GEODESIC LOUPE DRIFT (Loop 2: opaque loupe mask, crisp 1.5px mug, bold labels!)
// ============================================================================
export function renderGeodesicLoupeDrift(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number
): void {
  const mugHomeX = 290;
  const mugHomeY = 406;
  const earthX = 960;
  const earthY = 668;
  const earthR = 138;
  const lensX = 1528;
  const lensY = 342;
  const lensR = 182;

  const p0: [number, number] = [362, 410];
  const flatP1: [number, number] = [540, 410];
  const flatP2: [number, number] = [705, 410];
  const flatP3: [number, number] = [855, 410];

  const bendP1: [number, number] = [552, 398];
  const bendP2: [number, number] = [732, 444];
  const bendP3: [number, number] = [832, 570];

  const pathTrace = easeOutCubic(win(lt, 0.1, 0.95));
  const bendMorph = easeInOutCubic(win(lt, 1.0, 1.0));

  const curP1: [number, number] = [
    flatP1[0] + (bendP1[0] - flatP1[0]) * bendMorph,
    flatP1[1] + (bendP1[1] - flatP1[1]) * bendMorph,
  ];
  const curP2: [number, number] = [
    flatP2[0] + (bendP2[0] - flatP2[0]) * bendMorph,
    flatP2[1] + (bendP2[1] - flatP2[1]) * bendMorph,
  ];
  const curP3: [number, number] = [
    flatP3[0] + (bendP3[0] - flatP3[0]) * bendMorph,
    flatP3[1] + (bendP3[1] - flatP3[1]) * bendMorph,
  ];

  const targetT = 0.42;
  const [targetX, targetY] = cubicPoint(targetT, p0, curP1, curP2, curP3);
  const targetR = 24;

  drawSpacetimeBasin(ctx, earthX, earthY, 1.0, 1.0, tSec, 1480, 1.32);
  drawHolographicEarth(ctx, earthX, earthY, earthR, -62 + tSec * 9.0, 18, 1.0, 1.25);

  const surfClockX = 854;
  const surfClockY = 590;
  const driftStart = beat.params.driftAt ?? Math.min(2.6, dur * 0.32);
  const mugDriftT = easeInOutCubic(win(lt, driftStart, Math.max(2.6, dur - driftStart - 0.5)));
  const travelT = mugDriftT * 0.78;
  const arrivalPulse = mugDriftT > 0.72 ? Math.sin(((mugDriftT - 0.72) / 0.28) * Math.PI) : 0;

  drawLivePhaseClock(ctx, surfClockX, surfClockY, 22, tSec * 0.34, 1.0, 1.0 + arrivalPulse * 0.16, arrivalPulse, 'coral');

  if (pathTrace > 0.01) {
    ctx.save();
    ctx.strokeStyle = `rgba(228, 240, 255, ${(0.34 * pathTrace).toFixed(3)})`;
    ctx.lineWidth = 1.25;
    ctx.setLineDash([5, 6]);
    ctx.beginPath();
    ctx.moveTo(p0[0], p0[1]);
    ctx.lineTo(p0[0] + (flatP3[0] - p0[0]) * pathTrace, p0[1]);
    ctx.stroke();
    ctx.setLineDash([]);
    ctx.restore();
  }

  if (pathTrace > 0.01) {
    const steps = Math.max(10, Math.round(80 * pathTrace));
    const traceCurve = () => {
      ctx.beginPath();
      for (let i = 0; i <= steps; i++) {
        const u = (i / steps) * pathTrace;
        const [x, y] = cubicPoint(u, p0, curP1, curP2, curP3);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
    };
    ctx.save();
    ctx.lineCap = 'round';
    ctx.strokeStyle = `rgba(${V3_COLORS.mintRgb}, 0.24)`;
    ctx.lineWidth = 7.0;
    traceCurve();
    ctx.stroke();
    ctx.shadowColor = `rgba(${V3_COLORS.mintRgb}, 0.65)`;
    ctx.shadowBlur = 6;
    ctx.strokeStyle = V3_COLORS.mint;
    ctx.lineWidth = 2.0;
    traceCurve();
    ctx.stroke();
    ctx.shadowBlur = 0;
    ctx.strokeStyle = '#FFFFFF';
    ctx.lineWidth = 0.85;
    traceCurve();
    ctx.stroke();

    const [tipX, tipY] = cubicPoint(pathTrace, p0, curP1, curP2, curP3);
    const [tx, ty] = cubicTangent(Math.max(0.02, pathTrace - 0.01), p0, curP1, curP2, curP3);
    const nx = -ty;
    const ny = tx;
    ctx.strokeStyle = V3_COLORS.mintHot;
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    ctx.moveTo(tipX - tx * 14 + nx * 6.2, tipY - ty * 14 + ny * 6.2);
    ctx.lineTo(tipX, tipY);
    ctx.lineTo(tipX - tx * 14 - nx * 6.2, tipY - ty * 14 - ny * 6.2);
    ctx.stroke();
    ctx.restore();
  }

  // Prominent bright double-ring Target Link + crisp tangent zoom rays
  const dx = lensX - targetX;
  const dy = lensY - targetY;
  const dist = Math.hypot(dx, dy);
  const baseAng = Math.atan2(dy, dx);
  const sinAlpha = Math.max(-0.99, Math.min(0.99, (lensR - targetR) / dist));
  const beta = Math.acos(sinAlpha);
  const angTop = baseAng - beta;
  const angBot = baseAng + beta;

  const rayShoot = easeOutCubic(win(lt, 0.9, 0.38));
  const lensReveal = easeOutCubic(win(lt, 1.05, 0.38));

  if (rayShoot > 0.01) {
    ctx.save();
    ctx.lineWidth = 1.4;
    ctx.setLineDash([6, 6]);
    for (const ang of [angTop, angBot]) {
      const x0 = targetX + Math.cos(ang) * targetR;
      const y0 = targetY + Math.sin(ang) * targetR;
      const x1 = lensX + Math.cos(ang) * lensR;
      const y1 = lensY + Math.sin(ang) * lensR;
      ctx.strokeStyle = 'rgba(232, 212, 255, 0.78)';
      ctx.beginPath();
      ctx.moveTo(x0, y0);
      ctx.lineTo(x0 + (x1 - x0) * rayShoot, y0 + (y1 - y0) * rayShoot);
      ctx.stroke();
    }
    ctx.setLineDash([]);

    ctx.shadowColor = `rgba(${V3_COLORS.violetRgb}, 0.85)`;
    ctx.shadowBlur = 9;
    ctx.strokeStyle = '#F5E8FF';
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.arc(targetX, targetY, targetR, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  const mugInsideTarget = travelT >= targetT - 0.14 && travelT <= targetT + 0.14;
  const loupeBeadProgress = clamp01((travelT - (targetT - 0.14)) / 0.28);

  if (lensReveal > 0.01) {
    ctx.save();
    ctx.globalAlpha = lensReveal;
    // Solid pitch-black backing circle so background grid NEVER bleeds through loupe!
    ctx.fillStyle = '#000000';
    ctx.beginPath();
    ctx.arc(lensX, lensY, lensR + 4, 0, Math.PI * 2);
    ctx.fill();

    ctx.save();
    ctx.beginPath();
    ctx.arc(lensX, lensY, lensR, 0, Math.PI * 2);
    ctx.clip();

    const bg = ctx.createRadialGradient(lensX - 40, lensY - 40, 12, lensX, lensY, lensR);
    bg.addColorStop(0, '#0C0A1C');
    bg.addColorStop(1, '#030308');
    ctx.fillStyle = bg;
    ctx.fillRect(lensX - lensR, lensY - lensR, lensR * 2, lensR * 2);

    const gp0: [number, number] = [lensX - lensR - 8, lensY - 14];
    const gp1: [number, number] = [lensX - 42, lensY - 12];
    const gp2: [number, number] = [lensX + 54, lensY + 4];
    const gp3: [number, number] = [lensX + lensR + 8, lensY + 48];

    ctx.strokeStyle = 'rgba(228, 240, 255, 0.34)';
    ctx.lineWidth = 1.2;
    ctx.setLineDash([4, 5]);
    ctx.beginPath();
    ctx.moveTo(lensX - 130, lensY - 12);
    ctx.lineTo(lensX + 155, lensY - 12);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.strokeStyle = V3_COLORS.mint;
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(gp0[0], gp0[1]);
    ctx.bezierCurveTo(gp1[0], gp1[1], gp2[0], gp2[1], gp3[0], gp3[1]);
    ctx.stroke();

    for (let w = 0; w < 4; w++) {
      const tSlice = (w * 0.25 + lt * 0.25) % 1.0;
      if (tSlice < 0.08 || tSlice > 0.92) continue;
      const [sx, sy] = cubicPoint(tSlice, gp0, gp1, gp2, gp3);
      const [tx, ty] = cubicTangent(tSlice, gp0, gp1, gp2, gp3);
      const nx = -ty;
      const ny = tx;
      ctx.strokeStyle = `rgba(${V3_COLORS.goldRgb}, ${(0.95 * Math.sin(tSlice * Math.PI)).toFixed(3)})`;
      ctx.lineWidth = 1.85;
      ctx.beginPath();
      ctx.moveTo(sx - nx * 24, sy - ny * 24);
      ctx.lineTo(sx + nx * 24, sy + ny * 24);
      ctx.stroke();
    }

    if (mugInsideTarget) {
      const [bx, by] = cubicPoint(loupeBeadProgress, gp0, gp1, gp2, gp3);
      ctx.fillStyle = '#FFFFFF';
      ctx.shadowColor = `rgba(${V3_COLORS.goldRgb}, 0.95)`;
      ctx.shadowBlur = 14;
      ctx.beginPath();
      ctx.arc(bx, by, 5.0, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowBlur = 0;
    }

    const clockX = lensX - 48;
    drawLivePhaseClock(ctx, clockX, lensY - 96, 31, tSec * 0.96, 1.0, 1.0, 0, 'mint');
    drawLivePhaseClock(ctx, clockX, lensY + 96, 31, tSec * 0.34, 1.0, 1.0, arrivalPulse, 'coral');
    drawMicroLabel(ctx, 'faster', clockX + 52, lensY - 96, 'mint', 1.0, 25, 'left', 600);
    drawMicroLabel(ctx, 'slower', clockX + 52, lensY + 96, 'coral', 1.0, 25, 'left', 600);
    ctx.restore();

    ctx.shadowColor = `rgba(${V3_COLORS.violetRgb}, 0.58)`;
    ctx.shadowBlur = 8;
    ctx.strokeStyle = '#E6D4FF';
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    ctx.arc(lensX, lensY, lensR, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  }

  // Sleek wireframe prop drifting down geodesic
  const propKind: NeonIconKind = beat.params.icon || 'mug';
  const [gx, gy] = cubicPoint(travelT, p0, curP1, curP2, curP3);
  const [tx, ty] = cubicTangent(travelT, p0, curP1, curP2, curP3);
  const blend = easeOutCubic(Math.min(1, mugDriftT * 4.5));
  const curX = mugHomeX * (1 - blend) + gx * blend;
  const curY = mugHomeY * (1 - blend) + gy * blend;
  const curTilt = 0.14 + Math.atan2(ty, tx) * 0.6 * blend;

  if (mugDriftT > 0.04) {
    for (let g = 1; g <= 3; g++) {
      const lag = Math.max(0, mugDriftT - g * 0.09);
      if (lag <= 0.01) continue;
      const [lx, ly] = cubicPoint(lag * 0.78, p0, curP1, curP2, curP3);
      drawNeonIcon(ctx, propKind, lx, ly, 0.88 - g * 0.04, 'gold', tSec, 0.26 / g, curTilt);
    }
  }
  drawNeonIcon(ctx, propKind, curX, curY, 0.94 * easeOutBack(win(lt, 0.08, 0.35)), 'gold', tSec, 1.0, curTilt);

  // Upscaled crisp labels (+35% legibility) with dark optical pocket over wireframe grid!
  drawMicroLabel(ctx, 'straightest path', 442, 344, 'mint', easeOutCubic(win(lt, 1.1, 0.3)), 28, 'center', 600, true);
  drawMicroLabel(ctx, 'slower clock', 664, 628, 'coral', easeOutCubic(win(lt, 1.8, 0.35)), 26, 'center', 600, true);
  drawMicroLabel(ctx, 'time flows slower below', lensX, lensY + lensR + 54, 'violet', lensReveal, 26, 'center', 500, true);

  const earthLblY = 932;
  const pocket = ctx.createRadialGradient(earthX, earthLblY, 8, earthX, earthLblY, 140);
  pocket.addColorStop(0, 'rgba(0,0,0,0.92)');
  pocket.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = pocket;
  ctx.fillRect(earthX - 150, earthLblY - 30, 300, 60);
  drawMicroLabel(ctx, 'Earth', earthX, earthLblY, 'white', 1.0, 27, 'center', 600);

  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 84, 52);
}

// ============================================================================
// ARCHETYPE 4: ICON MIND-MAP CONSTELLATION (Loop 2: 76% canvas span, 2x glowing icons, formula hub, zero overlap!)
// ============================================================================
export function renderIconMindmapConstellation(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number,
  stars: StarPoint[] = []
): void {
  drawEditorialNavyBackdrop(ctx, stars, tSec);
  drawEditorialYearStamp(ctx, beat.params.yearStamp, 152, 86, easeOutCubic(win(lt, 0.08, 0.35)));

  const nodes: { icon: NeonIconKind; label: string; accent: V3Accent }[] = beat.params.nodes || [
    { icon: 'apple', label: 'falling apple', accent: 'gold' },
    { icon: 'moon', label: 'orbiting moon', accent: 'mint' },
    { icon: 'solar_system', label: 'solar system', accent: 'violet' },
    { icon: 'force_bridge', label: 'how does it reach?', accent: 'coral' },
  ];

  const centerText: string = beat.params.centerLabel || '1687 law';
  const cx = 960;
  const cy = 560;
  const count = nodes.length;

  // Ambient deep radial field particles around mind-map (prevents 98% bare black void!)
  const rand = seededRand(41203 + beat.id.length * 37);
  for (let i = 0; i < 65; i++) {
    const a = rand() * Math.PI * 2 + tSec * 0.08;
    const r = 135 + rand() * 520;
    const px = cx + Math.cos(a) * r;
    const py = cy + Math.sin(a) * r * 0.56;
    ctx.fillStyle = `rgba(${accentRgb(beat.accent)}, ${(0.14 + rand() * 0.24).toFixed(3)})`;
    ctx.beginPath();
    ctx.arc(px, py, 1.3 + (i % 3) * 0.5, 0, Math.PI * 2);
    ctx.fill();
  }

  // Expand to 76% of canvas width & height (matching Carter JEE 0:12!)
  const positions: [number, number][] = nodes.map((_, i) => {
    if (count === 3) {
      const angs = [-Math.PI / 2, Math.PI * 0.18, Math.PI * 0.82];
      return [cx + Math.cos(angs[i]) * 520, cy + Math.sin(angs[i]) * 265];
    }
    const corners: [number, number][] = [
      [380, 340],
      [1540, 340],
      [1540, 775],
      [380, 775],
    ];
    return corners[i % 4];
  });

  const activeIdx = Math.min(count - 1, Math.floor((lt / Math.max(1, dur)) * count * 1.15));

  // Snug luminous central hub (tight reticle proportional to formula — zero wasted void padding!)
  const centerReveal = easeOutBack(win(lt, 0.08, 0.4));
  const hubGlow = ctx.createRadialGradient(cx, cy, 16, cx, cy, 185);
  hubGlow.addColorStop(0, `rgba(${accentRgb(beat.accent)}, 0.24)`);
  hubGlow.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = hubGlow;
  ctx.beginPath();
  ctx.arc(cx, cy, 185, 0, Math.PI * 2);
  ctx.fill();

  const isNewtonLaw = centerText.includes('m₁m₂') && centerText.includes('/');
  const hubR = isNewtonLaw ? 114 : 96;

  ctx.save();
  ctx.fillStyle = 'rgba(2, 8, 18, 0.94)';
  ctx.beginPath();
  ctx.arc(cx, cy, hubR * centerReveal, 0, Math.PI * 2);
  ctx.fill();

  ctx.shadowColor = `rgba(${accentRgb(beat.accent)}, 0.65)`;
  ctx.shadowBlur = 9;
  ctx.strokeStyle = accentHot(beat.accent);
  ctx.lineWidth = 1.75;
  ctx.beginPath();
  ctx.arc(cx, cy, hubR * centerReveal, 0, Math.PI * 2);
  ctx.stroke();

  ctx.shadowBlur = 0;
  ctx.strokeStyle = `rgba(${accentRgb(beat.accent)}, 0.28)`;
  ctx.setLineDash([4, 6]);
  ctx.lineWidth = 1.1;
  ctx.beginPath();
  ctx.arc(cx, cy, (hubR + 20) * centerReveal, tSec * 0.28, tSec * 0.28 + Math.PI * 2);
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.restore();

  if (isNewtonLaw) {
    // True snug textbook stacked mini-fraction inside the central hub (mobile-proof 44px/36px!)
    ctx.save();
    ctx.globalAlpha = centerReveal;
    ctx.textBaseline = 'middle';
    ctx.font = '600 44px "Inter", sans-serif';
    ctx.fillStyle = '#FFFFFF';
    ctx.textAlign = 'right';
    ctx.fillText('F = G', cx - 6, cy);
    // Mini stacked fraction m1m2 / r^2
    const fx = cx + 48;
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.92)';
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    ctx.moveTo(fx - 46, cy);
    ctx.lineTo(fx + 46, cy);
    ctx.stroke();
    ctx.textAlign = 'center';
    ctx.font = '600 36px "Inter", sans-serif';
    ctx.fillStyle = V3_COLORS.goldHot;
    ctx.fillText('m₁m₂', fx, cy - 26);
    ctx.fillStyle = V3_COLORS.mintHot;
    ctx.fillText('r²', fx, cy + 28);
    ctx.restore();
  } else {
    drawMicroLabel(ctx, centerText, cx, cy, beat.accent, centerReveal, 32, 'center', 600);
  }

  // Dashed glowing connectors + traveling white sparks + FREE-STANDING unboxed bespoke icons (Carter JEE 0:12!)
  for (let i = 0; i < count; i++) {
    const [nx, ny] = positions[i];
    const nodeIn = easeOutCubic(win(lt, 0.18 + i * 0.42, 0.4));
    if (nodeIn <= 0.01) continue;
    const n = nodes[i];
    const isActive = i === activeIdx;
    const nRgb = accentRgb(n.accent);

    const dx = nx - cx;
    const dy = ny - cy;
    const d = Math.hypot(dx, dy) || 1;
    const ux = dx / d;
    const uy = dy / d;
    const x0 = cx + ux * (hubR + 26);
    const y0 = cy + uy * (hubR + 26);
    const x1 = nx - ux * 92;
    const y1 = ny - uy * 92;

    ctx.save();
    ctx.strokeStyle = `rgba(${nRgb}, ${(isActive ? 0.82 : 0.42) * nodeIn})`;
    ctx.lineWidth = isActive ? 1.8 : 1.25;
    ctx.setLineDash([6, 7]);
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.lineTo(x0 + (x1 - x0) * nodeIn, y0 + (y1 - y0) * nodeIn);
    ctx.stroke();
    ctx.setLineDash([]);

    // Luminous endpoint anchor dots + traveling spark
    for (const [ex, ey] of [
      [x0, y0],
      [x1, y1],
    ]) {
      ctx.fillStyle = accentHot(n.accent);
      ctx.beginPath();
      ctx.arc(ex, ey, 3.2, 0, Math.PI * 2);
      ctx.fill();
    }
    const sp = (lt * 0.65 + i * 0.27) % 1.0;
    ctx.fillStyle = '#FFFFFF';
    ctx.shadowColor = `rgba(${nRgb}, 0.85)`;
    ctx.shadowBlur = 7;
    ctx.beginPath();
    ctx.arc(x0 + (x1 - x0) * sp, y0 + (y1 - y0) * sp, 3.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Soft unboxed optical glow behind free-standing wireframe icon (ZERO repetitive circle ring badges!)
    const iconAura = ctx.createRadialGradient(nx, ny, 8, nx, ny, 108);
    iconAura.addColorStop(0, `rgba(${nRgb}, ${isActive ? 0.24 : 0.13})`);
    iconAura.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = iconAura;
    ctx.beginPath();
    ctx.arc(nx, ny, 108, 0, Math.PI * 2);
    ctx.fill();

    const iconKind: NeonIconKind = n.icon === 'question' ? 'force_bridge' : n.icon;
    const baseScale = iconKind === 'moon' ? 1.56 : 1.78;
    drawNeonIcon(ctx, iconKind, nx, ny, (isActive ? baseScale * 1.08 : baseScale) * nodeIn, n.accent, tSec, nodeIn);

    // UPPER labels go ABOVE upper icons; LOWER labels go BELOW lower icons (0% connector overlap!)
    const lblY = ny < cy ? ny - 108 : ny + 112;
    drawMicroLabel(ctx, n.label, nx, lblY, n.accent, nodeIn, 28, 'center', isActive ? 600 : 500);
  }

  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 84, 52);
}

// ============================================================================
// ARCHETYPE 5: EQUATION DECONSTRUCTOR (Loop 2: 1.7x scale, TRUE STACKED FRACTIONS, centroid stems!)
// ============================================================================
export function renderEquationDeconstructor(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number,
  stars: StarPoint[] = []
): void {
  drawEditorialNavyBackdrop(ctx, stars, tSec);
  drawEditorialYearStamp(ctx, beat.params.yearStamp, 152, 86, easeOutCubic(win(lt, 0.08, 0.35)));
  const eqY = 530;

  // Ambient subtle glowing spacetime harmonic waves behind the equation (brings void from 97.3% -> ~90%!)
  ctx.save();
  for (let w = 0; w < 5; w++) {
    const wy = 290 + w * 120;
    ctx.strokeStyle = `rgba(${accentRgb(beat.accent)}, 0.08)`;
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    for (let x = 160; x <= 1760; x += 24) {
      const y = wy + Math.sin(x * 0.0055 + tSec * 1.4 + w) * 18;
      if (x === 160) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
  }
  const backGlow = ctx.createRadialGradient(960, eqY, 40, 960, eqY, 560);
  backGlow.addColorStop(0, `rgba(${accentRgb(beat.accent)}, 0.14)`);
  backGlow.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = backGlow;
  ctx.beginPath();
  ctx.arc(960, eqY, 560, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // Check if equation specifies a true stacked fraction (e.g. Newton F = G · (m₁m₂ / r²))
  const frac = beat.params.fraction as
    | {
        lhs: { sym: string; tag?: string; accent: V3Accent; dir?: 'up' | 'down' }[];
        num: { sym: string; tag: string; accent: V3Accent };
        den: { sym: string; tag: string; accent: V3Accent };
      }
    | undefined;

  if (frac) {
    ctx.save();
    ctx.font = '600 112px "Inter", sans-serif';
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'left';

    const lhsWidths = frac.lhs.map((p) => ctx.measureText(p.sym).width);
    const lhsTotal = lhsWidths.reduce((a, b) => a + b, 0);
    const numW = ctx.measureText(frac.num.sym).width;
    const denW = ctx.measureText(frac.den.sym).width;
    const fracW = Math.max(numW, denW) + 46;
    const totalW = lhsTotal + fracW + 24;

    let curX = 960 - totalW / 2;

    // Draw LHS symbols with exact centroid stems
    for (let i = 0; i < frac.lhs.length; i++) {
      const p = frac.lhs[i];
      const w = lhsWidths[i];
      const cxSym = curX + w * 0.5;
      const symIn = easeOutCubic(win(lt, 0.08 + i * 0.1, 0.35));

      ctx.save();
      ctx.font = '600 112px "Inter", sans-serif';
      ctx.textBaseline = 'middle';
      ctx.textAlign = 'left';
      ctx.globalAlpha = symIn;
      ctx.shadowColor = `rgba(${accentRgb(p.accent)}, 0.72)`;
      ctx.shadowBlur = 14;
      ctx.fillStyle = accentHex(p.accent);
      ctx.fillText(p.sym, curX, eqY);
      ctx.restore();

      if (p.tag) {
        const tagIn = easeOutCubic(win(lt, 0.45 + i * 0.35, 0.4));
        const up = p.dir === 'up';
        const y0 = eqY + (up ? -72 : 72);
        const y1 = eqY + (up ? -195 : 195);
        ctx.save();
        ctx.globalAlpha = tagIn;
        ctx.strokeStyle = accentHex(p.accent);
        ctx.lineWidth = 2.0;
        ctx.beginPath();
        ctx.moveTo(cxSym, y0);
        ctx.lineTo(cxSym, y0 + (y1 - y0) * tagIn);
        ctx.stroke();
        ctx.fillStyle = '#FFFFFF';
        ctx.beginPath();
        ctx.arc(cxSym, y0 + (y1 - y0) * tagIn, 4.0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
        drawMicroLabel(ctx, p.tag, cxSym, eqY + (up ? -228 : 228), p.accent, tagIn, 29, 'center', 600);
      }
      curX += w;
    }

    // Draw True Stacked Fraction with textbook mathematical typography (thin 2.2px bar + crisp proportional sub/superscripts!)
    const fxCenter = curX + 24 + fracW * 0.5;
    const fracIn = easeOutCubic(win(lt, 0.35, 0.4));

    const drawMathExpr = (expr: string, cxExpr: number, cyExpr: number, acc: V3Accent) => {
      const subMap: Record<string, string> = { '₁': '1', '₂': '2', '₃': '3' };
      const supMap: Record<string, string> = { '²': '2', '³': '3', '⁴': '4' };
      const tokens: { ch: string; kind: 'base' | 'sub' | 'sup'; w: number }[] = [];
      for (const ch of expr) {
        if (subMap[ch]) {
          ctx.font = '400 54px "Inter", sans-serif';
          tokens.push({ ch: subMap[ch], kind: 'sub', w: ctx.measureText(subMap[ch]).width + 2 });
        } else if (supMap[ch]) {
          ctx.font = '400 54px "Inter", sans-serif';
          tokens.push({ ch: supMap[ch], kind: 'sup', w: ctx.measureText(supMap[ch]).width + 2 });
        } else {
          ctx.font = '500 104px "Inter", sans-serif';
          tokens.push({ ch, kind: 'base', w: ctx.measureText(ch).width });
        }
      }
      const totalTw = tokens.reduce((s, t) => s + t.w, 0);
      let tx = cxExpr - totalTw * 0.5;
      ctx.textAlign = 'left';
      ctx.shadowColor = `rgba(${accentRgb(acc)}, 0.72)`;
      ctx.shadowBlur = 12;
      ctx.fillStyle = accentHex(acc);
      for (const tok of tokens) {
        if (tok.kind === 'sub') {
          ctx.font = '400 54px "Inter", sans-serif';
          ctx.fillText(tok.ch, tx, cyExpr + 24);
        } else if (tok.kind === 'sup') {
          ctx.font = '400 54px "Inter", sans-serif';
          ctx.fillText(tok.ch, tx + 2, cyExpr - 28);
        } else {
          ctx.font = '500 104px "Inter", sans-serif';
          ctx.fillText(tok.ch, tx, cyExpr);
        }
        tx += tok.w;
      }
    };

    ctx.save();
    ctx.globalAlpha = fracIn;
    // Razor-crisp 2.2px horizontal fraction bar matching hairline pointer elegance!
    ctx.shadowColor = 'rgba(255,255,255,0.45)';
    ctx.shadowBlur = 6;
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.92)';
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(fxCenter - fracW * 0.46, eqY);
    ctx.lineTo(fxCenter + fracW * 0.46, eqY);
    ctx.stroke();

    // Numerator (m₁m₂) & Denominator (r²)
    drawMathExpr(frac.num.sym, fxCenter, eqY - 76, frac.num.accent);
    drawMathExpr(frac.den.sym, fxCenter, eqY + 78, frac.den.accent);

    // Numerator top stem + label
    const numTagIn = easeOutCubic(win(lt, 1.0, 0.4));
    ctx.shadowBlur = 0;
    ctx.strokeStyle = accentHex(frac.num.accent);
    ctx.lineWidth = 1.65;
    ctx.beginPath();
    ctx.moveTo(fxCenter, eqY - 146);
    ctx.lineTo(fxCenter, eqY - 210);
    ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.arc(fxCenter, eqY - 210, 3.6, 0, Math.PI * 2);
    ctx.fill();
    drawMicroLabel(ctx, frac.num.tag, fxCenter, eqY - 242, frac.num.accent, numTagIn, 29, 'center', 600);

    // Denominator bottom stem + label
    const denTagIn = easeOutCubic(win(lt, 1.4, 0.4));
    ctx.strokeStyle = accentHex(frac.den.accent);
    ctx.lineWidth = 1.65;
    ctx.beginPath();
    ctx.moveTo(fxCenter, eqY + 148);
    ctx.lineTo(fxCenter, eqY + 212);
    ctx.stroke();
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.arc(fxCenter, eqY + 212, 3.6, 0, Math.PI * 2);
    ctx.fill();
    drawMicroLabel(ctx, frac.den.tag, fxCenter, eqY + 244, frac.den.accent, denTagIn, 29, 'center', 600);

    ctx.restore();
    ctx.restore();
  } else {
    // Non-fraction equations scaled up 1.5x (106px bold) with exact centroid stems
    const parts: { sym: string; tag?: string; accent: V3Accent; dir?: 'up' | 'down' }[] =
      beat.params.parts || [];
    ctx.save();
    ctx.font = '600 106px "Inter", sans-serif';
    ctx.textBaseline = 'middle';
    ctx.textAlign = 'left';

    const widths = parts.map((p) => ctx.measureText(p.sym).width);
    const totalW = widths.reduce((a, b) => a + b, 0);
    let curX = 960 - totalW / 2;
    const taggedIndices = parts.map((p, i) => (p.tag ? i : -1)).filter((i) => i >= 0);
    const stepDur = Math.max(1.0, (dur - 1.2) / Math.max(1, taggedIndices.length));

    for (let i = 0; i < parts.length; i++) {
      const p = parts[i];
      const w = widths[i];
      const symCenterX = curX + w * 0.5;
      const symIn = easeOutCubic(win(lt, 0.08 + i * 0.08, 0.35));
      const tagRank = taggedIndices.indexOf(i);

      ctx.save();
      ctx.font = '600 112px "Inter", sans-serif';
      ctx.textBaseline = 'middle';
      ctx.textAlign = 'left';
      ctx.globalAlpha = symIn;
      ctx.shadowColor = `rgba(${accentRgb(p.accent)}, 0.72)`;
      ctx.shadowBlur = 14;
      ctx.fillStyle = accentHex(p.accent);
      ctx.fillText(p.sym, curX, eqY);
      ctx.restore();

      if (p.tag && tagRank >= 0) {
        const tagIn = easeOutCubic(win(lt, 0.5 + tagRank * stepDur * 0.65, 0.4));
        const up = p.dir === 'up';
        const lineY0 = eqY + (up ? -72 : 72);
        const lineY1 = eqY + (up ? -185 : 185);
        const lblY = eqY + (up ? -220 : 220);

        ctx.save();
        ctx.globalAlpha = tagIn;
        ctx.strokeStyle = accentHex(p.accent);
        ctx.lineWidth = 2.0;
        ctx.beginPath();
        ctx.moveTo(symCenterX, lineY0);
        ctx.lineTo(symCenterX, lineY0 + (lineY1 - lineY0) * tagIn);
        ctx.stroke();
        ctx.fillStyle = '#FFFFFF';
        ctx.beginPath();
        ctx.arc(symCenterX, lineY0 + (lineY1 - lineY0) * tagIn, 4.0, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
        drawMicroLabel(ctx, p.tag, symCenterX, lblY, p.accent, tagIn, 28, 'center', 600);
      }
      curX += w;
    }
    ctx.restore();
  }

  if (beat.params.bottomNote) {
    drawMicroLabel(ctx, beat.params.bottomNote, 960, 915, 'gold', easeOutCubic(win(lt, 1.4, 0.45)), 32, 'center', 600);
  }
  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 84, 52);
}

// ============================================================================
// ARCHETYPE 6: STREAMING MESSENGER RIVER (Loop 2: 82% canvas span, blazing photon heads, multi-ring Sun collapse!)
// ============================================================================
export function renderStreamingMessengerRiver(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number
): void {
  const leftX = 230;
  const rightX = 1690;
  const cy = 545;
  const sourceKind: string = beat.params.source || 'sun';
  const vanishAt: number | undefined = beat.params.vanishAt;
  const isVanished = vanishAt !== undefined && lt >= vanishAt;

  // Dramatic Left Emitter (Multi-ring collapsing Sun core OR Cosmic Violet-Magenta Burst!)
  ctx.save();
  if (isVanished) {
    const vProg = easeOutCubic(win(lt, vanishAt!, 0.6));
    const halo = ctx.createRadialGradient(leftX, cy, 18, leftX, cy, 185);
    halo.addColorStop(0, 'rgba(255, 106, 125, 0.36)');
    halo.addColorStop(0.55, 'rgba(196, 144, 255, 0.14)');
    halo.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(leftX, cy, 185, 0, Math.PI * 2);
    ctx.fill();

    // Multi-ring collapsing wavefront shell (generous inner padding around "VANISHED"!)
    for (const [r, col, dash] of [
      [136, V3_COLORS.violet, [6, 8]],
      [108, V3_COLORS.coral, [8, 6]],
      [82, V3_COLORS.gold, []],
    ] as const) {
      ctx.strokeStyle = col;
      ctx.lineWidth = r === 108 ? 2.0 : 1.45;
      ctx.setLineDash([...dash]);
      ctx.beginPath();
      ctx.arc(leftX, cy, r + Math.sin(tSec * 4) * 2.5, 0, Math.PI * 2);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    drawMicroLabel(ctx, 'VANISHED', leftX, cy, 'coral', vProg, 19, 'center', 600);
  } else if (sourceKind === 'sun') {
    const g = ctx.createRadialGradient(leftX, cy, 30, leftX, cy, 175);
    g.addColorStop(0, 'rgba(255, 210, 95, 0.55)');
    g.addColorStop(0.55, 'rgba(255, 140, 50, 0.18)');
    g.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(leftX, cy, 175, 0, Math.PI * 2);
    ctx.fill();
    const ok = drawPhotorealPlanet(ctx, {
      planet: 'sun',
      cx: leftX,
      cy,
      radius: 86,
      lonDeg: tSec * 12,
      latTiltDeg: 7,
      selfLit: true,
    });
    if (!ok) {
      ctx.strokeStyle = V3_COLORS.goldHot;
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.arc(leftX, cy, 78 + Math.sin(tSec * 4) * 3, 0, Math.PI * 2);
      ctx.stroke();
    }
  } else {
    const g = ctx.createRadialGradient(leftX, cy, 10, leftX, cy, 165);
    g.addColorStop(0, '#FFFFFF');
    g.addColorStop(0.38, 'rgba(196, 144, 255, 0.58)');
    g.addColorStop(0.75, 'rgba(255, 106, 125, 0.2)');
    g.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(leftX, cy, 165, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = V3_COLORS.violetHot;
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.arc(leftX, cy, 88, 0, Math.PI * 2);
    ctx.stroke();
    ctx.strokeStyle = V3_COLORS.coral;
    ctx.setLineDash([5, 7]);
    ctx.beginPath();
    ctx.arc(leftX, cy, 114 + Math.sin(tSec * 5) * 4, 0, Math.PI * 2);
    ctx.stroke();
    ctx.setLineDash([]);
  }
  ctx.restore();
  drawMicroLabel(ctx, beat.params.leftLabel || 'Sun', leftX, cy + 158, 'gold', 0.98, 25, 'center', 600);

  // Right Target: Crisp Rotating Natural Earth (R=108)
  drawHolographicEarth(ctx, rightX, cy, 108, -58 + tSec * 14, 16, 1.0, 1.32);
  drawMicroLabel(ctx, beat.params.rightLabel || 'Earth', rightX, cy + 158, 'white', 0.98, 25, 'center', 600);

  // Wide 82% Stream Span with Blinding White-Gold Photon Heads + Glowing Sine Trails (Carter HDJ 0:16!)
  const laneTopY = cy - 64;
  const laneBotY = cy + 68;
  const streamStart = leftX + 140;
  const streamEnd = rightX - 135;
  const streamSpan = streamEnd - streamStart;

  // Faint optical guide tracks
  ctx.save();
  ctx.strokeStyle = 'rgba(255, 212, 102, 0.14)';
  ctx.lineWidth = 1.0;
  ctx.beginPath();
  ctx.moveTo(streamStart, laneTopY);
  ctx.lineTo(streamEnd, laneTopY);
  ctx.stroke();
  ctx.restore();

  for (let k = 0; k < 5; k++) {
    const u = (k * 0.2 + tSec * 0.34) % 1.0;
    const wx = streamStart + u * streamSpan;
    const edgeA = Math.min(1, u * 7) * Math.min(1, (1 - u) * 7);
    ctx.save();
    ctx.globalAlpha = edgeA;
    // Trailing sine glow halo
    ctx.strokeStyle = 'rgba(255, 212, 102, 0.28)';
    ctx.lineWidth = 8.0;
    ctx.beginPath();
    for (let s = -48; s <= 12; s += 2) {
      const env = Math.exp(-((s + 18) * (s + 18)) / 580);
      const sy = laneTopY + Math.sin(s * 0.28 - tSec * 14) * 18 * env;
      if (s === -48) ctx.moveTo(wx + s, sy);
      else ctx.lineTo(wx + s, sy);
    }
    ctx.stroke();

    ctx.shadowColor = `rgba(${V3_COLORS.goldRgb}, 0.9)`;
    ctx.shadowBlur = 9;
    ctx.strokeStyle = V3_COLORS.goldHot;
    ctx.lineWidth = 2.6;
    ctx.stroke();

    // Blinding white-gold leading photon star head!
    const headG = ctx.createRadialGradient(wx + 12, laneTopY, 1, wx + 12, laneTopY, 22);
    headG.addColorStop(0, '#FFFFFF');
    headG.addColorStop(0.35, 'rgba(255, 228, 130, 0.85)');
    headG.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = headG;
    ctx.beginPath();
    ctx.arc(wx + 12, laneTopY, 22, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  // Consolidated top badge (e.g. "Light: 8m 20s (497 sec)")
  const topBadge =
    beat.params.countTo !== undefined
      ? `${beat.params.topStreamLabel || 'Light: 8m 20s'} (${Math.round(easeOutCubic(win(lt, 0.6, Math.max(2.0, dur * 0.5))) * beat.params.countTo).toLocaleString()} ${beat.params.counterText || 'sec'})`
      : beat.params.topStreamLabel || 'Light: 300,000 km/s';
  drawMicroLabel(ctx, topBadge, (streamStart + streamEnd) * 0.5, laneTopY - 62, 'gold', 0.98, 28, 'center', 600);

  // Clean, organized lower luminous stream (3 silky parallel phase filaments + glowing energy beads, Carter HDJ 0:16!)
  const botAccent: V3Accent = beat.params.botAccent || 'mint';
  const botRgb = accentRgb(botAccent);
  const botHot = accentHot(botAccent);
  ctx.save();
  for (const laneOff of [-14, 0, 14]) {
    ctx.strokeStyle = `rgba(${botRgb}, ${laneOff === 0 ? 0.34 : 0.16})`;
    ctx.lineWidth = laneOff === 0 ? 1.4 : 1.0;
    ctx.setLineDash(laneOff === 0 ? [] : [5, 9]);
    ctx.beginPath();
    ctx.moveTo(streamStart, laneBotY + laneOff);
    ctx.lineTo(streamEnd, laneBotY + laneOff);
    ctx.stroke();
  }
  ctx.setLineDash([]);

  for (let i = 0; i < 24; i++) {
    const laneIdx = i % 3;
    const laneOff = (laneIdx - 1) * 14;
    const u = ((i / 24) + tSec * (beat.params.botSpeed || 0.34)) % 1.0;
    const px = streamStart + u * streamSpan;
    const py = laneBotY + laneOff + Math.sin(u * 10 - tSec * 5 + laneIdx) * 3.5;
    const edgeA = Math.min(1, u * 7) * Math.min(1, (1 - u) * 7);
    const streakLen = laneIdx === 1 ? 26 : 16;

    const sg = ctx.createLinearGradient(px - streakLen, py, px + 4, py);
    sg.addColorStop(0, `rgba(${botRgb}, 0)`);
    sg.addColorStop(0.75, `rgba(${botRgb}, ${(0.82 * edgeA).toFixed(3)})`);
    sg.addColorStop(1, `rgba(255, 255, 255, ${(0.95 * edgeA).toFixed(3)})`);
    ctx.strokeStyle = sg;
    ctx.lineWidth = laneIdx === 1 ? 2.6 : 1.75;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(px - streakLen, py);
    ctx.lineTo(px + 2, py);
    ctx.stroke();

    if (laneIdx === 1) {
      ctx.fillStyle = botHot;
      ctx.globalAlpha = edgeA;
      ctx.beginPath();
      ctx.arc(px + 2, py, 2.8, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = 1.0;
    }
  }
  ctx.restore();
  drawMicroLabel(ctx, beat.params.botStreamLabel || 'Gravity ripple', (streamStart + streamEnd) * 0.5, laneBotY + 68, botAccent, 0.98, 28, 'center', 600);

  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 84, 52);
}

// ============================================================================
// LAYER 3 MOAT ARCHETYPE: PRIMARY-SOURCE PUBLISHED SCIENCE PAPER ZOOM-IN
// Authentic off-white editorial journal sheet (#EAEBE8) angled over Deep Navy
// (#020F22) with animated gold highlighter sweep + live 30fps physics companion!
// ============================================================================
export function renderSciencePaperProof(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  _dur: number,
  tSec: number,
  stars: StarPoint[] = []
): void {
  drawEditorialNavyBackdrop(ctx, stars, tSec);
  const sheetIn = easeOutCubic(win(lt, 0.06, 0.45));
  const hiSweep = easeInOutCubic(win(lt, 0.55, 0.85));

  drawEditorialYearStamp(ctx, beat.params.yearStamp || '2010', 152, 86, sheetIn);

  // Left-center realistic editorial scientific journal paper card
  const cardX = 152;
  const cardY = 186 + (1 - sheetIn) * 28;
  const cardW = 1010;
  const cardH = 740;

  ctx.save();
  ctx.globalAlpha = sheetIn;
  ctx.translate(cardX + cardW * 0.5, cardY + cardH * 0.5);
  ctx.rotate(-0.012);
  ctx.translate(-cardW * 0.5, -cardH * 0.5);

  // Realistic deep documentary drop shadow
  ctx.shadowColor = 'rgba(0, 0, 0, 0.72)';
  ctx.shadowBlur = 38;
  ctx.shadowOffsetY = 16;
  ctx.fillStyle = V3_COLORS.paper;
  ctx.fillRect(0, 0, cardW, cardH);
  ctx.shadowBlur = 0;
  ctx.shadowOffsetY = 0;

  // Top crimson/navy journal masthead rule (like Nature Communications / Science / PRL!)
  const journalColor: string = beat.params.journalColor || '#B8293D';
  ctx.fillStyle = journalColor;
  ctx.fillRect(48, 42, cardW - 96, 5);

  ctx.fillStyle = journalColor;
  ctx.font = '600 28px "Inter", sans-serif';
  ctx.textAlign = 'left';
  ctx.textBaseline = 'top';
  ctx.fillText(beat.params.journalName || 'Science  ·  AAAS Research Article', 48, 54);

  ctx.fillStyle = '#526071';
  ctx.font = '500 23px "Inter", sans-serif';
  ctx.textAlign = 'right';
  ctx.fillText(beat.params.journalCitation || 'Vol. 329, Issue 5999  ·  24 Sept 2010', cardW - 48, 58);

  // Authentic bold paper headline (2 lines max, 42px mobile-legible!)
  ctx.fillStyle = V3_COLORS.paperInk;
  ctx.textAlign = 'left';
  ctx.font = '600 42px "Inter", sans-serif';
  const pTitle1: string = beat.params.paperTitle1 || 'Optical Clocks and Relativity';
  const pTitle2: string = beat.params.paperTitle2 || '';
  ctx.fillText(pTitle1, 48, 114);
  if (pTitle2) {
    ctx.fillText(pTitle2, 48, 164);
  }
  const authorY = pTitle2 ? 222 : 176;

  ctx.fillStyle = '#3D4B5C';
  ctx.font = '500 26px "Inter", sans-serif';
  ctx.fillText(
    beat.params.authors || 'C. W. Chou, D. B. Hume, T. Rosenband, D. J. Wineland  (NIST, Boulder)',
    48,
    authorY
  );

  // Divider hairline
  ctx.strokeStyle = 'rgba(18, 25, 38, 0.16)';
  ctx.lineWidth = 1.2;
  ctx.beginPath();
  ctx.moveTo(48, authorY + 40);
  ctx.lineTo(cardW - 48, authorY + 40);
  ctx.stroke();

  // Simulated grey abstract text lines above highlight box
  const absTop = authorY + 66;
  ctx.fillStyle = 'rgba(28, 38, 54, 0.22)';
  for (let r = 0; r < 3; r++) {
    ctx.fillRect(48, absTop + r * 24, cardW - (r === 2 ? 260 : 110), 10);
  }

  // HIGHLIGHTED VERIFIED DISCOVERY CALLOUT BOX (Animated warm-gold marker sweep!)
  const quoteTop = absTop + 98;
  const quoteL1: string =
    beat.params.quoteLine1 ||
    'Gravitational time dilation directly observed from a change';
  const quoteL2: string =
    beat.params.quoteLine2 ||
    'in height of 33 centimeters between two optical atomic clocks.';

  ctx.fillStyle = 'rgba(255, 214, 70, 0.48)';
  ctx.fillRect(42, quoteTop - 6, (cardW - 88) * hiSweep, 42);
  const hiSweep2 = clamp01((hiSweep - 0.35) / 0.65);
  if (hiSweep2 > 0.01) {
    ctx.fillRect(42, quoteTop + 42, (cardW - 130) * hiSweep2, 42);
  }

  ctx.fillStyle = '#0D1420';
  ctx.font = '600 27px "Inter", sans-serif';
  ctx.fillText(quoteL1, 48, quoteTop);
  ctx.fillText(quoteL2, 48, quoteTop + 48);

  // Simulated 2-column academic body lines below quote for documentary realism
  const colTop = quoteTop + 122;
  const colW = (cardW - 128) * 0.5;
  ctx.fillStyle = 'rgba(28, 38, 54, 0.17)';
  for (let c = 0; c < 2; c++) {
    const cx0 = 48 + c * (colW + 32);
    for (let r = 0; r < 6; r++) {
      const shrink = r === 5 ? 0.65 : 0.96 - ((r * 7 + c * 11) % 12) * 0.01;
      ctx.fillRect(cx0, colTop + r * 24, colW * shrink, 9);
    }
  }
  ctx.restore();

  // RIGHT-SIDE LIVE 30FPS PHYSICS COMPANION (zero bracket/text collision, spacious margins!)
  const rx = 1486;
  const compIn = easeOutCubic(win(lt, 0.28, 0.45));
  ctx.save();
  ctx.globalAlpha = compIn;
  const compMode: string = beat.params.companion || 'clocks_33cm';
  if (compMode === 'harvard_tower') {
    // Live miniature gamma-shift tower companion
    ctx.strokeStyle = V3_COLORS.mintHot;
    ctx.lineWidth = 2.2;
    ctx.strokeRect(rx - 74, 250, 148, 490);
    ctx.strokeStyle = V3_COLORS.violetHot;
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    for (let y = 268; y <= 722; y += 4) {
      const x = rx + Math.sin(y * 0.11 - tSec * 12) * 26;
      if (y === 268) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
    drawMicroLabel(ctx, '22.5 m gamma drop', rx, 786, 'gold', 1.0, 27, 'center', 600);
    drawMicroLabel(ctx, 'Verified in lab (1960)', rx, 830, 'mint', 0.95, 24, 'center', 500);
  } else {
    // Twin live phase clocks with clean 46px breathing room & RIGHT-SIDE 33 cm caliper (ZERO overlap!)
    drawLivePhaseClock(ctx, rx, 336, 72, tSec * 1.02, 1.0, 1.0, 0.25, 'mint');
    drawMicroLabel(ctx, '+33 cm: faster', rx, 452, 'mint', 1.0, 26, 'center', 600);

    drawLivePhaseClock(ctx, rx, 668, 72, tSec * 0.38, 1.0, 1.0, 0.25, 'coral');
    drawMicroLabel(ctx, 'Base: slower', rx, 784, 'coral', 1.0, 26, 'center', 600);

    // Clean right-side caliper bracket (100% clear of paper card AND clock labels!)
    const bx = rx + 132;
    ctx.strokeStyle = V3_COLORS.gold;
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(bx - 22, 336);
    ctx.lineTo(bx, 336);
    ctx.lineTo(bx, 668);
    ctx.lineTo(bx - 22, 668);
    ctx.stroke();
    drawMicroLabel(ctx, beat.params.caliperText || '33 cm', bx + 20, 502, 'gold', 1.0, 28, 'left', 600);
  }
  ctx.restore();

  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 86, 52);
}
