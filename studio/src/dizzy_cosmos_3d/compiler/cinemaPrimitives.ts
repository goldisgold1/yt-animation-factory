import { clamp01, mulberry32, smoothstep } from '../primitives';

// ============================================================================
// SHARED 5-COLOR LUMINOUS OPTICAL CINEMA PRIMITIVES (DIZZY COSMOS v2.0)
// Upgraded from 6-video Carter Studios full-catalog audit (qTIMc3bLP7k 1.0M,
// eGb6lovc1pk 405K, hdJ3AYOo_cg 139K, bQBUyKcL9ho 100K):
//   - 5 vibrant semantic colors on #000000 (ZERO monochrome brown-gold mud!)
//   - Snappy 0.25-0.40s kinetic pop-ins & continuous fast physics motion
//   - Live animated meters, counters & oscilloscopes (ZERO PowerPoint bullets!)
// ============================================================================

export const GOLD_CINEMA = {
  bg: '#000000',
  ivory: '#FFFFFF',
  warmWhite: '#FFFFFF',
  muted: '#AEB6C4',
  platinum: '#E8EFF8',
  platGlow: '232, 239, 248',
  gold: '#FFD466',
  goldHot: '#FFE484',
  goldGlow: '255, 212, 102',
  mint: '#36F5C4',
  mintHot: '#72FFE0',
  mintGlow: '54, 245, 196',
  violet: '#B983FF',
  violetHot: '#D6B0FF',
  violetGlow: '185, 131, 255',
  ember: '#FF5468',
  emberGlow: '255, 84, 104',
} as const;

const DUST_MOTES = (() => {
  const rng = mulberry32(88421);
  return Array.from({ length: 120 }, () => ({
    x: rng() * 1920,
    y: rng() * 1080,
    r: 0.9 + rng() * 2.1,
    a: 0.16 + rng() * 0.42,
    vx: -18 - rng() * 52,
    vy: -6 - rng() * 22,
    hue: rng(),
  }));
})();

export function accentColor(
  accent: 'ivory' | 'gold' | 'ember' | 'mint' | 'violet' | 'muted' = 'ivory'
): { col: string; rgb?: string } {
  if (accent === 'gold') return { col: GOLD_CINEMA.goldHot, rgb: GOLD_CINEMA.goldGlow };
  if (accent === 'mint') return { col: GOLD_CINEMA.mintHot, rgb: GOLD_CINEMA.mintGlow };
  if (accent === 'violet') return { col: GOLD_CINEMA.violetHot, rgb: GOLD_CINEMA.violetGlow };
  if (accent === 'ember') return { col: GOLD_CINEMA.ember, rgb: GOLD_CINEMA.emberGlow };
  if (accent === 'muted') return { col: GOLD_CINEMA.muted };
  return { col: GOLD_CINEMA.ivory, rgb: GOLD_CINEMA.platGlow };
}

export function glowStroke(
  ctx: CanvasRenderingContext2D,
  fn: () => void,
  col: string,
  rgb: string,
  cw = 2.2,
  gw = 12,
  ga = 0.28
) {
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.beginPath(); fn(); ctx.strokeStyle = `rgba(${rgb}, ${ga})`; ctx.lineWidth = gw; ctx.stroke();
  ctx.beginPath(); fn(); ctx.strokeStyle = `rgba(${rgb}, ${(ga * 1.55).toFixed(2)})`; ctx.lineWidth = cw * 2.0; ctx.stroke();
  ctx.beginPath(); fn(); ctx.strokeStyle = col; ctx.lineWidth = cw; ctx.stroke();
  ctx.restore();
}

