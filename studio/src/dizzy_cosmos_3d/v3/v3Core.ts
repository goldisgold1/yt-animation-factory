import { EARTH_LAND_RINGS } from '../assets/earthLandCoords';
import { drawPhotorealPlanet } from './nasaPlanets';

// ============================================================================
// DIZZY COSMOS v3 CORE ENGINE
// Full-Channel 25-Video Carter Benchmark Calibrated:
//  - Pure #000000 obsidian space (88-91% clean negative space)
//  - High-luminance peak highlights (#FFFFFF / #FFF8DC) + 4 vivid color families
//  - Laser-thin 1.1-2.0px vector linework + tight optical glow (ZERO bulky bars)
//  - Punchy 2-5 word headers (ZERO PowerPoint bullet columns, ZERO em-dashes!)
// ============================================================================

export const V3_COLORS = {
  bg: '#000000',
  navy: '#020F22',
  navyMid: '#071B36',
  paper: '#EAEBE8',
  paperInk: '#121926',
  white: '#FFFFFF',
  whiteSoft: '#DCE8F5',
  whiteMuted: '#9FB2C8',
  gold: '#FFD466',
  goldHot: '#FFF8DC',
  goldRgb: '255, 212, 102',
  mint: '#36F5C4',
  mintHot: '#E4FFF8',
  mintRgb: '54, 245, 196',
  violet: '#C490FF',
  violetHot: '#F5EBFF',
  violetRgb: '196, 144, 255',
  coral: '#FF6A7D',
  coralHot: '#FFECEF',
  coralRgb: '255, 106, 125',
} as const;

export type V3Accent = 'white' | 'gold' | 'mint' | 'violet' | 'coral';

export function accentHex(a: V3Accent): string {
  switch (a) {
    case 'gold':
      return V3_COLORS.gold;
    case 'mint':
      return V3_COLORS.mint;
    case 'violet':
      return V3_COLORS.violet;
    case 'coral':
      return V3_COLORS.coral;
    default:
      return V3_COLORS.white;
  }
}

export function accentHot(a: V3Accent): string {
  switch (a) {
    case 'gold':
      return V3_COLORS.goldHot;
    case 'mint':
      return V3_COLORS.mintHot;
    case 'violet':
      return V3_COLORS.violetHot;
    case 'coral':
      return V3_COLORS.coralHot;
    default:
      return '#FFFFFF';
  }
}

export function accentRgb(a: V3Accent): string {
  switch (a) {
    case 'gold':
      return V3_COLORS.goldRgb;
    case 'mint':
      return V3_COLORS.mintRgb;
    case 'violet':
      return V3_COLORS.violetRgb;
    case 'coral':
      return V3_COLORS.coralRgb;
    default:
      return '240, 248, 255';
  }
}

