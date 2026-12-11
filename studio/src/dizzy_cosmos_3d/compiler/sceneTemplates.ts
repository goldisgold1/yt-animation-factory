import { clamp01, smoothstep } from '../primitives';
import { assertSceneClearance, rotatedPropBox } from '../layoutGuards';
import { BeatCallout, TimelineScene } from './episodeTypes';
import {
  GOLD_CINEMA as P,
  accentColor,
  drawAmbientPool,
  drawBrassKey,
  drawCinemaClock,
  drawCinemaMug,
  drawDustField,
  drawLiveBarMeter,
  drawLiveCounter,
  drawPerspectiveRoom,
  drawWordReveal,
  glowStroke,
  sceneAlphaEnvelope,
} from './cinemaPrimitives';

// ============================================================================
// 14 REUSABLE 5-COLOR LUMINOUS OPTICAL SCENE TEMPLATES (DIZZY COSMOS v2.0)
// Upgraded against full 6-video Carter Studios catalog (qTIMc3bLP7k, hdJ3AYOo_cg):
//   - 5 distinct semantic neon hues (Gold, Electric Mint, Coral-Crimson, Violet, White)
//   - Snappy 0.25-0.40s kinetic pop-ins & 2.5x faster continuous physics motion
//   - ZERO right-column PowerPoint bullet lists (live meters, scopes, counters only!)
//   - Runtime assertSceneClearance() on multi-prop & connector layouts
// ============================================================================

export function drawBeatCallouts(
  ctx: CanvasRenderingContext2D,
  callouts: BeatCallout[] | undefined,
  localT: number,
  sceneAlpha: number
) {
  if (!callouts || callouts.length === 0) return;
  for (const c of callouts) {
    if (localT < c.atSec) continue;
    const inA = smoothstep(c.atSec, c.atSec + 0.20, localT);
    const outA = c.outSec !== undefined ? 1 - smoothstep(c.outSec - 0.20, c.outSec, localT) : 1;
    const a = inA * outA * sceneAlpha;
    if (a <= 0.004) continue;

    const { col, rgb } = accentColor(c.accent ?? 'ivory');
    const size = Math.max(32, c.sizePx ?? 48);
    const font = `${size >= 54 ? 700 : 600} ${size}px Inter, sans-serif`;
    const reveal = Math.min(0.45, c.revealSec ?? 0.36);

    let x = 960;
    let y = 128;
    let align: 'center' | 'left' = 'center';
    if (c.zone === 'top') {
      x = 960;
      y = 94;
    } else if (c.zone === 'bottom') {
      x = 960;
      y = 954;
    } else if (c.zone === 'center') {
      x = 960;
      y = 520;
    } else if (c.zone === 'right') {
      x = 1135;
      y = 485;
      align = 'left';
    } else if (c.zone === 'left') {
      x = 140;
      y = 485;
      align = 'left';
    }

    drawWordReveal(ctx, c.text, x, y, font, col, localT, c.atSec, reveal, a, rgb, align, c.strikeAtSec);
    if (c.subtext) {
      drawWordReveal(
        ctx,
        c.subtext,
        x,
        y + size * 1.12,
        '500 34px Inter, sans-serif',
        P.muted,
        localT,
        c.atSec + 0.35,
        Math.max(0.7, reveal * 0.8),
        a,
        undefined,
        align
      );
    }
  }
}