export function drawDustField(ctx: CanvasRenderingContext2D, t: number, alpha = 1, vyBoost = 0) {
  if (alpha <= 0.005) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  for (const m of DUST_MOTES) {
    const x = ((m.x + m.vx * t) % 1920 + 1920) % 1920;
    const y = ((m.y + (m.vy - vyBoost) * t) % 1080 + 1080) % 1080;
    if (m.hue < 0.28) {
      ctx.fillStyle = `rgba(255, 212, 102, ${m.a.toFixed(2)})`;
    } else if (m.hue < 0.56) {
      ctx.fillStyle = `rgba(54, 245, 196, ${(m.a * 0.85).toFixed(2)})`;
    } else if (m.hue < 0.72) {
      ctx.fillStyle = `rgba(185, 131, 255, ${(m.a * 0.75).toFixed(2)})`;
    } else {
      ctx.fillStyle = `rgba(255, 255, 255, ${(m.a * 0.80).toFixed(2)})`;
    }
    ctx.beginPath();
    ctx.arc(x, y, m.r, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
}

/** Live animated luminous progress/ratio bar (replaces static PowerPoint bullets!) */
export function drawLiveBarMeter(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  width: number,
  label: string,
  valueText: string,
  fillFrac: number,
  col: string,
  rgb: string,
  alpha = 1
) {
  if (alpha <= 0.01) return;
  const f = clamp01(fillFrac);
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.font = '600 32px Inter, sans-serif';
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.fillStyle = GOLD_CINEMA.ivory;
  ctx.fillText(label, x, y);
  ctx.textAlign = 'right';
  ctx.fillStyle = col;
  ctx.shadowColor = `rgba(${rgb}, 0.50)`;
  ctx.shadowBlur = 12;
  ctx.fillText(valueText, x + width, y);
  ctx.shadowBlur = 0;

  const by = y + 34;
  ctx.strokeStyle = 'rgba(255, 255, 255, 0.16)';
  ctx.lineWidth = 6;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(x, by);
  ctx.lineTo(x + width, by);
  ctx.stroke();

  const fw = Math.max(8, width * f);
  glowStroke(ctx, () => { ctx.moveTo(x, by); ctx.lineTo(x + fw, by); }, col, rgb, 5.5, 16, 0.36);
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath();
  ctx.arc(x + fw, by, 5.5, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

/** Fast live glowing stat counter + 1-line label (borderless, zero SaaS box) */
export function drawLiveCounter(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  bigVal: string,
  subLabel: string,
  col: string,
  rgb: string,
  alpha = 1,
  align: 'left' | 'center' = 'left'
) {
  if (alpha <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.textAlign = align;
  ctx.textBaseline = 'middle';
  ctx.font = '700 58px Inter, sans-serif';
  ctx.fillStyle = col;
  ctx.shadowColor = `rgba(${rgb}, 0.55)`;
  ctx.shadowBlur = 18;
  ctx.fillText(bigVal, x, y);
  ctx.shadowBlur = 0;
  if (subLabel) {
    ctx.font = '500 32px Inter, sans-serif';
    ctx.fillStyle = GOLD_CINEMA.muted;
    ctx.fillText(subLabel, x, y + 54);
  }
  ctx.restore();
}

export function drawAmbientPool(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  radius: number,
  rgb: string,
  peakAlpha: number
) {
  const g = ctx.createRadialGradient(cx, cy, 12, cx, cy, radius);
  g.addColorStop(0, `rgba(${rgb}, ${peakAlpha.toFixed(3)})`);
  g.addColorStop(0.55, `rgba(${rgb}, ${(peakAlpha * 0.26).toFixed(3)})`);
  g.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 1920, 1080);
}

/** Smooth whole-word opacity reveal (never slices mid-word, supports centered or left align) */
export function drawWordReveal(
  ctx: CanvasRenderingContext2D,
  text: string,
  cx: number,
  y: number,
  font: string,
  color: string,
  t: number,
  startSec: number,
  durSec: number,
  alpha = 1,
  glowRgb?: string,
  align: 'center' | 'left' = 'center',
  strikeAtSec?: number
) {
  if (t < startSec || alpha <= 0.002) return;
  ctx.save();
  ctx.font = font;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'middle';
  const words = text.split(' ');
  const fullW = ctx.measureText(text).width;
  const spaceW = ctx.measureText(' ').width;
  let curX = align === 'center' ? cx - fullW * 0.5 : cx;
  const step = Math.max(0.06, durSec) / Math.max(1, words.length);
  const strikeProg = strikeAtSec !== undefined ? smoothstep(strikeAtSec, strikeAtSec + 0.52, t) : 0;
  const dimFactor = 1 - 0.45 * strikeProg;

  for (let i = 0; i < words.length; i++) {
    const w = words[i];
    const wWidth = ctx.measureText(w).width;
    const wAlpha = smoothstep(startSec + i * step, startSec + i * step + Math.min(0.22, step * 1.5), t);
    if (wAlpha > 0.005) {
      ctx.save();
      ctx.globalAlpha = alpha * wAlpha * dimFactor;
      if (glowRgb) {
        ctx.shadowColor = `rgba(${glowRgb}, 0.42)`;
        ctx.shadowBlur = 14;
      }
      ctx.fillStyle = color;
      ctx.fillText(w, curX, y);
      ctx.restore();
    }
    curX += wWidth + spaceW;
  }

  if (strikeProg > 0.01) {
    const sx0 = (align === 'center' ? cx - fullW * 0.5 : cx) - 16;
    const sx1 = sx0 + (fullW + 32) * strikeProg;
    ctx.save();
    ctx.globalAlpha = alpha;
    glowStroke(ctx, () => { ctx.moveTo(sx0, y); ctx.lineTo(sx1, y); }, GOLD_CINEMA.ember, GOLD_CINEMA.emberGlow, 3.6, 14, 0.50);
    ctx.restore();
  }
  ctx.restore();
}

export function drawCinemaMug(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  scale: number,
  tilt: number,
  t: number,
  alpha = 1,
  steamScale = 1
) {
  if (alpha <= 0.001) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(cx, cy);
  ctx.rotate(tilt);
  ctx.scale(scale, scale);
  const rx = 64, h = 146, ry = 20;

  const halo = ctx.createRadialGradient(26, -18, 10, 0, 0, 175);
  halo.addColorStop(0, 'rgba(255, 212, 120, 0.24)');
  halo.addColorStop(0.5, 'rgba(245, 189, 79, 0.08)');
  halo.addColorStop(1, 'rgba(0, 0, 0, 0)');
  ctx.fillStyle = halo;
  ctx.beginPath(); ctx.arc(0, 0, 175, 0, Math.PI * 2); ctx.fill();

  const bodyGrad = ctx.createLinearGradient(-rx, -h * 0.2, rx, h * 0.2);
  bodyGrad.addColorStop(0.0, '#0C0A08');
  bodyGrad.addColorStop(0.35, '#19140F');
  bodyGrad.addColorStop(0.75, '#3A2B18');
  bodyGrad.addColorStop(0.94, '#8A6430');
  bodyGrad.addColorStop(1.0, '#E8C074');
  ctx.fillStyle = bodyGrad;
  ctx.beginPath();
  ctx.moveTo(-rx, -h * 0.5);
  ctx.lineTo(-rx * 0.93, h * 0.44);
  ctx.ellipse(0, h * 0.44, rx * 0.93, ry * 0.88, 0, Math.PI, 0, true);
  ctx.lineTo(rx, -h * 0.5);
  ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2);
  ctx.fill();

  ctx.fillStyle = '#0B0806';
  ctx.beginPath(); ctx.ellipse(0, -h * 0.5, rx * 0.92, ry * 0.82, 0, 0, Math.PI * 2); ctx.fill();
  const liqY = -h * 0.38;
  glowStroke(ctx, () => { ctx.ellipse(0, liqY, rx * 0.84, ry * 0.66, 0, 0, Math.PI * 2); }, GOLD_CINEMA.goldHot, GOLD_CINEMA.goldGlow, 1.5, 8, 0.34);

  glowStroke(ctx, () => {
    ctx.ellipse(0, -h * 0.5, rx, ry, 0, 0, Math.PI * 2);
    ctx.moveTo(-rx, -h * 0.5); ctx.lineTo(-rx * 0.93, h * 0.44);
    ctx.ellipse(0, h * 0.44, rx * 0.93, ry * 0.88, 0, Math.PI, 0, true);
    ctx.lineTo(rx, -h * 0.5);
    ctx.moveTo(rx - 1, -h * 0.30); ctx.bezierCurveTo(rx + 52, -h * 0.34, rx + 54, h * 0.22, rx - 3, h * 0.20);
    ctx.moveTo(rx - 1, -h * 0.17); ctx.bezierCurveTo(rx + 33, -h * 0.19, rx + 35, h * 0.09, rx - 2, h * 0.07);
  }, GOLD_CINEMA.warmWhite, GOLD_CINEMA.goldGlow, 1.9, 9, 0.26);

  if (steamScale > 0.02) {
    for (let i = -1; i <= 1; i++) {
      const sx = i * 20;
      const topH = -h * (0.58 + 0.45 * steamScale);
      const sg = ctx.createLinearGradient(sx, -h * 0.54, sx, topH);
      sg.addColorStop(0, `rgba(255, 224, 150, ${(0.42 * steamScale).toFixed(2)})`);
      sg.addColorStop(1, 'rgba(255,255,255,0)');
      ctx.strokeStyle = sg;
      ctx.lineWidth = 1.6;
      const sway = Math.sin(t * 2.4 + i * 1.4) * 10;
      ctx.beginPath();
      ctx.moveTo(sx, -h * 0.55);
      ctx.bezierCurveTo(sx - 8 + sway, -h * 0.72, sx + 9 - sway, -h * 0.86, sx + sway * 0.4, topH);
      ctx.stroke();
    }
  }
  ctx.restore();
}

export function drawBrassKey(ctx: CanvasRenderingContext2D, cx: number, cy: number, scale: number, rot: number, alpha = 1) {
  if (alpha <= 0.005) return;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.translate(cx, cy);
  ctx.rotate(rot);
  ctx.scale(scale, scale);
  glowStroke(ctx, () => {
    ctx.arc(-44, 0, 22, 0, Math.PI * 2);
    ctx.moveTo(-22, 0); ctx.lineTo(54, 0);
    ctx.moveTo(26, 0); ctx.lineTo(26, 16);
    ctx.moveTo(42, 0); ctx.lineTo(42, 20);
  }, GOLD_CINEMA.goldHot, GOLD_CINEMA.goldGlow, 2.2, 10, 0.34);
  ctx.restore();
}

export function drawCinemaClock(
  ctx: CanvasRenderingContext2D,
  cx: number,
  cy: number,
  radius: number,
  handAngle: number,
  accentCol: string,
  accentRgb: string,
  t: number,
  waveSpeed: number,
  alpha = 1
) {
  if (alpha <= 0.002) return;
  ctx.save();
  ctx.globalAlpha = alpha;

  for (let k = 0; k < 3; k++) {
    const phase = ((t * waveSpeed * 0.38 + k / 3) % 1);
    const rr = radius + phase * 108;
    const ra = (1 - phase) * 0.22;
    ctx.strokeStyle = `rgba(${accentRgb}, ${ra.toFixed(3)})`;
    ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(cx, cy, rr, 0, Math.PI * 2); ctx.stroke();
  }

  const amb = ctx.createRadialGradient(cx, cy, 4, cx, cy, radius * 1.65);
  amb.addColorStop(0, `rgba(${accentRgb}, 0.20)`);
  amb.addColorStop(0.55, `rgba(${accentRgb}, 0.06)`);
  amb.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = amb;
  ctx.beginPath(); ctx.arc(cx, cy, radius * 1.65, 0, Math.PI * 2); ctx.fill();

  const dialGrad = ctx.createRadialGradient(cx - radius * 0.25, cy - radius * 0.25, 8, cx, cy, radius);
  dialGrad.addColorStop(0, '#1B1611');
  dialGrad.addColorStop(1, '#080706');
  ctx.fillStyle = dialGrad;
  ctx.beginPath(); ctx.arc(cx, cy, radius, 0, Math.PI * 2); ctx.fill();

  glowStroke(ctx, () => { ctx.arc(cx, cy, radius, 0, Math.PI * 2); }, accentCol, accentRgb, 2.6, 13, 0.34);

  ctx.lineCap = 'round';
  for (let i = 0; i < 12; i++) {
    const a = (i * Math.PI) / 6 - Math.PI * 0.5;
    const major = i % 3 === 0;
    const rOut = radius - 6;
    const rIn = major ? radius - 25 : radius - 14;
    ctx.strokeStyle = major ? GOLD_CINEMA.warmWhite : `rgba(${accentRgb}, 0.55)`;
    ctx.lineWidth = major ? 2.5 : 1.5;
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * rIn, cy + Math.sin(a) * rIn);
    ctx.lineTo(cx + Math.cos(a) * rOut, cy + Math.sin(a) * rOut);
    ctx.stroke();
  }

  const startA = -Math.PI * 0.5;
  const modSweep = ((handAngle - startA) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2);
  ctx.fillStyle = `rgba(${accentRgb}, 0.085)`;
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.arc(cx, cy, radius - 8, startA, startA + modSweep, false);
  ctx.closePath();
  ctx.fill();

  const tipX = cx + Math.cos(handAngle) * (radius - 22);
  const tipY = cy + Math.sin(handAngle) * (radius - 22);
  glowStroke(ctx, () => { ctx.moveTo(cx, cy); ctx.lineTo(tipX, tipY); }, GOLD_CINEMA.warmWhite, accentRgb, 3.0, 12, 0.42);

  const slowA = startA + (handAngle - startA) * 0.14;
  ctx.strokeStyle = `rgba(${accentRgb}, 0.72)`;
  ctx.lineWidth = 2.6;
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.lineTo(cx + Math.cos(slowA) * (radius * 0.48), cy + Math.sin(slowA) * (radius * 0.48));
  ctx.stroke();

  ctx.fillStyle = GOLD_CINEMA.warmWhite;
  ctx.beginPath(); ctx.arc(cx, cy, 5.5, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
}

export function drawPerspectiveRoom(
  ctx: CanvasRenderingContext2D,
  w: number,
  h: number,
  bx0: number,
  by0: number,
  bw: number,
  bh: number,
  floorGlow: number,
  wallTintRgb: string,
  scrollOffset = 0,
  showDoorSeam = false
) {
  ctx.save();
  if (floorGlow > 0.01) {
    const fg = ctx.createLinearGradient(w * 0.5, by0 + bh, w * 0.5, h);
    fg.addColorStop(0, `rgba(${wallTintRgb}, ${(0.24 * floorGlow).toFixed(3)})`);
    fg.addColorStop(0.55, `rgba(${wallTintRgb}, ${(0.42 * floorGlow).toFixed(3)})`);
    fg.addColorStop(1, `rgba(255, 232, 165, ${(0.56 * floorGlow).toFixed(3)})`);
    ctx.fillStyle = fg;
    ctx.beginPath();
    ctx.moveTo(bx0, by0 + bh); ctx.lineTo(bx0 + bw, by0 + bh);
    ctx.lineTo(w, h); ctx.lineTo(0, h); ctx.closePath();
    ctx.fill();

    const lg = ctx.createLinearGradient(0, h, 0, by0);
    lg.addColorStop(0, `rgba(${wallTintRgb}, ${(0.26 * floorGlow).toFixed(3)})`);
    lg.addColorStop(0.65, `rgba(${wallTintRgb}, ${(0.06 * floorGlow).toFixed(3)})`);
    lg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = lg;
    ctx.beginPath();
    ctx.moveTo(0, 0); ctx.lineTo(bx0, by0); ctx.lineTo(bx0, by0 + bh); ctx.lineTo(0, h); ctx.closePath();
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(w, 0); ctx.lineTo(bx0 + bw, by0); ctx.lineTo(bx0 + bw, by0 + bh); ctx.lineTo(w, h); ctx.closePath();
    ctx.fill();

    const bg = ctx.createRadialGradient(w * 0.5, by0 + bh, 30, w * 0.5, by0 + bh * 0.5, bw * 0.82);
    bg.addColorStop(0, `rgba(${wallTintRgb}, ${(0.24 * floorGlow).toFixed(3)})`);
    bg.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = bg;
    ctx.fillRect(bx0, by0, bw, bh);
  }

  if (scrollOffset > 0.01) {
    ctx.strokeStyle = 'rgba(245, 198, 102, 0.16)';
    ctx.lineWidth = 1.4;
    const step = 110;
    const off = scrollOffset % step;
    for (let y = -step; y < h + step; y += step) {
      const yy = y - off;
      ctx.beginPath();
      ctx.moveTo(45, yy); ctx.lineTo(bx0 - 65, yy * 0.72 + 150);
      ctx.moveTo(w - 45, yy); ctx.lineTo(bx0 + bw + 65, yy * 0.72 + 150);
      ctx.stroke();
    }
  }

  const edgeCol = floorGlow > 0.3 ? GOLD_CINEMA.gold : 'rgba(232, 223, 209, 0.52)';
  const edgeRgb = floorGlow > 0.3 ? GOLD_CINEMA.goldGlow : GOLD_CINEMA.platGlow;
  glowStroke(
    ctx,
    () => {
      ctx.rect(bx0, by0, bw, bh);
      ctx.moveTo(0, 0); ctx.lineTo(bx0, by0);
      ctx.moveTo(w, 0); ctx.lineTo(bx0 + bw, by0);
      ctx.moveTo(0, h); ctx.lineTo(bx0, by0 + bh);
      ctx.moveTo(w, h); ctx.lineTo(bx0 + bw, by0 + bh);
      for (const frac of [0.25, 0.5, 0.75]) {
        ctx.moveTo(bx0 + bw * frac, by0 + bh);
        ctx.lineTo(w * frac, h);
      }
    },
    edgeCol,
    edgeRgb,
    1.5,
    8,
    0.18 + floorGlow * 0.16
  );

  if (showDoorSeam) {
    ctx.strokeStyle = 'rgba(232, 223, 209, 0.16)';
    ctx.lineWidth = 1.2;
    const dw = bw * 0.54;
    const dx = bx0 + (bw - dw) * 0.5;
    const dy = by0 + bh * 0.16;
    ctx.strokeRect(dx, dy, dw, bh * 0.84);
    ctx.beginPath(); ctx.moveTo(w * 0.5, dy); ctx.lineTo(w * 0.5, by0 + bh); ctx.stroke();
  }
  ctx.restore();
}

export function sceneAlphaEnvelope(localT: number, dur: number, fadeIn = 0.42, fadeOut = 0.42): number {
  const aIn = smoothstep(0, fadeIn, localT);
  const aOut = 1 - smoothstep(Math.max(fadeIn, dur - fadeOut), dur, localT);
  return clamp01(aIn * aOut);
}