export function seededRand(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

export function clamp01(v: number): number {
  return Math.max(0, Math.min(1, v));
}

export function easeOutCubic(t: number): number {
  const x = clamp01(t);
  return 1 - Math.pow(1 - x, 3);
}

export function easeInOutCubic(t: number): number {
  const x = clamp01(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
}

export function easeOutBack(t: number): number {
  const x = clamp01(t);
  const c1 = 1.25;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
}

export function win(tSec: number, startSec: number, durSec: number): number {
  return clamp01((tSec - startSec) / Math.max(0.001, durSec));
}

export function cubicPoint(
  t: number,
  p0: [number, number],
  p1: [number, number],
  p2: [number, number],
  p3: [number, number]
): [number, number] {
  const u = 1 - t;
  const tt = t * t;
  const uu = u * u;
  const uuu = uu * u;
  const ttt = tt * t;
  return [
    uuu * p0[0] + 3 * uu * t * p1[0] + 3 * u * tt * p2[0] + ttt * p3[0],
    uuu * p0[1] + 3 * uu * t * p1[1] + 3 * u * tt * p2[1] + ttt * p3[1],
  ];
}

export function cubicTangent(
  t: number,
  p0: [number, number],
  p1: [number, number],
  p2: [number, number],
  p3: [number, number]
): [number, number] {
  const u = 1 - t;
  const dx =
    3 * u * u * (p1[0] - p0[0]) +
    6 * u * t * (p2[0] - p1[0]) +
    3 * t * t * (p3[0] - p2[0]);
  const dy =
    3 * u * u * (p1[1] - p0[1]) +
    6 * u * t * (p2[1] - p1[1]) +
    3 * t * t * (p3[1] - p2[1]);
  const len = Math.hypot(dx, dy) || 1;
  return [dx / len, dy / len];
}

export interface StarPoint {
  x: number;
  y: number;
  r: number;
  a: number;
  vx: number;
  vy: number;
  rgb: string;
}

export function generateStarfield(count: number, seed: number): StarPoint[] {
  const rand = seededRand(seed);
  const palette = ['242, 249, 255', '255, 226, 156', '160, 248, 226', '214, 186, 255'];
  const stars: StarPoint[] = [];
  for (let i = 0; i < count; i++) {
    const pick = rand();
    const rgb =
      pick < 0.66 ? palette[0] : pick < 0.8 ? palette[1] : pick < 0.9 ? palette[2] : palette[3];
    stars.push({
      x: rand() * 1920,
      y: rand() * 1080,
      r: 0.7 + rand() * 1.15,
      a: 0.16 + rand() * 0.36,
      vx: 14 + rand() * 24,
      vy: (rand() - 0.5) * 6,
      rgb,
    });
  }
  return stars;
}

export function drawStarfield(
  ctx: CanvasRenderingContext2D,
  stars: StarPoint[],
  tSec: number
): void {
  ctx.fillStyle = V3_COLORS.bg;
  ctx.fillRect(0, 0, 1920, 1080);
  for (let i = 0; i < stars.length; i++) {
    const s = stars[i];
    const sx = (((s.x + tSec * s.vx) % 1920) + 1920) % 1920;
    const sy = (((s.y + tSec * s.vy) % 1080) + 1080) % 1080;
    const twinkle = 0.78 + 0.22 * Math.sin(tSec * 3.0 + i);
    ctx.fillStyle = `rgba(${s.rgb}, ${(s.a * twinkle).toFixed(3)})`;
    ctx.beginPath();
    ctx.arc(sx, sy, s.r, 0, Math.PI * 2);
    ctx.fill();
  }
}

// Layer 2 Moat World: Deep Documentary Navy (#020F22) + subtle blueprint grid + editorial year stamp!
export function drawEditorialNavyBackdrop(
  ctx: CanvasRenderingContext2D,
  stars: StarPoint[],
  tSec: number
): void {
  const bg = ctx.createRadialGradient(960, 520, 120, 960, 540, 1140);
  bg.addColorStop(0, '#071B38');
  bg.addColorStop(0.62, V3_COLORS.navy);
  bg.addColorStop(1, '#010813');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, 1920, 1080);

  // Faint documentary coordinate gridlines (zero clutter, rich editorial depth)
  ctx.save();
  ctx.strokeStyle = 'rgba(115, 178, 255, 0.045)';
  ctx.lineWidth = 1.0;
  for (let x = 160; x < 1920; x += 160) {
    ctx.beginPath();
    ctx.moveTo(x, 0);
    ctx.lineTo(x, 1080);
    ctx.stroke();
  }
  for (let y = 135; y < 1080; y += 135) {
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(1920, y);
    ctx.stroke();
  }

  for (let i = 0; i < stars.length; i += 2) {
    const s = stars[i];
    const sx = (((s.x + tSec * s.vx * 0.4) % 1920) + 1920) % 1920;
    const sy = (((s.y + tSec * s.vy * 0.4) % 1080) + 1080) % 1080;
    ctx.fillStyle = `rgba(215, 234, 255, ${(s.a * 0.48).toFixed(3)})`;
    ctx.beginPath();
    ctx.arc(sx, sy, s.r * 0.9, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

export function drawEditorialYearStamp(
  ctx: CanvasRenderingContext2D,
  yearText: string | undefined,
  x: number,
  y: number,
  alpha = 1.0
): void {
  if (!yearText || alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.font = '600 32px "Inter", sans-serif';
  const tw = ctx.measureText(yearText).width;
  const w = Math.max(108, tw + 34);
  const h = 46;
  ctx.shadowColor = 'rgba(0, 0, 0, 0.55)';
  ctx.shadowBlur = 14;
  ctx.fillStyle = '#F4F7FB';
  ctx.fillRect(x - w * 0.5, y - h * 0.5, w, h);
  ctx.shadowBlur = 0;
  ctx.fillStyle = '#031022';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(yearText, x, y + 1);
  ctx.restore();
}

// Punchy 2-5 word Carter-scale header with bright white + 1 luminous accent word
export function drawPunchyHeader(
  ctx: CanvasRenderingContext2D,
  title: string,
  highlight: string | undefined,
  accent: V3Accent,
  lt: number,
  y = 84,
  fontSize = 48
): void {
  const reveal = easeOutCubic(win(lt, 0.05, 0.32));
  if (reveal <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = reveal;
  ctx.font = `600 ${fontSize}px "Inter", sans-serif`;
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';

  const drawY = y + (1 - reveal) * 14;
  let segs: { text: string; color: string; glow: string }[] = [
    { text: title, color: '#FFFFFF', glow: 'rgba(232, 244, 255, 0.34)' },
  ];
  if (highlight && title.includes(highlight)) {
    const parts = title.split(highlight);
    const before = parts[0];
    const after = parts.slice(1).join(highlight);
    segs = [];
    if (before) segs.push({ text: before, color: '#FFFFFF', glow: 'rgba(232, 244, 255, 0.32)' });
    segs.push({
      text: highlight,
      color: accentHex(accent),
      glow: `rgba(${accentRgb(accent)}, 0.52)`,
    });
    if (after) segs.push({ text: after, color: '#FFFFFF', glow: 'rgba(232, 244, 255, 0.32)' });
  }

  const widths = segs.map((s) => ctx.measureText(s.text).width);
  const totalW = widths.reduce((a, b) => a + b, 0);
  let curX = 960 - totalW / 2;
  for (let i = 0; i < segs.length; i++) {
    ctx.shadowColor = segs[i].glow;
    ctx.shadowBlur = 10;
    ctx.fillStyle = segs[i].color;
    ctx.fillText(segs[i].text, curX, drawY);
    curX += widths[i];
  }
  ctx.restore();
}

export function drawMicroLabel(
  ctx: CanvasRenderingContext2D,
  text: string,
  x: number,
  y: number,
  accent: V3Accent = 'white',
  alpha = 1.0,
  fontSize = 23,
  align: CanvasTextAlign = 'center',
  weight: 400 | 500 | 600 = 500,
  withPocket = false
): void {
  if (alpha <= 0.01) return;
  const effSize = Math.min(38, Math.max(28, Math.round(fontSize * 1.18)));
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.font = `${weight} ${effSize}px "Inter", sans-serif`;
  ctx.textAlign = align;
  ctx.textBaseline = 'middle';
  if (withPocket) {
    const m = ctx.measureText(text);
    const padX = 24;
    const padY = 14;
    const w = m.width + padX * 2;
    const h = effSize + padY * 2;
    const cx = align === 'left' ? x + m.width * 0.5 : align === 'right' ? x - m.width * 0.5 : x;
    const rx = Math.max(w * 0.62, 54);
    ctx.save();
    ctx.translate(cx, y);
    ctx.scale(1, h / (rx * 1.45));
    const pg = ctx.createRadialGradient(0, 0, rx * 0.2, 0, 0, rx);
    pg.addColorStop(0, 'rgba(0, 0, 0, 0.94)');
    pg.addColorStop(0.65, 'rgba(0, 0, 0, 0.72)');
    pg.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = pg;
    ctx.beginPath();
    ctx.arc(0, 0, rx, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
  ctx.shadowColor = `rgba(${accentRgb(accent)}, 0.42)`;
  ctx.shadowBlur = 6;
  ctx.fillStyle = accent === 'white' ? '#EBF3FC' : accentHot(accent);
  ctx.fillText(text, x, y);
  ctx.restore();
}

// Monotonic 3D curved spacetime gravity basin (0% wireframe spaghetti!)
export function projectBasinPoint(
  gx: number,
  gz: number,
  wellCx: number,
  wellCz: number,
  cxScreen: number,
  cyScreen: number,
  warpStrength: number,
  pulsePhase: number,
  fov = 1480
): { sx: number; sy: number; depth: number; wellPull: number; pulse: number } {
  const dx = gx - wellCx;
  const dz = gz - wellCz;
  const r2 = dx * dx + dz * dz;
  const r = Math.sqrt(r2);

  const wellPull = 0.66 * Math.exp(-r2 / 0.54) + 0.16 / Math.sqrt(r2 + 0.45);
  const baseOffset = 0.16 / Math.sqrt(4.5 + 0.45);
  const dip = Math.max(0, wellPull - baseOffset) * warpStrength;
  const ripple = Math.sin(r * 5.2 - pulsePhase * 3.2) * 0.02 * warpStrength * Math.exp(-r * 0.38);
  const gy = -dip * 0.8 + ripple;

  const tilt = 0.54;
  const cosT = Math.cos(tilt);
  const sinT = Math.sin(tilt);
  const camY = 1.92;
  const camZ = -3.35;

  const ry0 = gy - camY;
  const rz0 = gz - camZ;
  const ry = ry0 * cosT + rz0 * sinT;
  const rz = -ry0 * sinT + rz0 * cosT;
  const scale = fov / Math.max(0.9, rz);
  const pulse =
    Math.max(0, Math.sin(r * 4.6 - pulsePhase * 3.4)) * warpStrength * Math.exp(-r * 0.46);
  return {
    sx: cxScreen + gx * scale,
    sy: cyScreen - ry * scale,
    depth: rz,
    wellPull: dip,
    pulse,
  };
}

export function drawSpacetimeBasin(
  ctx: CanvasRenderingContext2D,
  earthX: number,
  earthY: number,
  alphaScale: number,
  warpStrength: number,
  tSec: number,
  fov = 1480,
  brightnessBoost = 1.35
): void {
  if (alphaScale <= 0.01) return;
  const wellCx = 0.0;
  const wellCz = 0.02;
  const cxScreen = earthX;
  const cyScreen = earthY - 72;

  const uMin = -2.55;
  const uMax = 2.55;
  const vMin = -1.25;
  const vMax = 1.65;
  const uLines = 27;
  const vLines = 17;
  const samples = 52;

  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  const drawStrand = (
    pts: { sx: number; sy: number; wellPull: number; fade: number; zNorm: number; pulse: number }[]
  ) => {
    for (let i = 0; i < pts.length - 1; i++) {
      const a = pts[i];
      const b = pts[i + 1];
      const pull = (a.wellPull + b.wellPull) * 0.5;
      const fade = (a.fade + b.fade) * 0.5;
      const zNorm = (a.zNorm + b.zNorm) * 0.5;
      const pulse = (a.pulse + b.pulse) * 0.5;
      if (fade <= 0.02) continue;

      const tWell = Math.min(1, Math.max(0, (pull - 0.05) / 0.52));
      const r = Math.round(72 + (205 - 72) * tWell);
      const g = Math.round(244 + (148 - 244) * tWell);
      const bl = Math.round(218 + (255 - 218) * tWell);

      const depthGain = 1.0 - 0.44 * zNorm;
      const alpha = Math.min(
        0.96,
        alphaScale * fade * depthGain * (0.42 + 0.46 * tWell + 0.25 * pulse) * brightnessBoost
      );
      ctx.strokeStyle = `rgba(${r}, ${g}, ${bl}, ${alpha.toFixed(3)})`;
      ctx.lineWidth = (1.15 + 0.55 * tWell * depthGain) * (fov > 1600 ? 1.2 : 1.0);
      ctx.beginPath();
      ctx.moveTo(a.sx, a.sy);
      ctx.lineTo(b.sx, b.sy);
      ctx.stroke();
    }
  };

  for (let i = 0; i < uLines; i++) {
    const fu = i / (uLines - 1);
    const u = uMin + fu * (uMax - uMin);
    const edgeFadeU = Math.pow(Math.sin(fu * Math.PI), 0.55);
    const pts = [];
    for (let j = 0; j <= samples; j++) {
      const fv = j / samples;
      const v = vMin + fv * (vMax - vMin);
      const p = projectBasinPoint(u, v, wellCx, wellCz, cxScreen, cyScreen, warpStrength, tSec, fov);
      const horizonFade = Math.pow(Math.max(0, 1 - Math.max(0, (fv - 0.58) / 0.42)), 1.35);
      const frontFade = Math.min(1, fv / 0.07);
      pts.push({
        sx: p.sx,
        sy: p.sy,
        wellPull: p.wellPull,
        fade: edgeFadeU * horizonFade * frontFade,
        zNorm: fv,
        pulse: p.pulse,
      });
    }
    drawStrand(pts);
  }

  for (let j = 0; j < vLines; j++) {
    const fv = j / (vLines - 1);
    const v = vMin + fv * (vMax - vMin);
    const horizonFade = Math.pow(Math.max(0, 1 - Math.max(0, (fv - 0.56) / 0.44)), 1.35);
    const frontFade = Math.min(1, fv / 0.07);
    const pts = [];
    for (let i = 0; i <= samples; i++) {
      const fu = i / samples;
      const u = uMin + fu * (uMax - uMin);
      const edgeFadeU = Math.pow(Math.sin(fu * Math.PI), 0.55);
      const p = projectBasinPoint(u, v, wellCx, wellCz, cxScreen, cyScreen, warpStrength, tSec, fov);
      pts.push({
        sx: p.sx,
        sy: p.sy,
        wellPull: p.wellPull,
        fade: edgeFadeU * horizonFade * frontFade,
        zNorm: fv,
        pulse: p.pulse,
      });
    }
    drawStrand(pts);
  }

  if (warpStrength > 0.04) {
    const contourRadii = [0.42, 0.66, 0.94];
    for (let c = 0; c < contourRadii.length; c++) {
      const rad = contourRadii[c] + Math.sin(tSec * 2.6 - c * 1.1) * 0.025;
      const baseAlpha = (0.68 - c * 0.12) * warpStrength * alphaScale * brightnessBoost;
      const segs = 68;
      for (let k = 0; k < segs; k++) {
        const a0 = (k / segs) * Math.PI * 2;
        const a1 = ((k + 1) / segs) * Math.PI * 2;
        const p0 = projectBasinPoint(
          wellCx + Math.cos(a0) * rad,
          wellCz + Math.sin(a0) * rad,
          wellCx,
          wellCz,
          cxScreen,
          cyScreen,
          warpStrength,
          tSec,
          fov
        );
        const p1 = projectBasinPoint(
          wellCx + Math.cos(a1) * rad,
          wellCz + Math.sin(a1) * rad,
          wellCx,
          wellCz,
          cxScreen,
          cyScreen,
          warpStrength,
          tSec,
          fov
        );
        const frontWeight = 0.5 + 0.5 * Math.max(0, -Math.sin((a0 + a1) * 0.5));
        ctx.strokeStyle = `rgba(${V3_COLORS.violetRgb}, ${Math.min(0.95, baseAlpha * frontWeight).toFixed(3)})`;
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.moveTo(p0.sx, p0.sy);
        ctx.lineTo(p1.sx, p1.sy);
        ctx.stroke();
      }
    }
  }
  ctx.restore();
}

export function drawHolographicEarth(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  radius: number,
  lonCenterDeg: number,
  latTiltDeg: number,
  alphaScale = 1.0,
  rimBoost = 1.2
): void {
  if (alphaScale <= 0.01 || radius <= 2) return;
  // Layer 1 Moat Upgrade: Render photoreal 3D NASA Blue Marble sphere with real terminator & Rayleigh rim!
  const renderedReal = drawPhotorealPlanet(ctx, {
    planet: 'earth',
    cx,
    cy,
    radius,
    lonDeg: lonCenterDeg,
    latTiltDeg,
    alpha: alphaScale,
    atmosphereStrength: 0.85 * Math.min(1.25, rimBoost),
  });
  if (renderedReal) return;

  const lon0 = (lonCenterDeg * Math.PI) / 180;
  const lat0 = (latTiltDeg * Math.PI) / 180;
  const cosLat0 = Math.cos(lat0);
  const sinLat0 = Math.sin(lat0);

  const projectSphere = (lonDeg: number, latDeg: number) => {
    const lon = (lonDeg * Math.PI) / 180 - lon0;
    const lat = (latDeg * Math.PI) / 180;
    const cosLat = Math.cos(lat);
    const sinLat = Math.sin(lat);
    const x = cosLat * Math.sin(lon);
    const y0 = sinLat;
    const z0 = cosLat * Math.cos(lon);
    const y = y0 * cosLat0 - z0 * sinLat0;
    const z = y0 * sinLat0 + z0 * cosLat0;
    return { sx: cx + x * radius, sy: cy - y * radius, z };
  };

  ctx.save();
  ctx.globalAlpha = alphaScale;

  const outerHalo = ctx.createRadialGradient(cx, cy, radius * 0.9, cx, cy, radius * 1.22);
  outerHalo.addColorStop(0, `rgba(54, 245, 196, ${(0.34 * rimBoost).toFixed(3)})`);
  outerHalo.addColorStop(0.55, `rgba(54, 245, 196, ${(0.11 * rimBoost).toFixed(3)})`);
  outerHalo.addColorStop(1, 'rgba(0, 0, 0, 0)');
  ctx.fillStyle = outerHalo;
  ctx.beginPath();
  ctx.arc(cx, cy, radius * 1.22, 0, Math.PI * 2);
  ctx.fill();

  ctx.save();
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.clip();

  const bodyGrad = ctx.createRadialGradient(
    cx - radius * 0.34,
    cy - radius * 0.36,
    radius * 0.08,
    cx + radius * 0.12,
    cy + radius * 0.14,
    radius * 1.12
  );
  bodyGrad.addColorStop(0, '#0B222E');
  bodyGrad.addColorStop(0.48, '#040D16');
  bodyGrad.addColorStop(0.86, '#010306');
  bodyGrad.addColorStop(1, '#071B26');
  ctx.fillStyle = bodyGrad;
  ctx.fillRect(cx - radius - 2, cy - radius - 2, radius * 2 + 4, radius * 2 + 4);

  ctx.lineWidth = radius > 160 ? 0.95 : 0.78;
  for (let lat = -60; lat <= 60; lat += 20) {
    ctx.beginPath();
    let penDown = false;
    for (let lon = -180; lon <= 180; lon += 5) {
      const p = projectSphere(lon, lat);
      if (p.z > 0.02) {
        if (!penDown) {
          ctx.moveTo(p.sx, p.sy);
          penDown = true;
        } else {
          ctx.lineTo(p.sx, p.sy);
        }
      } else {
        penDown = false;
      }
    }
    ctx.strokeStyle = lat === 0 ? 'rgba(54, 245, 196, 0.52)' : 'rgba(54, 245, 196, 0.28)';
    ctx.stroke();
  }
  for (let lon = -180; lon < 180; lon += 20) {
    ctx.beginPath();
    let penDown = false;
    for (let lat = -86; lat <= 86; lat += 5) {
      const p = projectSphere(lon, lat);
      if (p.z > 0.02) {
        if (!penDown) {
          ctx.moveTo(p.sx, p.sy);
          penDown = true;
        } else {
          ctx.lineTo(p.sx, p.sy);
        }
      } else {
        penDown = false;
      }
    }
    ctx.strokeStyle = 'rgba(54, 245, 196, 0.28)';
    ctx.stroke();
  }

  ctx.lineJoin = 'round';
  ctx.lineCap = 'round';
  for (let r = 0; r < EARTH_LAND_RINGS.length; r++) {
    const ring = EARTH_LAND_RINGS[r];
    if (ring.length < 3) continue;

    ctx.beginPath();
    let visibleCount = 0;
    let started = false;
    for (let k = 0; k < ring.length; k++) {
      const pt = projectSphere(ring[k][0], ring[k][1]);
      if (pt.z > 0.0) {
        visibleCount++;
        if (!started) {
          ctx.moveTo(pt.sx, pt.sy);
          started = true;
        } else {
          ctx.lineTo(pt.sx, pt.sy);
        }
      } else {
        started = false;
      }
    }
    if (visibleCount > 4) {
      ctx.fillStyle = 'rgba(170, 245, 224, 0.065)';
      ctx.fill();
    }

    ctx.beginPath();
    started = false;
    for (let k = 0; k < ring.length; k++) {
      const pt = projectSphere(ring[k][0], ring[k][1]);
      if (pt.z > 0.02) {
        if (!started) {
          ctx.moveTo(pt.sx, pt.sy);
          started = true;
        } else {
          ctx.lineTo(pt.sx, pt.sy);
        }
      } else {
        started = false;
      }
    }
    ctx.shadowColor = `rgba(${V3_COLORS.goldRgb}, 0.34)`;
    ctx.shadowBlur = 2.5;
    ctx.strokeStyle = 'rgba(255, 238, 178, 0.88)';
    ctx.lineWidth = radius > 160 ? 1.15 : radius > 90 ? 0.92 : 0.78;
    ctx.stroke();
    ctx.shadowBlur = 0;
  }

  const rimGrad = ctx.createRadialGradient(
    cx - radius * 0.18,
    cy - radius * 0.18,
    radius * 0.68,
    cx,
    cy,
    radius
  );
  rimGrad.addColorStop(0, 'rgba(0, 0, 0, 0)');
  rimGrad.addColorStop(0.84, 'rgba(54, 245, 196, 0.09)');
  rimGrad.addColorStop(1, 'rgba(180, 255, 238, 0.38)');
  ctx.fillStyle = rimGrad;
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.fill();

  ctx.restore();

  const edgeGrad = ctx.createLinearGradient(cx - radius, cy - radius, cx + radius, cy + radius);
  edgeGrad.addColorStop(0, '#FFFFFF');
  edgeGrad.addColorStop(0.45, '#36F5C4');
  edgeGrad.addColorStop(0.85, 'rgba(54, 245, 196, 0.56)');
  edgeGrad.addColorStop(1, 'rgba(54, 245, 196, 0.28)');

  ctx.shadowColor = 'rgba(54, 245, 196, 0.5)';
  ctx.shadowBlur = 5;
  ctx.strokeStyle = edgeGrad;
  ctx.lineWidth = radius > 160 ? 1.55 : 1.2;
  ctx.beginPath();
  ctx.arc(cx, cy, radius, 0, Math.PI * 2);
  ctx.stroke();
  ctx.restore();
}

export function drawLivePhaseClock(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  radius: number,
  revolutions: number,
  alphaScale: number,
  popScale: number,
  pulseBoost: number,
  accent: V3Accent
): void {
  if (alphaScale <= 0.01 || popScale <= 0.05) return;
  const strokeHex = accentHex(accent);
  const hotHex = accentHot(accent);
  const rgbStr = accentRgb(accent);

  const frac = ((revolutions % 1) + 1) % 1;
  const sweepSpan = Math.max(0.18, frac * Math.PI * 2);
  const handAngle = -Math.PI / 2 + frac * Math.PI * 2;
  const isLarge = radius >= 50;

  ctx.save();
  ctx.globalAlpha = alphaScale;
  ctx.translate(cx, cy);
  ctx.scale(popScale, popScale);

  const rippleR = radius + 4 + frac * (isLarge ? 44 : 20);
  const rippleAlpha = (1 - frac) * (0.62 + pulseBoost * 0.3);
  ctx.strokeStyle = `rgba(${rgbStr}, ${rippleAlpha.toFixed(3)})`;
  ctx.lineWidth = isLarge ? 1.6 : 1.1;
  ctx.beginPath();
  ctx.arc(0, 0, rippleR, 0, Math.PI * 2);
  ctx.stroke();

  ctx.fillStyle = 'rgba(4, 5, 10, 0.92)';
  ctx.beginPath();
  ctx.arc(0, 0, radius, 0, Math.PI * 2);
  ctx.fill();

  const startAng = -Math.PI / 2;
  ctx.fillStyle = `rgba(${rgbStr}, ${(0.28 + pulseBoost * 0.16).toFixed(3)})`;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.arc(0, 0, radius - 1.5, startAng, startAng + sweepSpan);
  ctx.closePath();
  ctx.fill();

  ctx.shadowColor = `rgba(${rgbStr}, 0.55)`;
  ctx.shadowBlur = (isLarge ? 8 : 5) + pulseBoost * 5;
  ctx.strokeStyle = strokeHex;
  ctx.lineWidth = isLarge ? 2.1 : 1.65;
  ctx.beginPath();
  ctx.arc(0, 0, radius, 0, Math.PI * 2);
  ctx.stroke();

  ctx.shadowBlur = 0;
  ctx.strokeStyle = '#FFFFFF';
  ctx.lineWidth = isLarge ? 2.6 : 2.0;
  ctx.beginPath();
  ctx.arc(0, 0, radius, startAng, startAng + sweepSpan);
  ctx.stroke();

  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 - Math.PI / 2;
    const isMajor = i % 3 === 0;
    const r0 = radius - (isMajor ? (isLarge ? 13 : 6.5) : isLarge ? 7.5 : 3.8);
    const r1 = radius - 2.0;
    ctx.strokeStyle = isMajor ? `rgba(${rgbStr}, 0.96)` : `rgba(${rgbStr}, 0.55)`;
    ctx.lineWidth = isMajor ? (isLarge ? 1.7 : 1.25) : 0.9;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * r0, Math.sin(a) * r0);
    ctx.lineTo(Math.cos(a) * r1, Math.sin(a) * r1);
    ctx.stroke();
  }

  ctx.strokeStyle = `rgba(${rgbStr}, 0.44)`;
  ctx.lineWidth = isLarge ? 1.2 : 0.95;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(0, -radius * 0.54);
  ctx.stroke();

  ctx.shadowColor = `rgba(${rgbStr}, 0.6)`;
  ctx.shadowBlur = 6;
  ctx.strokeStyle = hotHex;
  ctx.lineWidth = isLarge ? 2.5 : 1.95;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(Math.cos(handAngle) * (radius * 0.72), Math.sin(handAngle) * (radius * 0.72));
  ctx.stroke();

  ctx.shadowBlur = 0;
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath();
  ctx.arc(0, 0, isLarge ? 3.5 : 2.3, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

export type NeonIconKind =
  | 'mug'
  | 'apple'
  | 'moon'
  | 'sun'
  | 'solar_system'
  | 'force_bridge'
  | 'graviton_wave'
  | 'ligo_arms'
  | 'hammer'
  | 'feather'
  | 'rocket'
  | 'elevator'
  | 'phone'
  | 'satellite'
  | 'atom'
  | 'tower'
  | 'scale'
  | 'clock'
  | 'blackhole'
  | 'quantum'
  | 'question';

// Minimalist single-stroke glowing story icons (Carter JEE 0:12 delicacy, high-luminance highlights!)
export function drawNeonIcon(
  ctx: CanvasRenderingContext2D,
  kind: NeonIconKind,
  cx: number,
  cy: number,
  scale: number,
  accent: V3Accent,
  tSec: number,
  alpha = 1.0,
  tiltRad = 0
): void {
  if (alpha <= 0.01 || scale <= 0.05) return;
  const stroke = accentHex(accent);
  const hot = accentHot(accent);
  const rgb = accentRgb(accent);

  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(cx, cy);
  ctx.rotate(tiltRad);
  ctx.scale(scale, scale);
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.shadowColor = `rgba(${rgb}, 0.5)`;
  ctx.shadowBlur = 6;
  ctx.strokeStyle = stroke;
  ctx.lineWidth = 1.75;

  switch (kind) {
    case 'mug': {
      ctx.lineWidth = 1.45;
      const hw = 26;
      const hh = 32;
      const rimRy = 7.5;
      ctx.fillStyle = 'rgba(6, 5, 4, 0.92)';
      ctx.beginPath();
      ctx.moveTo(-hw, -hh);
      ctx.lineTo(-hw, hh - 4);
      ctx.ellipse(0, hh - 4, hw, rimRy, 0, Math.PI, 0, true);
      ctx.lineTo(hw, -hh);
      ctx.closePath();
      ctx.fill();

      ctx.beginPath();
      ctx.moveTo(-hw, -hh);
      ctx.lineTo(-hw, hh - 4);
      ctx.ellipse(0, hh - 4, hw, rimRy, 0, Math.PI, 0, true);
      ctx.lineTo(hw, -hh);
      ctx.stroke();

      ctx.strokeStyle = hot;
      ctx.beginPath();
      ctx.ellipse(0, -hh, hw, rimRy, 0, 0, Math.PI * 2);
      ctx.stroke();

      ctx.strokeStyle = stroke;
      ctx.beginPath();
      ctx.moveTo(-hw, -hh + 11);
      ctx.bezierCurveTo(-hw - 21, -hh + 9, -hw - 21, hh - 15, -hw, hh - 15);
      ctx.stroke();

      for (const [ox, hSpan, ph] of [
        [-8, 32, 0],
        [8, 28, 2.0],
      ] as const) {
        const sw1 = Math.sin(tSec * 6.0 + ph) * 5.5;
        const sw2 = Math.cos(tSec * 5.2 + ph) * 5.5;
        ctx.strokeStyle = `rgba(${rgb}, 0.68)`;
        ctx.lineWidth = 1.1;
        ctx.beginPath();
        ctx.moveTo(ox, -hh - 10);
        ctx.bezierCurveTo(
          ox + sw1,
          -hh - 10 - hSpan * 0.35,
          ox + sw2,
          -hh - 10 - hSpan * 0.7,
          ox + sw1 * 0.5,
          -hh - 10 - hSpan
        );
        ctx.stroke();
      }
      break;
    }
    case 'apple': {
      ctx.beginPath();
      ctx.moveTo(0, -24);
      ctx.bezierCurveTo(22, -36, 38, -10, 26, 18);
      ctx.bezierCurveTo(18, 36, 6, 34, 0, 28);
      ctx.bezierCurveTo(-6, 34, -18, 36, -26, 18);
      ctx.bezierCurveTo(-38, -10, -22, -36, 0, -24);
      ctx.stroke();
      ctx.strokeStyle = hot;
      ctx.beginPath();
      ctx.moveTo(0, -24);
      ctx.quadraticCurveTo(4, -38, 12, -42);
      ctx.stroke();
      ctx.beginPath();
      ctx.ellipse(14, -32, 9, 4, -0.45, 0, Math.PI * 2);
      ctx.stroke();
      break;
    }
    case 'moon': {
      // Render photoreal 3D NASA Moon if preloaded, else crisp cratered wireframe
      const ok = drawPhotorealPlanet(ctx, {
        planet: 'moon',
        cx: 0,
        cy: 0,
        radius: 34,
        lonDeg: -22 + tSec * 8,
        latTiltDeg: 8,
        alpha: 1.0,
      });
      if (!ok) {
        ctx.beginPath();
        ctx.arc(0, 0, 34, 0, Math.PI * 2);
        ctx.stroke();
        ctx.lineWidth = 1.25;
        ctx.strokeStyle = `rgba(${rgb}, 0.65)`;
        for (const [mx, my, mr] of [
          [-11, -9, 7],
          [10, 8, 9],
          [-6, 16, 4.5],
          [13, -13, 4],
        ]) {
          ctx.beginPath();
          ctx.arc(mx, my, mr, 0, Math.PI * 2);
          ctx.stroke();
        }
      }
      break;
    }
    case 'ligo_arms': {
      // Unmistakable L-shaped 4 km LIGO laser interferometer + mirror end-blocks + passing wave arcs!
      ctx.strokeStyle = V3_COLORS.mintHot;
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.moveTo(-26, -30);
      ctx.lineTo(-26, 26);
      ctx.lineTo(34, 26);
      ctx.stroke();

      // End test-mass mirrors & diagonal beam splitter
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(-32, -35, 12, 6);
      ctx.fillRect(32, 20, 6, 12);
      ctx.strokeStyle = V3_COLORS.goldHot;
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.moveTo(-32, 32);
      ctx.lineTo(-20, 20);
      ctx.stroke();

      // Passing concentric gravitational ripple arcs
      ctx.strokeStyle = `rgba(${rgb}, 0.72)`;
      ctx.lineWidth = 1.3;
      for (const rr of [18, 30]) {
        ctx.beginPath();
        ctx.arc(12, -8, rr, 0.2, 2.2);
        ctx.stroke();
      }
      break;
    }
    case 'sun': {
      const pulse = 1 + Math.sin(tSec * 3.0) * 0.06;
      ctx.beginPath();
      ctx.arc(0, 0, 24 * pulse, 0, Math.PI * 2);
      ctx.stroke();
      ctx.strokeStyle = hot;
      for (let i = 0; i < 12; i++) {
        const a = (i / 12) * Math.PI * 2 + tSec * 0.25;
        ctx.beginPath();
        ctx.moveTo(Math.cos(a) * 32, Math.sin(a) * 32);
        ctx.lineTo(Math.cos(a) * 44, Math.sin(a) * 44);
        ctx.stroke();
      }
      break;
    }
    case 'solar_system': {
      // Concentric tilted planetary orbits + glowing central star + 3 tiny orbiting planets!
      ctx.save();
      ctx.rotate(-0.22);
      const orbits: [number, number, number, string, number][] = [
        [20, 9.5, 1.4, V3_COLORS.mintHot, 3.0],
        [34, 16, 0.85, V3_COLORS.goldHot, 3.8],
        [48, 22, 0.48, V3_COLORS.violetHot, 4.2],
      ];
      for (let i = 0; i < orbits.length; i++) {
        const [rx, ry, spd, pCol, pr] = orbits[i];
        ctx.strokeStyle = `rgba(${rgb}, ${(0.72 - i * 0.16).toFixed(2)})`;
        ctx.lineWidth = 1.25;
        ctx.beginPath();
        ctx.ellipse(0, 0, rx, ry, 0, 0, Math.PI * 2);
        ctx.stroke();

        const ang = i * 2.1 + tSec * spd;
        const px = Math.cos(ang) * rx;
        const py = Math.sin(ang) * ry;
        ctx.fillStyle = pCol;
        ctx.beginPath();
        ctx.arc(px, py, pr, 0, Math.PI * 2);
        ctx.fill();
      }
      const sg = ctx.createRadialGradient(0, 0, 1, 0, 0, 14);
      sg.addColorStop(0, '#FFFFFF');
      sg.addColorStop(0.45, V3_COLORS.gold);
      sg.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = sg;
      ctx.beginPath();
      ctx.arc(0, 0, 14, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      break;
    }
    case 'force_bridge': {
      // Two separated mass spheres across empty vacuum with broken dashed wave-gap!
      ctx.strokeStyle = hot;
      ctx.lineWidth = 1.7;
      ctx.beginPath();
      ctx.arc(-34, 2, 13, 0, Math.PI * 2);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(34, -2, 9.5, 0, Math.PI * 2);
      ctx.stroke();

      // Broken dashed reach line + twin radiating empty-space ripple arcs
      ctx.strokeStyle = stroke;
      ctx.lineWidth = 1.45;
      ctx.setLineDash([4, 5]);
      ctx.beginPath();
      ctx.moveTo(-17, 1);
      ctx.lineTo(20, -1);
      ctx.stroke();
      ctx.setLineDash([]);

      for (const r of [18, 25]) {
        ctx.strokeStyle = `rgba(${rgb}, 0.55)`;
        ctx.lineWidth = 1.15;
        ctx.beginPath();
        ctx.arc(-34, 2, r, -0.55, 0.55);
        ctx.stroke();
      }
      // Subtle floating question spark above empty gap
      ctx.font = '600 22px "Inter", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = '#FFFFFF';
      ctx.fillText('?', 2, -22);
      break;
    }
    case 'graviton_wave': {
      // Spin-2 quadrupole spacetime wave reticle + crisp null-detection diagonal hairline
      ctx.strokeStyle = 'rgba(235, 245, 255, 0.68)';
      ctx.lineWidth = 1.3;
      ctx.setLineDash([5, 6]);
      ctx.beginPath();
      ctx.arc(0, 0, 38, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);

      const stretch = Math.sin(tSec * 3.6) * 6;
      ctx.strokeStyle = hot;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.ellipse(0, 0, 26 + stretch, 14 - stretch * 0.4, 0, 0, Math.PI * 2);
      ctx.stroke();

      ctx.strokeStyle = stroke;
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.ellipse(0, 0, 14 - stretch * 0.4, 26 + stretch, 0, 0, Math.PI * 2);
      ctx.stroke();

      // Crisp clean zero-detection diagonal crossbeam
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.moveTo(-30, 30);
      ctx.lineTo(30, -30);
      ctx.stroke();
      break;
    }
    case 'hammer': {
      ctx.beginPath();
      ctx.moveTo(-4, -16);
      ctx.lineTo(-4, 38);
      ctx.lineTo(4, 38);
      ctx.lineTo(4, -16);
      ctx.stroke();
      ctx.strokeStyle = hot;
      ctx.beginPath();
      ctx.roundRect(-24, -34, 48, 18, 4);
      ctx.stroke();
      break;
    }
    case 'feather': {
      ctx.beginPath();
      ctx.moveTo(-24, 34);
      ctx.quadraticCurveTo(-4, -2, 26, -34);
      ctx.stroke();
      ctx.strokeStyle = hot;
      ctx.beginPath();
      ctx.moveTo(-14, 20);
      ctx.bezierCurveTo(-24, -4, -4, -32, 26, -34);
      ctx.bezierCurveTo(22, -4, 4, 18, -14, 20);
      ctx.stroke();
      break;
    }
    case 'rocket': {
      ctx.beginPath();
      ctx.moveTo(0, -44);
      ctx.quadraticCurveTo(20, -18, 18, 20);
      ctx.lineTo(-18, 20);
      ctx.quadraticCurveTo(-20, -18, 0, -44);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(-18, 4);
      ctx.lineTo(-32, 26);
      ctx.lineTo(-16, 20);
      ctx.moveTo(18, 4);
      ctx.lineTo(32, 26);
      ctx.lineTo(16, 20);
      ctx.stroke();
      ctx.strokeStyle = hot;
      ctx.beginPath();
      ctx.arc(0, -8, 7, 0, Math.PI * 2);
      ctx.stroke();
      // Animated thruster flame
      const fl = 14 + Math.sin(tSec * 24) * 5;
      ctx.strokeStyle = V3_COLORS.gold;
      ctx.beginPath();
      ctx.moveTo(-9, 22);
      ctx.lineTo(0, 22 + fl);
      ctx.lineTo(9, 22);
      ctx.stroke();
      break;
    }
    case 'elevator': {
      ctx.beginPath();
      ctx.rect(-30, -34, 60, 68);
      ctx.stroke();
      ctx.strokeStyle = hot;
      ctx.beginPath();
      ctx.moveTo(0, -56);
      ctx.lineTo(0, -34);
      ctx.stroke();
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(0, -34);
      ctx.lineTo(0, 34);
      ctx.stroke();
      break;
    }
    case 'phone': {
      ctx.beginPath();
      ctx.roundRect(-22, -38, 44, 76, 8);
      ctx.stroke();
      ctx.lineWidth = 1.3;
      ctx.strokeStyle = hot;
      ctx.beginPath();
      ctx.moveTo(-7, -30);
      ctx.lineTo(7, -30);
      ctx.stroke();
      // Glowing GPS location pin dot
      const rPulse = 5 + Math.sin(tSec * 5) * 2.5;
      ctx.beginPath();
      ctx.arc(0, 0, rPulse, 0, Math.PI * 2);
      ctx.stroke();
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(0, 0, 2.5, 0, Math.PI * 2);
      ctx.fill();
      break;
    }
    case 'satellite': {
      ctx.beginPath();
      ctx.rect(-11, -11, 22, 22);
      ctx.stroke();
      ctx.strokeStyle = hot;
      ctx.beginPath();
      ctx.rect(-46, -8, 30, 16);
      ctx.rect(16, -8, 30, 16);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, 11);
      ctx.lineTo(0, 26);
      ctx.arc(0, 30, 9, Math.PI * 1.15, Math.PI * 1.85);
      ctx.stroke();
      break;
    }
    case 'atom': {
      for (let i = 0; i < 3; i++) {
        ctx.save();
        ctx.rotate((i * Math.PI) / 3 + tSec * 0.45);
        ctx.beginPath();
        ctx.ellipse(0, 0, 38, 14, 0, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
      ctx.fillStyle = hot;
      ctx.beginPath();
      ctx.arc(0, 0, 5.5, 0, Math.PI * 2);
      ctx.fill();
      break;
    }
    case 'tower': {
      // Unmistakable Harvard Jefferson Tower silhouette + spire + vertical gamma wave!
      ctx.beginPath();
      ctx.moveTo(-24, 40);
      ctx.lineTo(-18, -22);
      ctx.lineTo(-22, -22);
      ctx.lineTo(0, -44);
      ctx.lineTo(22, -22);
      ctx.lineTo(18, -22);
      ctx.lineTo(24, 40);
      ctx.closePath();
      ctx.stroke();

      // Ground plinth
      ctx.strokeStyle = hot;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(-32, 40);
      ctx.lineTo(32, 40);
      ctx.stroke();

      // Vertical glowing gamma wave inside tower + top/bottom clock dots
      ctx.strokeStyle = V3_COLORS.goldHot;
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      for (let y = -18; y <= 32; y += 3) {
        const x = Math.sin(y * 0.35 - tSec * 8) * 7;
        if (y === -18) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(0, -28, 3.2, 0, Math.PI * 2);
      ctx.arc(0, 32, 3.2, 0, Math.PI * 2);
      ctx.fill();
      break;
    }
    case 'scale': {
      ctx.beginPath();
      ctx.roundRect(-34, -26, 68, 52, 9);
      ctx.stroke();
      ctx.strokeStyle = hot;
      ctx.beginPath();
      ctx.arc(0, -4, 16, Math.PI, 0);
      ctx.stroke();
      const ang = -Math.PI * 0.5 + Math.sin(tSec * 2.2) * 0.45;
      ctx.beginPath();
      ctx.moveTo(0, -4);
      ctx.lineTo(Math.cos(ang) * 14, -4 + Math.sin(ang) * 14);
      ctx.stroke();
      break;
    }
    case 'clock': {
      drawLivePhaseClock(ctx, 0, 0, 34, tSec * 0.45, 1.0, 1.0, 0, accent);
      break;
    }
    case 'blackhole': {
      ctx.fillStyle = '#000000';
      ctx.beginPath();
      ctx.arc(0, 0, 22, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = hot;
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      ctx.arc(0, 0, 24, 0, Math.PI * 2);
      ctx.stroke();
      ctx.strokeStyle = stroke;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.ellipse(0, 0, 48, 13, -0.22, 0, Math.PI * 2);
      ctx.stroke();
      break;
    }
    case 'quantum': {
      // Custom glowing Planck spacetime-foam / spin-2 quadrupole wave icon (NEVER plain "?" or Bohr atom!)
      ctx.strokeStyle = stroke;
      ctx.lineWidth = 1.8;
      ctx.setLineDash([4, 5]);
      ctx.beginPath();
      ctx.arc(0, 0, 36, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.strokeStyle = hot;
      ctx.lineWidth = 1.9;
      ctx.beginPath();
      for (let i = 0; i <= 48; i++) {
        const a = (i / 48) * Math.PI * 2;
        const r = 22 + Math.sin(a * 4 + tSec * 4) * 5;
        const px = Math.cos(a) * r;
        const py = Math.sin(a) * r;
        if (i === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.closePath();
      ctx.stroke();

      for (let k = 0; k < 8; k++) {
        const a = (k / 8) * Math.PI * 2 + tSec * 0.6;
        ctx.fillStyle = '#FFFFFF';
        ctx.beginPath();
        ctx.arc(Math.cos(a) * 12, Math.sin(a) * 12, 2.0, 0, Math.PI * 2);
        ctx.fill();
      }
      break;
    }
    case 'question': {
      ctx.font = '600 84px "Inter", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = hot;
      ctx.fillText('?', 0, 4);
      break;
    }
  }
  ctx.restore();
}