/** 1. CHAPTER PULSE: Fast 3-color expanding shockwave + racing horizontal photon streaks (zero dead dark card!) */
function drawChapterTitle(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const levelNum = String(scene.params?.level ?? 'Level One');
  const heading = String(scene.params?.heading ?? 'The Pulling Force');
  const subtitle = String(scene.params?.subtitle ?? '');

  drawAmbientPool(ctx, 760 + Math.sin(globalT * 1.4) * 160, 500, 740, P.mintGlow, 0.14 * alpha);
  drawAmbientPool(ctx, 1180 + Math.cos(globalT * 1.2) * 150, 560, 680, P.violetGlow, 0.12 * alpha);

  // Fast multi-color expanding shockwave rings (Mint, Gold, Violet)
  const ringCols = [P.mintGlow, P.goldGlow, P.violetGlow, P.emberGlow];
  for (let k = 0; k < 4; k++) {
    const ph = (globalT * 0.55 + k / 4) % 1;
    const rad = 110 + ph * 860;
    ctx.strokeStyle = `rgba(${ringCols[k]}, ${((1 - ph) * 0.34 * alpha).toFixed(3)})`;
    ctx.lineWidth = 2.4;
    ctx.beginPath(); ctx.arc(960, 520, rad, 0, Math.PI * 2); ctx.stroke();
  }

  // Fast horizontal racing light streaks across screen
  for (let i = 0; i < 12; i++) {
    const sy = 150 + i * 74;
    const speed = 520 + (i % 4) * 210;
    const sx = ((globalT * speed + i * 317) % 2300) - 200;
    const colRgb = i % 3 === 0 ? P.mintGlow : i % 3 === 1 ? P.goldGlow : P.violetGlow;
    const lg = ctx.createLinearGradient(sx - 180, sy, sx, sy);
    lg.addColorStop(0, `rgba(${colRgb}, 0)`);
    lg.addColorStop(1, `rgba(${colRgb}, ${(0.42 * alpha).toFixed(2)})`);
    ctx.strokeStyle = lg;
    ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.moveTo(sx - 180, sy); ctx.lineTo(sx, sy); ctx.stroke();
  }
  drawDustField(ctx, globalT * 1.8, 0.90 * alpha, 28);

  const lineProg = smoothstep(0.05, 0.42, localT);
  const halfW = (420 + Math.sin(globalT * 3.4) * 34) * lineProg;
  if (halfW > 4) {
    ctx.save();
    ctx.globalAlpha = alpha * 0.92;
    glowStroke(ctx, () => { ctx.moveTo(960 - halfW, 535); ctx.lineTo(960 + halfW, 535); }, P.mintHot, P.mintGlow, 2.8, 14, 0.42);
    ctx.restore();
  }

  drawWordReveal(ctx, levelNum, 960, 412, '700 40px Inter, sans-serif', P.mintHot, localT, 0.04, 0.28, alpha, P.mintGlow);
  drawWordReveal(ctx, heading, 960, 482, '700 72px Inter, sans-serif', P.warmWhite, localT, 0.14, 0.36, alpha, P.platGlow);
  if (subtitle) {
    drawWordReveal(ctx, subtitle, 960, 596, '600 38px Inter, sans-serif', P.goldHot, localT, 0.30, 0.36, alpha, P.goldGlow);
  }
  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 2. MUG DROP HOOK: Gate-1-approved cinema mug drop & force arrow refutation */
function drawMugDropHook(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const dur = Math.max(4, scene.endSec - scene.startSec);
  const mode = String(scene.params?.mode ?? 'hook');
  const shiftFrac = smoothstep(dur * 0.52, dur * 0.62, localT);
  const floorFade = 1 - shiftFrac * 0.52;

  drawAmbientPool(ctx, 960, 560, 820, P.goldGlow, 0.095 * floorFade * alpha);
  ctx.save();
  ctx.globalAlpha = 0.42 * floorFade * alpha;
  const hg = ctx.createLinearGradient(240, 855, 1680, 855);
  hg.addColorStop(0, 'rgba(245, 189, 79, 0)');
  hg.addColorStop(0.5, 'rgba(245, 189, 79, 0.52)');
  hg.addColorStop(1, 'rgba(245, 189, 79, 0)');
  ctx.strokeStyle = hg;
  ctx.lineWidth = 1.6;
  ctx.beginPath(); ctx.moveTo(240, 855); ctx.lineTo(1680, 855); ctx.stroke();
  ctx.restore();

  drawDustField(ctx, globalT, 0.68 * alpha, 0);

  const shiftLeft = mode === 'outro' ? 0 : shiftFrac;
  const mugX = 960 - shiftLeft * 365;
  const dropFrac = clamp01((localT - 0.55) / Math.min(3.0, dur * 0.35));
  const dropEase = dropFrac * dropFrac;
  const mugY = mode === 'outro'
    ? 440 + Math.sin(localT * 1.1) * 26 + dropEase * 90
    : 360 + dropEase * 170;
  const mugTilt = -0.04 - dropEase * 0.14;

  const trailA = smoothstep(0.55, 1.25, localT) * (1 - shiftFrac);
  if (trailA > 0.01) {
    const tg = ctx.createLinearGradient(mugX, 210, mugX, mugY - 115);
    tg.addColorStop(0, 'rgba(245, 189, 79, 0)');
    tg.addColorStop(1, `rgba(245, 189, 79, ${(0.35 * trailA).toFixed(3)})`);
    ctx.strokeStyle = tg; ctx.lineWidth = 2.0;
    ctx.beginPath(); ctx.moveTo(mugX, 210); ctx.lineTo(mugX, mugY - 115); ctx.stroke();
  }

  drawCinemaMug(ctx, mugX, mugY, 1.42, mugTilt, localT < 3.6 ? localT : 3.6, alpha, 0.80);

  if (mode === 'hook') {
    const vecIn = smoothstep(dur * 0.28, dur * 0.34, localT);
    const vecKill = smoothstep(dur * 0.68, dur * 0.76, localT);
    const vecAlpha = vecIn * (1 - vecKill);
    if (vecAlpha > 0.01) {
      const vy0 = mugY + 162;
      const vLen = 84 * (1 - vecKill);
      if (vLen > 4) {
        assertSceneClearance(
          `${scene.id}_MugArrow`,
          [rotatedPropBox('mug', mugX, mugY, 64, 82, 1.42, mugTilt, 0)],
          [{ id: 'gravity_arrow', x0: mugX, y0: vy0, x1: mugX, y1: vy0 + vLen }],
          28,
          24
        );
        ctx.save();
        ctx.globalAlpha = vecAlpha * alpha;
        glowStroke(ctx, () => {
          ctx.moveTo(mugX, vy0); ctx.lineTo(mugX, vy0 + vLen);
          if (vLen > 18) {
            ctx.moveTo(mugX - 10, vy0 + vLen - 14); ctx.lineTo(mugX, vy0 + vLen); ctx.lineTo(mugX + 10, vy0 + vLen - 14);
          }
        }, P.ember, P.emberGlow, 2.4, 10, 0.36);
        ctx.restore();
      }
    }

    const rx = 1235;
    const h2In = smoothstep(dur * 0.56, dur * 0.61, localT);
    if (h2In > 0.005) {
      drawWordReveal(ctx, 'Except nothing pulled it.', rx, 415, '500 42px Inter, sans-serif', P.muted, localT, dur * 0.56, 0.85, h2In * alpha);
    }
    const line1In = smoothstep(dur * 0.69, dur * 0.74, localT);
    if (line1In > 0.005) {
      drawWordReveal(ctx, 'Not a pulling force.', rx, 520, '600 60px Inter, sans-serif', P.ivory, localT, dur * 0.69, 0.55, line1In * alpha, P.platGlow, 'center', dur * 0.75);
    }
    const line2In = smoothstep(dur * 0.84, dur * 0.89, localT);
    if (line2In > 0.005) {
      drawWordReveal(ctx, 'Not at all.', rx, 628, '700 66px Inter, sans-serif', P.goldHot, localT, dur * 0.84, 0.45, line2In * alpha, P.goldGlow);
    }
  }
  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 3. PERSPECTIVE ELEVATOR: Freefall snap, Deep-Space Rocket (9.8 m/s²), or Floor Electromagnetic Push */
function drawPerspectiveElevator(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const mode = String(scene.params?.mode ?? 'freefall');
  const snapAt = Number(scene.params?.snapAtSec ?? 2.0);
  const rushAt = Number(scene.params?.rushAtSec ?? 4.2);

  const bx0 = 490, by0 = 210, bw = 940, bh = 590;
  const dtSnap = Math.max(0, localT - snapAt);
  const snapT = clamp01(dtSnap / 0.52);
  const floorRush = mode === 'rocket'
    ? smoothstep(0.4, 2.2, localT)
    : mode === 'floor_push'
    ? 0.88 + 0.12 * Math.sin(localT * 2.5)
    : smoothstep(rushAt, rushAt + 1.3, localT);
  const roomRgb = mode === 'rocket' ? P.violetGlow : mode === 'floor_push' ? P.emberGlow : P.mintGlow;
  const roomCol = mode === 'rocket' ? P.violetHot : mode === 'floor_push' ? P.ember : P.mintHot;
  const scroll = mode === 'rocket'
    ? localT * localT * 135 + localT * 310
    : mode === 'floor_push'
    ? localT * 340
    : (dtSnap > 0 ? dtSnap * dtSnap * 260 : 0);

  drawPerspectiveRoom(ctx, 1920, 1080, bx0, by0, bw, bh, 0.24 + floorRush * 0.76, roomRgb, scroll, mode !== 'rocket');

  if (mode === 'freefall') {
    const cabTopY = by0;
    if (dtSnap <= 0.01) {
      glowStroke(ctx, () => { ctx.moveTo(960, 0); ctx.lineTo(960, cabTopY); }, P.mintHot, P.mintGlow, 3.2, 14, 0.42);
    } else {
      const upperEnd = (cabTopY - 18) - dtSnap * dtSnap * 2100;
      if (upperEnd > 0) {
        glowStroke(ctx, () => { ctx.moveTo(960, 0); ctx.lineTo(960, upperEnd); }, P.ember, P.emberGlow, 3.4, 15, 0.52);
      }
      const flash = Math.exp(-dtSnap * 5.0);
      if (flash > 0.02) {
        const fg = ctx.createRadialGradient(960, cabTopY, 2, 960, cabTopY, 175 * flash);
        fg.addColorStop(0, `rgba(255, 255, 255, ${(0.95 * flash).toFixed(2)})`);
        fg.addColorStop(0.5, `rgba(54, 245, 196, ${(0.55 * flash).toFixed(2)})`);
        fg.addColorStop(1, 'rgba(54, 245, 196, 0)');
        ctx.fillStyle = fg; ctx.beginPath(); ctx.arc(960, cabTopY, 175 * flash, 0, Math.PI * 2); ctx.fill();
      }
    }
  } else if (mode === 'rocket' || mode === 'floor_push') {
    // Fast upward thrust / electromagnetic push vectors streaming rapidly from floor
    ctx.save();
    ctx.globalAlpha = 0.85 * alpha;
    for (let i = 0; i < 7; i++) {
      const ax = 420 + i * 180;
      const pulse = (localT * 2.4 + i * 0.17) % 1;
      const ay0 = 910 - pulse * 75;
      const ay1 = ay0 - 72;
      glowStroke(ctx, () => {
        ctx.moveTo(ax, ay0); ctx.lineTo(ax, ay1);
        ctx.moveTo(ax - 12, ay1 + 18); ctx.lineTo(ax, ay1); ctx.lineTo(ax + 12, ay1 + 18);
      }, roomCol, roomRgb, 2.8, 12, 0.44);
    }
    ctx.restore();
  }

  drawDustField(ctx, globalT * 1.7, 0.88 * alpha, (mode !== 'freefall' || dtSnap > 0) ? 260 : 40);

  if (floorRush > 0.05) {
    ctx.save();
    ctx.globalAlpha = floorRush * 0.68 * alpha;
    for (let i = 0; i < 18; i++) {
      const sx = 240 + i * 86;
      const sy = 1060 - ((globalT * 740 + i * 137) % 720);
      const g = ctx.createLinearGradient(sx, sy + 140, sx, sy);
      g.addColorStop(0, `rgba(${roomRgb}, 0)`);
      g.addColorStop(0.5, `rgba(${roomRgb}, 0.62)`);
      g.addColorStop(1, 'rgba(255, 255, 255, 0)');
      ctx.strokeStyle = g; ctx.lineWidth = 2.4;
      ctx.beginPath(); ctx.moveTo(sx, sy + 140); ctx.lineTo(sx, sy); ctx.stroke();
    }
    ctx.restore();
  }

  const floatY = mode === 'rocket'
    ? 48 * smoothstep(2.0, 4.4, localT)
    : -42 * snapT + Math.sin(globalT * 2.1) * 9 * snapT;
  const mugY = 658 + floatY;
  const keyY = 636 + floatY * 1.08;

  assertSceneClearance(
    `${scene.id}_ElevatorProps`,
    [
      { id: 'headline_zone', x0: 620, y0: 220, x1: 1300, y1: 378 },
      rotatedPropBox('cabin_mug', 815, mugY, 64, 82, 1.12, -0.14 * snapT, 40),
      rotatedPropBox('cabin_key', 1145, keyY, 54, 24, 1.12, 0.4, 0),
    ],
    [],
    28,
    24
  );

  drawCinemaMug(ctx, 815, mugY, 1.12, -0.14 * snapT + Math.sin(globalT * 1.4) * 0.04 * snapT, globalT, alpha, 0.45);
  drawBrassKey(ctx, 1145, keyY, 1.12, -0.35 + snapT * 0.72 + Math.sin(globalT * 1.7) * 0.08 * snapT, alpha);

  const headline = String(scene.params?.headline ?? '');
  const subline = String(scene.params?.subline ?? '');
  if (headline) {
    drawWordReveal(ctx, headline, 960, 266, '600 58px Inter, sans-serif', P.warmWhite, localT, 0.35, 0.95, alpha, P.platGlow);
  }
  if (subline) {
    drawWordReveal(ctx, subline, 960, 336, '700 64px Inter, sans-serif', P.goldHot, localT, 1.15, 0.95, alpha, P.goldGlow);
  }
  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 4. TWIN CLOCKS: Side-by-side elevation clocks proving time gradient */
function drawTwinClocks(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const leftTitle = String(scene.params?.leftTitle ?? 'Ticks faster');
  const leftSub = String(scene.params?.leftSub ?? 'At your head');
  const rightTitle = String(scene.params?.rightTitle ?? 'Ticks slower');
  const rightSub = String(scene.params?.rightSub ?? 'At the floor');
  const bridge = String(scene.params?.bridgeLabel ?? '33 cm higher');
  const fastRate = Number(scene.params?.fastRate ?? 1.95);
  const slowRate = Number(scene.params?.slowRate ?? 0.92);

  drawAmbientPool(ctx, 560, 470, 640, P.mintGlow, 0.16 * alpha);
  drawAmbientPool(ctx, 1360, 580, 640, P.emberGlow, 0.16 * alpha);
  drawDustField(ctx, globalT * 1.5, 0.78 * alpha, 0);

  const leftX = 545, leftY = 460;
  const rightX = 1375, rightY = 600;
  const sx0 = leftX + 195, sy0 = leftY + 18;
  const sx1 = rightX - 195, sy1 = rightY + 18;
  const labelY = 424;

  const slopeIn = smoothstep(0.25, 0.65, localT);
  if (slopeIn > 0.01) {
    assertSceneClearance(
      `${scene.id}_Clocks`,
      [
        { id: 'clock_left', x0: leftX - 152, y0: leftY - 152, x1: leftX + 152, y1: leftY + 152 },
        { id: 'clock_right', x0: rightX - 152, y0: rightY - 152, x1: rightX + 152, y1: rightY + 152 },
        { id: 'bridge_label', x0: 960 - 165, y0: labelY - 24, x1: 960 + 165, y1: labelY + 24 },
      ],
      [{ id: 'slope_dashed_line', x0: sx0, y0: sy0, x1: sx1, y1: sy1 }],
      28,
      24
    );
    ctx.save();
    ctx.globalAlpha = slopeIn * 0.72 * alpha;
    ctx.setLineDash([8, 8]);
    ctx.strokeStyle = P.goldHot; ctx.lineWidth = 2.6;
    ctx.beginPath(); ctx.moveTo(sx0, sy0); ctx.lineTo(sx1, sy1); ctx.stroke();
    ctx.setLineDash([]);
    // Fast traveling pulse beads streaming along the time-gradient slope
    for (let k = 0; k < 5; k++) {
      const ph = (globalT * 0.85 + k / 5) % 1;
      const bx = sx0 + (sx1 - sx0) * ph;
      const by = sy0 + (sy1 - sy0) * ph;
      ctx.fillStyle = ph < 0.5 ? P.mintHot : P.ember;
      ctx.beginPath(); ctx.arc(bx, by, 5.5, 0, Math.PI * 2); ctx.fill();
    }
    ctx.restore();
    drawWordReveal(ctx, bridge, 960, labelY, '700 42px Inter, sans-serif', P.goldHot, localT, 0.35, 0.35, slopeIn * alpha, P.goldGlow);
  }

  drawCinemaClock(ctx, leftX, leftY, 152, -Math.PI * 0.5 + localT * fastRate * 1.45, P.mintHot, P.mintGlow, globalT, 2.2, alpha);
  drawCinemaClock(ctx, rightX, rightY, 152, -Math.PI * 0.5 + localT * slowRate * 1.25, P.ember, P.emberGlow, globalT, 1.05, alpha);

  drawWordReveal(ctx, leftTitle, leftX, leftY + 215, '700 48px Inter, sans-serif', P.mintHot, localT, 0.12, 0.32, alpha, P.mintGlow);
  drawWordReveal(ctx, leftSub, leftX, leftY + 272, '500 34px Inter, sans-serif', P.muted, localT, 0.25, 0.32, alpha);
  drawWordReveal(ctx, rightTitle, rightX, rightY + 215, '700 48px Inter, sans-serif', P.ember, localT, 0.35, 0.32, alpha, P.emberGlow);
  drawWordReveal(ctx, rightSub, rightX, rightY + 272, '500 34px Inter, sans-serif', P.muted, localT, 0.48, 0.32, alpha);

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 5. ORBIT INVERSE SQUARE: Fast 3-color orbital simulation + LIVE animated ratio meters (ZERO bullet lists!) */
function drawOrbitInverseSquare(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const cx = 590, cy = 560;
  const mode = String(scene.params?.mode ?? 'inverse_square');
  drawAmbientPool(ctx, cx, cy, 580, mode === 'bentley_letter' ? P.violetGlow : P.mintGlow, 0.16 * alpha);
  drawDustField(ctx, globalT * 1.6, 0.82 * alpha, 0);

  // Fast pulsing concentric multi-color gravity shells (Mint -> Violet)
  for (let i = 1; i <= 4; i++) {
    const ph = (globalT * 0.45 + i * 0.25) % 1;
    const rad = 110 + i * 78 + Math.sin(globalT * 2.6 + i) * 6;
    const shellRgb = i % 2 === 0 ? P.violetGlow : P.mintGlow;
    ctx.strokeStyle = `rgba(${shellRgb}, ${((0.46 / i) * (0.7 + 0.3 * Math.sin(ph * Math.PI)) * alpha).toFixed(3)})`;
    ctx.lineWidth = i === 4 ? 2.6 : 1.6;
    ctx.setLineDash(i === 4 ? [10, 10] : []);
    ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.stroke();
  }
  ctx.setLineDash([]);

  // Illuminated Mint-Emerald Earth
  const eg = ctx.createRadialGradient(cx - 28, cy - 26, 8, cx, cy, 88);
  eg.addColorStop(0, '#1C4D46');
  eg.addColorStop(0.6, '#0A2226');
  eg.addColorStop(1, '#04090B');
  ctx.fillStyle = eg;
  ctx.beginPath(); ctx.arc(cx, cy, 88, 0, Math.PI * 2); ctx.fill();
  glowStroke(ctx, () => { ctx.arc(cx, cy, 88, 0, Math.PI * 2); }, P.mintHot, P.mintGlow, 2.6, 14, 0.44);

  // Fast repeating Coral apple drop near Earth surface
  const appleAngle = -Math.PI * 0.32;
  const appleCycle = (localT * 0.85) % 1;
  const appleDist = 148 - appleCycle * appleCycle * 46;
  const ax = cx + Math.cos(appleAngle) * appleDist;
  const ay = cy + Math.sin(appleAngle) * appleDist;
  glowStroke(ctx, () => { ctx.arc(ax, ay, 9, 0, Math.PI * 2); }, P.ember, P.emberGlow, 2.4, 12, 0.55);
  ctx.fillStyle = P.ember; ctx.beginPath(); ctx.arc(ax, ay, 8, 0, Math.PI * 2); ctx.fill();

  // 3.8x faster orbiting Moon + luminous arc trail + live Gold/Mint vectors
  const orbitR = 350;
  const moonA = -Math.PI * 0.45 + localT * 1.08;
  const mx = cx + Math.cos(moonA) * orbitR;
  const my = cy + Math.sin(moonA) * orbitR;
  glowStroke(ctx, () => { ctx.arc(cx, cy, orbitR, moonA - 1.15, moonA); }, P.goldHot, P.goldGlow, 2.8, 12, 0.40);

  const tx = mx - Math.sin(moonA) * 108;
  const ty = my + Math.cos(moonA) * 108;
  const fx = mx - Math.cos(moonA) * 92;
  const fy = my - Math.sin(moonA) * 92;
  glowStroke(ctx, () => { ctx.moveTo(mx, my); ctx.lineTo(tx, ty); }, P.mintHot, P.mintGlow, 2.4, 11, 0.42);
  glowStroke(ctx, () => { ctx.moveTo(mx, my); ctx.lineTo(fx, fy); }, P.ember, P.emberGlow, 2.6, 12, 0.48);

  // Dashed mystery void beam in Bentley mode (pulsing Coral)
  if (mode === 'bentley_letter') {
    ctx.save();
    ctx.setLineDash([8, 10]);
    const pulseA = 0.45 + 0.45 * Math.sin(globalT * 5.2);
    glowStroke(ctx, () => { ctx.moveTo(cx + Math.cos(moonA) * 95, cy + Math.sin(moonA) * 95); ctx.lineTo(mx, my); }, P.violetHot, P.violetGlow, 2.6, 14, 0.42 * pulseA);
    ctx.restore();
  }

  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath(); ctx.arc(mx, my, 18, 0, Math.PI * 2); ctx.fill();
  glowStroke(ctx, () => { ctx.arc(mx, my, 18, 0, Math.PI * 2); }, P.goldHot, P.goldGlow, 2.2, 12, 0.44);

  // LIVE ANIMATED PHYSICS METERS ON RIGHT (ZERO PowerPoint bullets!)
  const rx = 1090;
  const meterW = 690;
  const p1 = smoothstep(0.15, 0.95, localT);
  const p2 = smoothstep(1.2, 2.2, localT);
  const p3 = smoothstep(2.4, 3.2, localT);

  if (mode === 'bentley_letter') {
    drawLiveCounter(ctx, rx, 295, '1693', 'Newton to Bentley', P.goldHot, P.goldGlow, p1 * alpha);
    drawLiveBarMeter(ctx, rx, 445, meterW, 'Math Accuracy', `${Math.round(p1 * 99.9)}%`, p1 * 0.98, P.mintHot, P.mintGlow, p1 * alpha);
    drawLiveBarMeter(ctx, rx, 585, meterW, 'Mechanism Known', '0%', 0.02 + 0.02 * Math.sin(globalT * 6), P.ember, P.emberGlow, p2 * alpha);
    drawWordReveal(ctx, '"Action across empty space"', rx, 735, '700 44px Inter, sans-serif', P.violetHot, localT, 2.4, 0.40, p3 * alpha, P.violetGlow, 'left');
  } else {
    const distNum = Math.max(1, Math.round(p1 * 60));
    const pullDen = Math.max(1, Math.round(1 + p2 * 3599));
    drawLiveCounter(ctx, rx, 295, `1 / ${pullDen.toLocaleString()}`, 'Gravity pull at Moon', P.goldHot, P.goldGlow, p1 * alpha);
    drawLiveBarMeter(ctx, rx, 455, meterW, 'Orbit Distance', `${distNum}x Earth radius`, p1 * 0.92, P.mintHot, P.mintGlow, p1 * alpha);
    drawLiveBarMeter(ctx, rx, 595, meterW, 'Pull Strength (1/r^2)', `${(100 / Math.max(1, pullDen)).toFixed(2)}%`, 1 - p2 * 0.94, P.ember, P.emberGlow, p2 * alpha);
    drawLiveBarMeter(ctx, rx, 735, meterW, 'Sideways Velocity', 'Keeps missing Earth', 0.85 + 0.08 * Math.sin(globalT * 4), P.violetHot, P.violetGlow, p3 * alpha);
  }

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 6. SUN VANISH RACE: 500s (8m 20s) Sunlight Wave vs Instant Newton Break */
function drawSunVanishRace(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const mode = String(scene.params?.mode ?? 'newton_crack');
  const dur = Math.max(6, scene.endSec - scene.startSec);
  const vanishAt = dur * 0.22;
  const vanished = smoothstep(vanishAt, vanishAt + 0.6, localT);
  const sunX = 360, earthX = 1480, cy = 550;

  drawAmbientPool(ctx, sunX, cy, 480, P.goldGlow, (0.28 * (1 - vanished * 0.82)) * alpha);
  drawDustField(ctx, globalT, 0.60 * alpha, 0);

  // Sun (shining -> dashed empty ghost ring when it vanishes!)
  const sunR = 112;
  if (vanished < 0.96) {
    ctx.save();
    ctx.globalAlpha = (1 - vanished) * alpha;
    const sg = ctx.createRadialGradient(sunX, cy, 10, sunX, cy, sunR * 1.45);
    sg.addColorStop(0, '#FFF8D6');
    sg.addColorStop(0.55, '#F5BD4F');
    sg.addColorStop(1, 'rgba(245, 189, 79, 0)');
    ctx.fillStyle = sg;
    ctx.beginPath(); ctx.arc(sunX, cy, sunR * 1.45, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  }
  if (vanished > 0.05) {
    ctx.save();
    ctx.globalAlpha = vanished * alpha * 0.65;
    ctx.setLineDash([10, 12]);
    ctx.strokeStyle = P.ember; ctx.lineWidth = 2.6;
    ctx.beginPath(); ctx.arc(sunX, cy, sunR, 0, Math.PI * 2); ctx.stroke();
    ctx.restore();
    drawWordReveal(ctx, 'Sun gone', sunX, cy, '600 34px Inter, sans-serif', P.ember, localT, vanishAt + 0.3, 0.5, vanished * alpha, P.emberGlow);
  }

  // Light travel track (500 seconds = 8m 20s)
  const trackStart = sunX + sunR + 36;
  const trackEnd = earthX - 88;
  const raceProg = clamp01((localT - vanishAt) / Math.max(4.5, dur * 0.62));
  const waveX = trackStart + (trackEnd - trackStart) * raceProg;

  ctx.strokeStyle = 'rgba(232, 223, 209, 0.22)';
  ctx.lineWidth = 2.0;
  ctx.beginPath(); ctx.moveTo(trackStart, cy); ctx.lineTo(trackEnd, cy); ctx.stroke();

  // Light & Gravity dual-color wave packets racing across streaming particles
  if (localT > vanishAt) {
    glowStroke(ctx, () => {
      for (let x = trackStart; x <= waveX; x += 6) {
        const yy = cy - 16 + Math.sin((x - globalT * 420) * 0.065) * 18;
        if (x === trackStart) ctx.moveTo(x, yy);
        else ctx.lineTo(x, yy);
      }
    }, P.goldHot, P.goldGlow, 2.8, 14, 0.48);

    glowStroke(ctx, () => {
      for (let x = trackStart; x <= waveX; x += 6) {
        const yy = cy + 20 + Math.cos((x - globalT * 420) * 0.055) * 16;
        if (x === trackStart) ctx.moveTo(x, yy);
        else ctx.lineTo(x, yy);
      }
    }, P.mintHot, P.mintGlow, 2.6, 12, 0.44);

    // Expanding Violet/Coral shockwave burst when Sun vanishes
    const blastR = sunR + Math.max(0, localT - vanishAt) * 180;
    if (blastR < 900) {
      ctx.strokeStyle = `rgba(185, 131, 255, ${(Math.max(0, 1 - blastR / 900) * 0.55 * alpha).toFixed(3)})`;
      ctx.lineWidth = 3.0;
      ctx.beginPath(); ctx.arc(sunX, cy, blastR, 0, Math.PI * 2); ctx.stroke();
    }

    const secNow = Math.min(500, Math.round(raceProg * 500));
    drawWordReveal(ctx, `${secNow} s`, Math.min(trackEnd - 90, Math.max(trackStart + 70, waveX)), cy - 76, '700 46px Inter, sans-serif', P.goldHot, localT, vanishAt, 0.15, alpha, P.goldGlow);
  }

  // Mint-rimmed Earth at right
  const driftOff = mode === 'newton_crack'
    ? smoothstep(vanishAt + 0.15, vanishAt + 1.8, localT) * 165
    : smoothstep(0.95, 1.0, raceProg) * 110;
  const ey = cy - driftOff;
  ctx.fillStyle = '#0A2528';
  ctx.beginPath(); ctx.arc(earthX, ey, 46, 0, Math.PI * 2); ctx.fill();
  glowStroke(ctx, () => { ctx.arc(earthX, ey, 46, 0, Math.PI * 2); }, P.mintHot, P.mintGlow, 2.6, 13, 0.44);

  // Live bottom timeline progress bar (8m 20s)
  drawLiveBarMeter(ctx, 410, 825, 1100, 'Light & Gravity Travel Time', `${Math.min(500, Math.round(raceProg * 500))} / 500 s`, raceProg, P.goldHot, P.goldGlow, alpha);
  const botText = mode === 'newton_crack'
    ? 'Newton predicted instant break: 0 s'
    : 'Orbit and sunlight vanish together at 500 s';
  drawWordReveal(ctx, botText, 960, 922, '600 38px Inter, sans-serif', mode === 'newton_crack' ? P.ember : P.mintHot, localT, vanishAt + 0.5, 0.40, alpha, mode === 'newton_crack' ? P.emberGlow : P.mintGlow);

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 7. APOLLO 15 VACUUM DROP: Animated 1.32 kg Hammer & 30 g Falcon Feather */
function drawApollo15Vacuum(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const dur = Math.max(6, scene.endSec - scene.startSec);
  drawAmbientPool(ctx, 680, 560, 620, P.goldGlow, 0.10 * alpha);
  drawDustField(ctx, globalT, 0.45 * alpha, 0);

  // 2x Faster rhythmic vacuum drop cycle (3.2s) + bright Mint/Gold visual contrast + LIVE meters on right
  const cycle = (localT % 3.2) / 3.2;
  const dropP = clamp01((cycle - 0.10) / 0.65);
  const cx = 640, topY = 235, groundY = 875;
  const startDropY = topY + 132;
  const dropY = startDropY + dropP * dropP * (groundY - startDropY - 88);

  drawAmbientPool(ctx, cx, 560, 620, P.mintGlow, 0.14 * alpha);
  glowStroke(ctx, () => { ctx.arc(cx, groundY + 420, 620, Math.PI * 1.25, Math.PI * 1.75); }, P.mintHot, P.mintGlow, 2.2, 10, 0.30);

  const scaleX = 250;
  glowStroke(ctx, () => {
    ctx.moveTo(scaleX - 12, startDropY); ctx.lineTo(scaleX + 8, startDropY);
    ctx.moveTo(scaleX, startDropY); ctx.lineTo(scaleX, groundY);
    ctx.moveTo(scaleX - 12, groundY); ctx.lineTo(scaleX + 8, groundY);
  }, P.violetHot, P.violetGlow, 2.0, 9, 0.34);
  ctx.font = '700 34px Inter, sans-serif';
  ctx.fillStyle = P.violetHot; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
  ctx.fillText('1.6 m', scaleX - 24, (startDropY + groundY) * 0.5);

  ctx.save();
  ctx.setLineDash([7, 7]);
  glowStroke(ctx, () => { ctx.moveTo(355, dropY); ctx.lineTo(925, dropY); }, P.mintHot, P.mintGlow, 2.0, 10, 0.42);
  ctx.restore();

  const hx = 485, fx = 810;
  const labelY = topY - 8;
  assertSceneClearance(
    `${scene.id}_ApolloLabels`,
    [
      { id: 'hammer_lbl', x0: hx - 130, y0: labelY - 22, x1: hx + 130, y1: labelY + 22 },
      { id: 'feather_lbl', x0: fx - 120, y0: labelY - 22, x1: fx + 120, y1: labelY + 22 },
      { id: 'feather_prop', x0: fx - 38, y0: dropY - 76, x1: fx + 38, y1: dropY + 90 },
      { id: 'hammer_prop', x0: hx - 64, y0: dropY - 28, x1: hx + 64, y1: dropY + 145 },
    ],
    [],
    28,
    24
  );

  // Electric Mint Hammer (1.32 kg)
  ctx.save();
  ctx.translate(hx, dropY);
  ctx.rotate(-0.18);
  glowStroke(ctx, () => {
    ctx.moveTo(-54, -20); ctx.lineTo(34, -20); ctx.lineTo(62, -5); ctx.lineTo(34, 11); ctx.lineTo(-54, 11); ctx.closePath();
    ctx.rect(-12, 11, 22, 14);
    ctx.rect(-7, 25, 11, 116);
  }, P.mintHot, P.mintGlow, 2.4, 12, 0.38);
  ctx.restore();

  // Solar Gold Feather (30 g)
  ctx.save();
  ctx.translate(fx, dropY);
  ctx.rotate(0.22);
  glowStroke(ctx, () => {
    ctx.moveTo(-4, 88);
    ctx.quadraticCurveTo(8, 10, 4, -72);
    ctx.moveTo(4, -72);
    ctx.bezierCurveTo(-28, -48, -32, -8, -16, 22);
    ctx.lineTo(-8, 17); ctx.lineTo(-13, 32);
    ctx.quadraticCurveTo(-7, 48, -2, 56);
    ctx.moveTo(4, -72);
    ctx.bezierCurveTo(34, -44, 36, -2, 18, 26);
    ctx.lineTo(11, 20); ctx.lineTo(15, 36);
    ctx.quadraticCurveTo(7, 50, 0, 58);
  }, P.goldHot, P.goldGlow, 2.2, 11, 0.40);
  ctx.restore();

  // Impact ring flash when both land simultaneously!
  if (dropP > 0.94) {
    const imp = (cycle - 0.75) / 0.25;
    const ir = 20 + Math.max(0, imp) * 140;
    const ia = Math.max(0, 1 - imp) * 0.7 * alpha;
    ctx.strokeStyle = `rgba(54, 245, 196, ${ia.toFixed(2)})`;
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.ellipse(hx, groundY - 4, ir, ir * 0.22, 0, 0, Math.PI * 2); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(fx, groundY - 4, ir, ir * 0.22, 0, 0, Math.PI * 2); ctx.stroke();
  }

  ctx.textAlign = 'center';
  ctx.font = '700 32px Inter, sans-serif'; ctx.fillStyle = P.mintHot;
  ctx.fillText('Hammer (1.32 kg)', hx, labelY);
  ctx.fillStyle = P.goldHot;
  ctx.fillText('Feather (30 g)', fx, labelY);

  // LIVE TELEMETRY METERS ON RIGHT (ZERO PowerPoint bullets!)
  const rx = 1090, mw = 680;
  const fallSpeed = (dropP * 2.28).toFixed(2);
  drawLiveCounter(ctx, rx, 290, `${fallSpeed} m/s`, 'Identical fall speed in vacuum', P.mintHot, P.mintGlow, alpha);
  drawLiveBarMeter(ctx, rx, 450, mw, 'Hammer Mass', '1,320 g (44x)', 0.96, P.ember, P.emberGlow, alpha);
  drawLiveBarMeter(ctx, rx, 585, mw, 'Feather Mass', '30 g (1x)', 0.06, P.goldHot, P.goldGlow, alpha);
  drawLiveBarMeter(ctx, rx, 720, mw, 'Landing Time Gap', '0.000 s (Mass cancels)', 0.03, P.mintHot, P.mintGlow, alpha);

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 8. RUBBER SHEET SHATTER: Exposes Circular Gravity Myth -> Morphs to 99% Bent Time */
function drawRubberSheetShatter(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const dur = Math.max(8, scene.endSec - scene.startSec);
  const shatterAt = Number(scene.params?.shatterAtSec ?? dur * 0.34);
  const morphTimeAt = Number(scene.params?.morphTimeAtSec ?? dur * 0.58);
  const shatterP = smoothstep(shatterAt, shatterAt + 0.6, localT);
  const timeP = smoothstep(morphTimeAt, morphTimeAt + 1.2, localT);

  drawAmbientPool(ctx, 720, 560, 680, timeP > 0.5 ? P.goldGlow : P.emberGlow, 0.12 * alpha);
  drawDustField(ctx, globalT, 0.60 * alpha, 0);

  // Phase A: Rubber sheet dip + bowling ball + hidden circular downward gravity arrow
  const sheetAlpha = (1 - timeP) * alpha;
  if (sheetAlpha > 0.01) {
    ctx.save();
    ctx.globalAlpha = sheetAlpha;
    const cx = 660, cy = 485;
    const sheetPulse = 1 + 0.08 * Math.sin(globalT * 2.1);
    for (let row = -4; row <= 4; row++) {
      ctx.strokeStyle = 'rgba(232, 223, 209, 0.32)';
      ctx.lineWidth = 1.7;
      ctx.beginPath();
      for (let i = -18; i <= 18; i++) {
        const x = cx + i * 24;
        const dist = Math.hypot(i * 24, row * 38);
        const ripple = Math.sin(dist * 0.032 - globalT * 3.4) * 5.5;
        const dip = (165 * sheetPulse) / (1 + (dist / 135) * (dist / 135));
        const y = cy + row * 22 + dip + ripple;
        if (i === -18) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    // Bowling ball sitting in dip
    const bg = ctx.createRadialGradient(cx - 18, cy + 72, 6, cx, cy + 92, 56);
    bg.addColorStop(0, '#443628'); bg.addColorStop(1, '#0C0A08');
    ctx.fillStyle = bg;
    ctx.beginPath(); ctx.arc(cx, cy + 92, 56, 0, Math.PI * 2); ctx.fill();
    glowStroke(ctx, () => { ctx.arc(cx, cy + 92, 56, 0, Math.PI * 2); }, P.platinum, P.platGlow, 2.0, 9, 0.26);

    // Orbiting marble
    const mA = localT * 1.9;
    const mx = cx + Math.cos(mA) * 195;
    const my = cy + 62 + Math.sin(mA) * 58;
    ctx.fillStyle = P.goldHot;
    ctx.beginPath(); ctx.arc(mx, my, 12, 0, Math.PI * 2); ctx.fill();

    // Hidden gravity arrow underneath sheet (exposing circular logic!)
    if (shatterP > 0.02) {
      ctx.save();
      ctx.globalAlpha = shatterP * sheetAlpha;
      glowStroke(ctx, () => {
        ctx.moveTo(cx, cy + 200); ctx.lineTo(cx, cy + 315);
        ctx.moveTo(cx - 14, cy + 295); ctx.lineTo(cx, cy + 315); ctx.lineTo(cx + 14, cy + 295);
      }, P.ember, P.emberGlow, 3.2, 14, 0.45);
      drawWordReveal(ctx, 'Hidden Earth gravity underneath', cx, cy + 356, '600 34px Inter, sans-serif', P.ember, localT, shatterAt, 0.65, shatterP * sheetAlpha, P.emberGlow);
      ctx.restore();
    }

    drawWordReveal(ctx, 'The rubber sheet trap', 1170, 385, '600 46px Inter, sans-serif', P.ivory, localT, 0.4, 0.8, sheetAlpha, P.platGlow, 'left');
    drawWordReveal(ctx, 'Uses gravity to explain gravity.', 1170, 465, '500 36px Inter, sans-serif', P.ember, localT, shatterAt, 0.9, shatterP * sheetAlpha, P.emberGlow, 'left', shatterAt + 1.8);
    ctx.restore();
  }

  // Phase B: 3-Color Bent Time Strata (Electric Mint fast top -> Gold mid -> Coral slow floor) + Live 99% Meter!
  if (timeP > 0.01) {
    ctx.save();
    ctx.globalAlpha = timeP * alpha;
    const tx = 610;
    for (let i = 0; i < 8; i++) {
      const y = 240 + i * 86;
      const frac = i / 7;
      const col = frac < 0.35
        ? `rgba(54, 245, 196, ${(0.58 - frac * 0.3).toFixed(2)})`
        : frac < 0.7
        ? `rgba(255, 212, 102, 0.48)`
        : `rgba(255, 84, 104, ${(0.35 + frac * 0.35).toFixed(2)})`;
      ctx.strokeStyle = col;
      ctx.lineWidth = 2.6;
      ctx.beginPath();
      for (let x = 190; x <= 1010; x += 20) {
        const bend = Math.sin((x - 190) / 820 * Math.PI) * (22 + frac * 42);
        const yy = y + bend + Math.sin(globalT * (5.2 - frac * 2.8) + x * 0.024) * 5.5;
        if (x === 190) ctx.moveTo(x, yy);
        else ctx.lineTo(x, yy);
      }
      ctx.stroke();
    }
    const mugDriftY = 420 + smoothstep(morphTimeAt + 0.5, dur - 1.2, localT) * 200;
    drawCinemaMug(ctx, tx, mugDriftY, 1.18, -0.06, globalT * 1.4, timeP * alpha, 0.65);

    const rx = 1090, mw = 680;
    drawLiveCounter(ctx, rx, 310, '99%', 'Of Earth gravity is bent time', P.goldHot, P.goldGlow, timeP * alpha);
    drawLiveBarMeter(ctx, rx, 480, mw, 'Top of Mug (Time Rate)', 'FASTER', 0.92 + 0.05 * Math.sin(globalT * 5), P.mintHot, P.mintGlow, timeP * alpha);
    drawLiveBarMeter(ctx, rx, 620, mw, 'Bottom of Mug (Time Rate)', 'SLOWER', 0.42 - 0.04 * Math.sin(globalT * 2), P.ember, P.emberGlow, timeP * alpha);
    ctx.restore();
  }

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 9. HARVARD TOWER GAMMA: Fast 3-color tower beam + LIVE DUAL-WAVE FREQUENCY OSCILLOSCOPE (ZERO bullet list!) */
function drawHarvardTowerGamma(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  drawAmbientPool(ctx, 560, 560, 600, P.mintGlow, 0.15 * alpha);
  drawAmbientPool(ctx, 1380, 540, 540, P.violetGlow, 0.12 * alpha);
  drawDustField(ctx, globalT * 1.6, 0.80 * alpha, 0);

  const tx = 580, topY = 230, botY = 860, tw = 175;
  glowStroke(ctx, () => {
    ctx.rect(tx - tw * 0.5, topY, tw, botY - topY);
    ctx.moveTo(tx - tw * 0.65, botY); ctx.lineTo(tx + tw * 0.65, botY);
  }, P.mintHot, P.mintGlow, 2.2, 11, 0.34);

  const bx = tx - tw * 0.5 - 64;
  glowStroke(ctx, () => {
    ctx.moveTo(bx - 12, topY); ctx.lineTo(bx + 12, topY);
    ctx.moveTo(bx, topY); ctx.lineTo(bx, botY);
    ctx.moveTo(bx - 12, botY); ctx.lineTo(bx + 12, botY);
  }, P.violetHot, P.violetGlow, 2.0, 9, 0.34);
  ctx.font = '700 34px Inter, sans-serif';
  ctx.fillStyle = P.violetHot; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
  ctx.fillText('22.5 m', bx - 22, (topY + botY) * 0.5);

  // Fast repeating downward gamma beam visibly shifting Gold -> Violet -> Coral compression
  const beamProg = clamp01((localT % 2.4) / 1.85);
  const beamEnd = topY + 28 + (botY - topY - 56) * beamProg;
  glowStroke(ctx, () => {
    for (let y = topY + 28; y <= beamEnd; y += 3) {
      const frac = (y - topY) / (botY - topY);
      const phase = (y - topY) * (0.08 + frac * 0.10) - globalT * 18.0;
      const x = tx + Math.sin(phase) * 38;
      if (y === topY + 28) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
  }, P.goldHot, P.goldGlow, 2.8, 14, 0.48);

  ctx.fillStyle = P.mintHot; ctx.beginPath(); ctx.arc(tx, topY + 22, 12, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = P.ember; ctx.beginPath(); ctx.arc(tx, botY - 22, 12, 0, Math.PI * 2); ctx.fill();

  // LIVE DUAL-WAVE OSCILLOSCOPE ON RIGHT (Top Roof Wave vs Floor Blue-Shifted Wave!)
  const ox = 1040, ow = 720;
  drawLiveCounter(ctx, ox, 280, '1959', 'Harvard Tower (Pound & Rebka)', P.goldHot, P.goldGlow, alpha);

  // Scope 1: Roof Emission Frequency (Electric Mint)
  ctx.font = '600 32px Inter, sans-serif'; ctx.textAlign = 'left'; ctx.fillStyle = P.mintHot;
  ctx.fillText('Roof Emission', ox, 420);
  glowStroke(ctx, () => {
    for (let x = 0; x <= ow; x += 6) {
      const yy = 495 + Math.sin(x * 0.032 - globalT * 11.0) * 34;
      if (x === 0) ctx.moveTo(ox + x, yy); else ctx.lineTo(ox + x, yy);
    }
  }, P.mintHot, P.mintGlow, 2.8, 13, 0.44);

  // Scope 2: Floor Shifted Frequency (Vivid Coral - visibly compressed!)
  ctx.fillStyle = P.ember;
  ctx.fillText('Floor Arrival (Compressed)', ox, 620);
  glowStroke(ctx, () => {
    for (let x = 0; x <= ow; x += 6) {
      const yy = 695 + Math.sin(x * 0.058 - globalT * 17.0) * 34;
      if (x === 0) ctx.moveTo(ox + x, yy); else ctx.lineTo(ox + x, yy);
    }
  }, P.ember, P.emberGlow, 2.8, 13, 0.48);

  drawLiveBarMeter(ctx, ox, 810, ow, 'Time Shift', 'CONFIRMED (1959)', 1.0, P.violetHot, P.violetGlow, alpha);
  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 10. LIGO GRAVITATIONAL WAVES: Multi-color Inspiral + LIVE CHIRP GRAPH & FRINGE SCOPE (ZERO bullet list!) */
function drawLigoGravitationalWaves(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const mode = String(scene.params?.mode ?? 'black_holes');
  drawAmbientPool(ctx, 560, 560, 640, P.violetGlow, 0.16 * alpha);
  drawAmbientPool(ctx, 1360, 540, 560, P.mintGlow, 0.12 * alpha);
  drawDustField(ctx, globalT * 1.7, 0.84 * alpha, 0);

  if (mode === 'black_holes' || mode === 'neutron_race') {
    const cx = 560, cy = 545;
    const rippleCols = [P.violetGlow, P.mintGlow, P.goldGlow];
    for (let k = 0; k < 7; k++) {
      const phase = (globalT * 0.85 + k / 7) % 1;
      const rx = 85 + phase * 440;
      const ry = rx * (0.84 + 0.16 * Math.sin(globalT * 6.5 + k));
      ctx.strokeStyle = `rgba(${rippleCols[k % 3]}, ${((1 - phase) * 0.52 * alpha).toFixed(3)})`;
      ctx.lineWidth = 2.6;
      ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, globalT * 1.35, 0, Math.PI * 2); ctx.stroke();
    }

    const inspiral = clamp01(localT / Math.max(6, (scene.endSec - scene.startSec) * 0.65));
    const sep = 160 * (1 - inspiral * 0.76);
    const omega = 3.2 + inspiral * 7.5;
    const ang = globalT * omega;
    const b1x = cx + Math.cos(ang) * sep;
    const b1y = cy + Math.sin(ang) * sep * 0.62;
    const b2x = cx - Math.cos(ang) * sep;
    const b2y = cy - Math.sin(ang) * sep * 0.62;

    const r1 = mode === 'neutron_race' ? 24 : 38;
    const r2 = mode === 'neutron_race' ? 22 : 31;
    ctx.fillStyle = mode === 'neutron_race' ? '#FFFFFF' : '#050508';
    ctx.beginPath(); ctx.arc(b1x, b1y, r1, 0, Math.PI * 2); ctx.fill();
    glowStroke(ctx, () => { ctx.arc(b1x, b1y, r1, 0, Math.PI * 2); }, P.goldHot, P.goldGlow, 3.0, 16, 0.52);
    ctx.beginPath(); ctx.arc(b2x, b2y, r2, 0, Math.PI * 2); ctx.fill();
    glowStroke(ctx, () => { ctx.arc(b2x, b2y, r2, 0, Math.PI * 2); }, P.mintHot, P.mintGlow, 2.8, 15, 0.50);

    // LIVE SCROLLING LIGO CHIRP WAVEFORM GRAPH ON RIGHT
    const rx = 1070, rw = 700;
    if (mode === 'neutron_race') {
      const gapP = smoothstep(0.4, 2.2, localT);
      drawLiveCounter(ctx, rx, 290, '1.7 s', 'Gap after 130M light-years', P.goldHot, P.goldGlow, alpha);
      drawLiveBarMeter(ctx, rx, 455, rw, 'Gravity Wave Arrival', '100.000000%', gapP, P.mintHot, P.mintGlow, alpha);
      drawLiveBarMeter(ctx, rx, 595, rw, 'Gamma Light Arrival', '100.000000%', gapP * 0.99, P.goldHot, P.goldGlow, alpha);
      drawLiveBarMeter(ctx, rx, 735, rw, 'Speed of Gravity', '= Speed of Light (c)', gapP, P.violetHot, P.violetGlow, alpha);
    } else {
      const hz = Math.round(35 + inspiral * 215);
      drawLiveCounter(ctx, rx, 290, `${hz} Hz`, 'GW150914 Live Chirp Signal', P.mintHot, P.mintGlow, alpha);
      // Scrolling accelerating frequency chirp waveform!
      glowStroke(ctx, () => {
        for (let x = 0; x <= rw; x += 5) {
          const xf = x / rw;
          const amp = (16 + xf * xf * 62) * (xf > 0.88 ? Math.max(0, 1 - (xf - 0.88) * 8) : 1);
          const yy = 520 + Math.sin(xf * xf * 44 - globalT * 14) * amp;
          if (x === 0) ctx.moveTo(rx + x, yy); else ctx.lineTo(rx + x, yy);
        }
      }, P.mintHot, P.mintGlow, 2.8, 14, 0.50);
      drawLiveBarMeter(ctx, rx, 670, rw, 'Mass to Ripples', '3.0 Solar Masses', smoothstep(0.5, 2.0, localT), P.goldHot, P.goldGlow, alpha);
      drawLiveBarMeter(ctx, rx, 795, rw, 'Distance Traveled', '1.3 Billion ly', 0.94, P.violetHot, P.violetGlow, alpha);
    }
  } else {
    // Fast 3-color LIGO 4 km Laser Interferometer + LIVE FRINGE SCOPE
    const ox = 365, oy = 775, armLen = 445;
    const osc = Math.sin(globalT * 8.5);
    const stretchX = osc * 22;
    const compY = -osc * 20;

    for (let i = 1; i <= 5; i++) {
      const rad = 160 + i * 115 + ((globalT * 140) % 115);
      ctx.strokeStyle = `rgba(185, 131, 255, ${(0.28 - i * 0.04).toFixed(3)})`;
      ctx.lineWidth = 2.0;
      ctx.beginPath(); ctx.arc(1050, 195, rad, Math.PI * 0.52, Math.PI * 1.05); ctx.stroke();
    }

    ctx.strokeStyle = 'rgba(255, 255, 255, 0.28)'; ctx.lineWidth = 1.8;
    ctx.strokeRect(ox - 22, oy - armLen - compY, 44, armLen + compY);
    ctx.strokeRect(ox, oy - 22, armLen + stretchX, 44);

    glowStroke(ctx, () => { ctx.moveTo(ox - 92, oy); ctx.lineTo(ox + armLen + stretchX - 10, oy); }, P.goldHot, P.goldGlow, 3.0, 14, 0.50);
    glowStroke(ctx, () => { ctx.moveTo(ox, oy + 115); ctx.lineTo(ox, oy - armLen - compY + 10); }, P.mintHot, P.mintGlow, 3.0, 14, 0.50);
    glowStroke(ctx, () => { ctx.moveTo(ox - 22, oy + 22); ctx.lineTo(ox + 22, oy - 22); }, P.ivory, P.platGlow, 2.8, 10, 0.36);

    ctx.font = '700 32px Inter, sans-serif'; ctx.fillStyle = P.goldHot; ctx.textAlign = 'center';
    ctx.fillText('4.0 km X-arm', ox + armLen * 0.52, oy + 64);
    ctx.save(); ctx.translate(ox - 58, oy - armLen * 0.5); ctx.rotate(-Math.PI / 2);
    ctx.fillStyle = P.mintHot; ctx.fillText('4.0 km Y-arm', 0, 0); ctx.restore();

    const rx = 1070, rw = 700;
    drawLiveCounter(ctx, rx, 290, '1 / 1,000', 'Width of a single proton', P.goldHot, P.goldGlow, alpha);
    // Live oscillating laser interference phase wave
    glowStroke(ctx, () => {
      for (let x = 0; x <= rw; x += 6) {
        const yy = 505 + Math.sin(x * 0.045 - globalT * 12) * 32 * (0.4 + 0.6 * Math.abs(osc));
        if (x === 0) ctx.moveTo(rx + x, yy); else ctx.lineTo(rx + x, yy);
      }
    }, P.ember, P.emberGlow, 2.8, 13, 0.48);
    drawLiveBarMeter(ctx, rx, 645, rw, 'X-Arm Stretch', `${(stretchX * 0.1).toFixed(1)} attometers`, 0.5 + osc * 0.42, P.goldHot, P.goldGlow, alpha);
    drawLiveBarMeter(ctx, rx, 775, rw, 'Y-Arm Squeeze', `${(compY * 0.1).toFixed(1)} attometers`, 0.5 - osc * 0.42, P.mintHot, P.mintGlow, alpha);
  }

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 11. QUANTUM PLANCK & GRAVITON: 4-Color Quantum Foam + LIVE SCALE ODOMETER & FORCE BARS (ZERO bullet list!) */
function drawQuantumPlanckGraviton(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const mode = String(scene.params?.mode ?? 'planck');
  drawAmbientPool(ctx, 590, 540, 680, mode === 'cliffhanger' ? P.mintGlow : P.violetGlow, 0.16 * alpha);
  drawDustField(ctx, globalT * 1.8, 0.85 * alpha, 0);

  if (mode === 'planck') {
    const cx = 560, cy = 545;
    const zoomP = smoothstep(0.2, 3.2, localT);
    const gridN = 8;
    for (let ix = -gridN; ix <= gridN; ix++) {
      for (let iy = -5; iy <= 5; iy++) {
        const bx = cx + ix * 52;
        const by = cy + iy * 52;
        const jitter = zoomP * 24;
        const jx = Math.sin(globalT * 14.5 + ix * 3.1 + iy * 1.7) * jitter;
        const jy = Math.cos(globalT * 13.9 + iy * 2.9 - ix * 1.3) * jitter;
        const r = 3.2 + zoomP * 4.2;
        const idx = Math.abs(ix + iy) % 3;
        ctx.fillStyle = idx === 0
          ? `rgba(54, 245, 196, ${(0.82 * alpha).toFixed(2)})`
          : idx === 1
          ? `rgba(185, 131, 255, ${(0.78 * alpha).toFixed(2)})`
          : `rgba(255, 84, 104, ${(0.74 * alpha).toFixed(2)})`;
        ctx.beginPath(); ctx.arc(bx + jx, by + jy, r, 0, Math.PI * 2); ctx.fill();
      }
    }

    const rx = 1080, rw = 690;
    const expNow = Math.round(zoomP * 35);
    drawLiveCounter(ctx, rx, 300, `10^-${expNow} m`, 'Zooming to the Planck Limit', P.violetHot, P.violetGlow, alpha);
    drawLiveBarMeter(ctx, rx, 470, rw, 'Smooth Relativity', `${Math.round((1 - zoomP * 0.92) * 100)}%`, 1 - zoomP * 0.92, P.mintHot, P.mintGlow, alpha);
    drawLiveBarMeter(ctx, rx, 605, rw, 'Quantum Foam Chaos', `${Math.round(zoomP * 100)}%`, zoomP, P.ember, P.emberGlow, alpha);
    drawLiveBarMeter(ctx, rx, 740, rw, 'Unified Theory Found', '0%', 0.03, P.goldHot, P.goldGlow, alpha);
  } else if (mode === 'graviton') {
    const cx = 560, cy = 545;
    const orbSpecs: Array<[string, string]> = [[P.mintHot, P.mintGlow], [P.violetHot, P.violetGlow], [P.goldHot, P.goldGlow]];
    for (let k = 0; k < 3; k++) {
      const ang = globalT * (2.6 + k * 0.65) + (k * Math.PI) / 3;
      glowStroke(ctx, () => { ctx.ellipse(cx, cy, 205, 76, ang, 0, Math.PI * 2); }, orbSpecs[k][0], orbSpecs[k][1], 2.8, 14, 0.44);
    }
    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath(); ctx.arc(cx, cy, 24 + Math.sin(globalT * 9) * 4, 0, Math.PI * 2); ctx.fill();
    glowStroke(ctx, () => { ctx.arc(cx, cy, 24 + Math.sin(globalT * 9) * 4, 0, Math.PI * 2); }, P.goldHot, P.goldGlow, 3.0, 16, 0.55);

    const rx = 1080, rw = 690;
    drawLiveCounter(ctx, rx, 295, 'Spin-2', 'Candidate Particle: Graviton', P.goldHot, P.goldGlow, alpha);
    drawLiveBarMeter(ctx, rx, 465, rw, 'Electromagnetism', '10^36x stronger', 0.98, P.mintHot, P.mintGlow, alpha);
    drawLiveBarMeter(ctx, rx, 600, rw, 'Gravity Strength', '1x (weakest force)', 0.04, P.ember, P.emberGlow, alpha);
    drawLiveBarMeter(ctx, rx, 735, rw, 'Gravitons Detected', '0', 0.02, P.violetHot, P.violetGlow, alpha);
  } else {
    drawCinemaClock(ctx, 960, 460, 165, -Math.PI * 0.5 + localT * 2.4, P.mintHot, P.mintGlow, globalT, 2.0, alpha);
    const aProg = smoothstep(0.25, 1.15, localT);
    const x0 = 580, x1 = 580 + 760 * aProg, ay = 708;
    if (aProg > 0.02) {
      glowStroke(ctx, () => {
        ctx.moveTo(x0, ay); ctx.lineTo(x1, ay);
        if (aProg > 0.85) {
          ctx.moveTo(x1 - 24, ay - 18); ctx.lineTo(x1, ay); ctx.lineTo(x1 - 24, ay + 18);
        }
      }, P.goldHot, P.goldGlow, 3.6, 16, 0.52);
    }
    drawWordReveal(ctx, 'Why does time only flow one way?', 960, 822, '700 58px Inter, sans-serif', P.warmWhite, localT, 0.25, 0.45, alpha, P.platGlow);
    drawWordReveal(ctx, 'Next episode: The Arrow of Time', 960, 906, '700 42px Inter, sans-serif', P.mintHot, localT, 1.4, 0.45, alpha, P.mintGlow);
  }

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

export function renderSceneCanvas2D(
  ctx: CanvasRenderingContext2D,
  scene: TimelineScene,
  localT: number,
  globalT: number,
  is3DBacked: boolean
) {
  const dur = Math.max(0.5, scene.endSec - scene.startSec);
  const alpha = sceneAlphaEnvelope(localT, dur, 0.18, 0.18);

  ctx.clearRect(0, 0, 1920, 1080);
  if (!is3DBacked) {
    ctx.fillStyle = P.bg;
    ctx.fillRect(0, 0, 1920, 1080);
  }

  if (alpha <= 0.002) return;

  ctx.save();
  ctx.globalAlpha = alpha;
  switch (scene.kind) {
    case 'chapter_title':
      drawChapterTitle(ctx, scene, localT, globalT, alpha);
      break;
    case 'mug_drop_hook':
      drawMugDropHook(ctx, scene, localT, globalT, alpha);
      break;
    case 'perspective_elevator':
      drawPerspectiveElevator(ctx, scene, localT, globalT, alpha);
      break;
    case 'twin_clocks':
      drawTwinClocks(ctx, scene, localT, globalT, alpha);
      break;
    case 'orbit_inverse_square':
      drawOrbitInverseSquare(ctx, scene, localT, globalT, alpha);
      break;
    case 'sun_vanish_race':
      drawSunVanishRace(ctx, scene, localT, globalT, alpha);
      break;
    case 'apollo15_vacuum':
      drawApollo15Vacuum(ctx, scene, localT, globalT, alpha);
      break;
    case 'rubber_sheet_shatter':
      drawRubberSheetShatter(ctx, scene, localT, globalT, alpha);
      break;
    case 'harvard_tower_gamma':
      drawHarvardTowerGamma(ctx, scene, localT, globalT, alpha);
      break;
    case 'ligo_gravitational_waves':
      drawLigoGravitationalWaves(ctx, scene, localT, globalT, alpha);
      break;
    case 'quantum_planck_graviton':
      drawQuantumPlanckGraviton(ctx, scene, localT, globalT, alpha);
      break;
    case 'spacetime_earth_3d':
    case 'curved_geodesic_3d':
    case 'gps_satellite_3d':
      // 3D WebGL hero renders underneath; draw crisp kinetic overlay callouts & stats on top!
      drawBeatCallouts(ctx, scene.callouts, localT, alpha);
      break;
  }
  ctx.restore();
}
