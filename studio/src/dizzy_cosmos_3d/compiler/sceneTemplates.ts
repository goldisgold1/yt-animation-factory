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
  drawPerspectiveRoom,
  drawWordReveal,
  glowStroke,
  sceneAlphaEnvelope,
} from './cinemaPrimitives';

// ============================================================================
// 14 REUSABLE OBSIDIAN & SOLAR GOLD CINEMA SCENE TEMPLATES
// Every template enforces:
//   - TV-safe typography (>= 32px primary/secondary labels)
//   - Zero HUD boxes, zero em-dashes, zero mid-word typewriter slicing
//   - Continuous living motion on every frame (zero static freezes)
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
    const inA = smoothstep(c.atSec, c.atSec + 0.32, localT);
    const outA = c.outSec !== undefined ? 1 - smoothstep(c.outSec - 0.32, c.outSec, localT) : 1;
    const a = inA * outA * sceneAlpha;
    if (a <= 0.004) continue;

    const { col, rgb } = accentColor(c.accent ?? 'ivory');
    const size = Math.max(32, c.sizePx ?? 48);
    const font = `${size >= 54 ? 700 : 600} ${size}px Inter, sans-serif`;
    const reveal = c.revealSec ?? 1.15;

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

/** 1. CHAPTER TITLE: Minimalist Obsidian level divider with expanding gold hairline & subtle living resonance rings */
function drawChapterTitle(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const levelNum = String(scene.params?.level ?? 'Level One');
  const heading = String(scene.params?.heading ?? 'The Pulling Force');
  const subtitle = String(scene.params?.subtitle ?? '');

  const breath = 0.85 + 0.25 * Math.sin(globalT * 1.4);
  drawAmbientPool(ctx, 960 + Math.sin(globalT * 0.6) * 45, 520, 760 * breath, P.goldGlow, 0.13 * alpha);
  // Subtle slow-expanding cosmic resonance rings behind chapter title (alive on every frame!)
  for (let k = 0; k < 3; k++) {
    const ph = (globalT * 0.22 + k / 3) % 1;
    const rad = 180 + ph * 560;
    ctx.strokeStyle = `rgba(245, 189, 79, ${((1 - ph) * 0.14 * alpha).toFixed(3)})`;
    ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.arc(960, 520, rad, 0, Math.PI * 2); ctx.stroke();
  }
  drawDustField(ctx, globalT, 0.72 * alpha, 14);

  const lineProg = smoothstep(0.15, 0.95, localT);
  const halfW = (360 + Math.sin(globalT * 1.6) * 28) * lineProg;
  if (halfW > 4) {
    ctx.save();
    ctx.globalAlpha = alpha * 0.85;
    glowStroke(ctx, () => { ctx.moveTo(960 - halfW, 535); ctx.lineTo(960 + halfW, 535); }, P.gold, P.goldGlow, 2.0, 10, 0.32);
    ctx.restore();
  }

  drawWordReveal(ctx, levelNum, 960, 412, '600 38px Inter, sans-serif', P.gold, localT, 0.10, 0.55, alpha, P.goldGlow);
  drawWordReveal(ctx, heading, 960, 482, '700 68px Inter, sans-serif', P.warmWhite, localT, 0.32, 0.85, alpha, P.platGlow);
  if (subtitle) {
    drawWordReveal(ctx, subtitle, 960, 594, '500 36px Inter, sans-serif', P.muted, localT, 0.72, 0.85, alpha);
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
  const scroll = mode === 'rocket'
    ? localT * localT * 55 + localT * 120
    : mode === 'floor_push'
    ? localT * 165
    : (dtSnap > 0 ? dtSnap * dtSnap * 120 : 0);

  drawPerspectiveRoom(ctx, 1920, 1080, bx0, by0, bw, bh, 0.16 + floorRush * 0.84, P.goldGlow, scroll, mode !== 'rocket');

  if (mode === 'freefall') {
    const cabTopY = by0;
    if (dtSnap <= 0.01) {
      glowStroke(ctx, () => { ctx.moveTo(960, 0); ctx.lineTo(960, cabTopY); }, P.platinum, P.platGlow, 3.0, 12, 0.32);
    } else {
      const upperEnd = (cabTopY - 18) - dtSnap * dtSnap * 1850;
      if (upperEnd > 0) {
        glowStroke(ctx, () => { ctx.moveTo(960, 0); ctx.lineTo(960, upperEnd); }, P.ember, P.emberGlow, 3.2, 14, 0.48);
      }
      const flash = Math.exp(-dtSnap * 6.0);
      if (flash > 0.02) {
        const fg = ctx.createRadialGradient(960, cabTopY, 2, 960, cabTopY, 130 * flash);
        fg.addColorStop(0, `rgba(255, 236, 175, ${(0.85 * flash).toFixed(2)})`);
        fg.addColorStop(1, 'rgba(245, 189, 79, 0)');
        ctx.fillStyle = fg; ctx.beginPath(); ctx.arc(960, cabTopY, 130 * flash, 0, Math.PI * 2); ctx.fill();
      }
    }
  } else if (mode === 'rocket' || mode === 'floor_push') {
    // Upward thrust / electromagnetic push vectors rising cleanly from bottom floor plane
    ctx.save();
    ctx.globalAlpha = 0.72 * alpha;
    for (let i = 0; i < 5; i++) {
      const ax = 540 + i * 210;
      const pulse = (localT * 1.4 + i * 0.2) % 1;
      const ay0 = 1020 - pulse * 95;
      const ay1 = ay0 - 85;
      glowStroke(ctx, () => {
        ctx.moveTo(ax, ay0); ctx.lineTo(ax, ay1);
        ctx.moveTo(ax - 11, ay1 + 16); ctx.lineTo(ax, ay1); ctx.lineTo(ax + 11, ay1 + 16);
      }, P.goldHot, P.goldGlow, 2.4, 10, 0.36);
    }
    ctx.restore();
  }

  drawDustField(ctx, globalT, 0.72 * alpha, (mode !== 'freefall' || dtSnap > 0) ? 115 : 0);

  if (floorRush > 0.06) {
    ctx.save();
    ctx.globalAlpha = floorRush * 0.52 * alpha;
    for (let i = 0; i < 14; i++) {
      const sx = 320 + i * 98;
      const sy = 1040 - ((globalT * 400 + i * 137) % 620);
      const g = ctx.createLinearGradient(sx, sy + 120, sx, sy);
      g.addColorStop(0, 'rgba(255, 226, 145, 0)');
      g.addColorStop(0.5, 'rgba(245, 189, 79, 0.50)');
      g.addColorStop(1, 'rgba(255, 244, 200, 0)');
      ctx.strokeStyle = g; ctx.lineWidth = 2.0;
      ctx.beginPath(); ctx.moveTo(sx, sy + 120); ctx.lineTo(sx, sy); ctx.stroke();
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

  drawAmbientPool(ctx, 560, 470, 620, P.goldGlow, 0.14 * alpha);
  drawAmbientPool(ctx, 1360, 580, 620, P.emberGlow, 0.12 * alpha);
  drawDustField(ctx, globalT, 0.58 * alpha, 0);

  const leftX = 545, leftY = 460;
  const rightX = 1375, rightY = 600;
  const sx0 = leftX + 195, sy0 = leftY + 18;
  const sx1 = rightX - 195, sy1 = rightY + 18;
  const labelY = 424;

  const slopeIn = smoothstep(0.9, 1.6, localT);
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
    ctx.globalAlpha = slopeIn * 0.56 * alpha;
    ctx.setLineDash([7, 9]);
    ctx.strokeStyle = P.gold; ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.moveTo(sx0, sy0); ctx.lineTo(sx1, sy1); ctx.stroke();
    ctx.restore();
    drawWordReveal(ctx, bridge, 960, labelY, '600 40px Inter, sans-serif', P.goldHot, localT, 1.1, 0.65, slopeIn * alpha, P.goldGlow);
  }

  drawCinemaClock(ctx, leftX, leftY, 152, -Math.PI * 0.5 + localT * fastRate, P.gold, P.goldGlow, globalT, 1.45, alpha);
  drawCinemaClock(ctx, rightX, rightY, 152, -Math.PI * 0.5 + localT * slowRate, P.ember, P.emberGlow, globalT, 0.72, alpha);

  drawWordReveal(ctx, leftTitle, leftX, leftY + 215, '700 48px Inter, sans-serif', P.goldHot, localT, 0.35, 0.60, alpha, P.goldGlow);
  drawWordReveal(ctx, leftSub, leftX, leftY + 272, '500 34px Inter, sans-serif', P.muted, localT, 0.65, 0.55, alpha);
  drawWordReveal(ctx, rightTitle, rightX, rightY + 215, '700 48px Inter, sans-serif', P.ember, localT, 0.85, 0.60, alpha, P.emberGlow);
  drawWordReveal(ctx, rightSub, rightX, rightY + 272, '500 34px Inter, sans-serif', P.muted, localT, 1.15, 0.55, alpha);

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 5. ORBIT INVERSE SQUARE: Newton 1687 Apple (1x) vs Moon (60x -> 1/3,600) */
function drawOrbitInverseSquare(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const cx = 630, cy = 565;
  drawAmbientPool(ctx, cx, cy, 560, P.goldGlow, 0.13 * alpha);
  drawDustField(ctx, globalT, 0.55 * alpha, 0);

  // Inverse-square concentric gravity field shells fading by 1/r^2
  for (let i = 1; i <= 4; i++) {
    const rad = 115 + i * 82 + Math.sin(globalT * 0.9 + i) * 3;
    const shellA = (0.34 / i) * alpha;
    ctx.strokeStyle = `rgba(245, 189, 79, ${shellA.toFixed(3)})`;
    ctx.lineWidth = i === 4 ? 2.2 : 1.3;
    ctx.setLineDash(i === 4 ? [8, 10] : []);
    ctx.beginPath(); ctx.arc(cx, cy, rad, 0, Math.PI * 2); ctx.stroke();
  }
  ctx.setLineDash([]);

  // Central Obsidian Earth with golden illuminated limb
  const eg = ctx.createRadialGradient(cx - 28, cy - 26, 8, cx, cy, 88);
  eg.addColorStop(0, '#362A1B');
  eg.addColorStop(0.6, '#14110E');
  eg.addColorStop(1, '#080706');
  ctx.fillStyle = eg;
  ctx.beginPath(); ctx.arc(cx, cy, 88, 0, Math.PI * 2); ctx.fill();
  glowStroke(ctx, () => { ctx.arc(cx, cy, 88, 0, Math.PI * 2); }, P.gold, P.goldGlow, 2.2, 11, 0.34);

  // Falling apple arc near Earth surface
  const appleAngle = -Math.PI * 0.32;
  const appleDist = 112 - ((localT * 14) % 18);
  const ax = cx + Math.cos(appleAngle) * appleDist;
  const ay = cy + Math.sin(appleAngle) * appleDist;
  ctx.fillStyle = P.ember;
  ctx.beginPath(); ctx.arc(ax, ay, 8, 0, Math.PI * 2); ctx.fill();

  // Orbiting Moon continuously falling & missing Earth along outer orbit (r = 360)
  const orbitR = 360;
  const moonA = -Math.PI * 0.45 + localT * 0.28;
  const mx = cx + Math.cos(moonA) * orbitR;
  const my = cy + Math.sin(moonA) * orbitR;

  // Tangent velocity vector + inward fall vector on Moon
  const tx = mx - Math.sin(moonA) * 95;
  const ty = my + Math.cos(moonA) * 95;
  const fx = mx - Math.cos(moonA) * 78;
  const fy = my - Math.sin(moonA) * 78;
  glowStroke(ctx, () => { ctx.moveTo(mx, my); ctx.lineTo(tx, ty); }, P.platinum, P.platGlow, 1.9, 8, 0.28);
  glowStroke(ctx, () => { ctx.moveTo(mx, my); ctx.lineTo(fx, fy); }, P.goldHot, P.goldGlow, 2.2, 10, 0.38);

  ctx.fillStyle = '#CFC6B8';
  ctx.beginPath(); ctx.arc(mx, my, 18, 0, Math.PI * 2); ctx.fill();
  glowStroke(ctx, () => { ctx.arc(mx, my, 18, 0, Math.PI * 2); }, P.warmWhite, P.platGlow, 1.8, 9, 0.30);

  // Right-column borderless physics milestones (TV-safe >= 34px!)
  const rx = 1140;
  const step1 = smoothstep(0.6, 1.3, localT);
  const step2 = smoothstep(3.2, 4.0, localT);
  const step3 = smoothstep(6.0, 6.8, localT);
  const spec = (y: number, label: string, val: string, col: string, vis: number, startS: number) => {
    if (vis <= 0.01) return;
    drawWordReveal(ctx, label, rx, y, '500 32px Inter, sans-serif', P.muted, localT, startS, 0.5, vis * alpha, undefined, 'left');
    drawWordReveal(ctx, val, rx, y + 48, '700 44px Inter, sans-serif', col, localT, startS + 0.2, 0.65, vis * alpha, col === P.goldHot ? P.goldGlow : P.platGlow, 'left');
  };
  const mode = String(scene.params?.mode ?? 'inverse_square');
  if (mode === 'bentley_letter') {
    spec(310, 'Isaac Newton (1693)', 'Letter to Richard Bentley', P.ivory, step1, 0.6);
    spec(495, 'Action across empty space', '"So great an absurdity"', P.ember, step2, 3.2);
    spec(680, 'What Newton had', 'Working math, zero mechanism.', P.goldHot, step3, 6.0);
  } else {
    spec(310, 'Moon distance from Earth', '60x farther than an apple', P.ivory, step1, 0.6);
    spec(495, 'Inverse square law (60 x 60)', '1 / 3,600 the pull', P.goldHot, step2, 3.2);
    spec(680, 'Why the Moon stays up', 'It falls and keeps missing.', P.platinum, step3, 6.0);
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

  // Animated photon / gravity ripple wave packet traveling at c
  if (localT > vanishAt) {
    glowStroke(ctx, () => {
      for (let x = trackStart; x <= waveX; x += 6) {
        const yy = cy + Math.sin((x - globalT * 260) * 0.065) * 18;
        if (x === trackStart) ctx.moveTo(x, yy);
        else ctx.lineTo(x, yy);
      }
    }, P.goldHot, P.goldGlow, 2.4, 11, 0.38);

    const secNow = Math.min(500, Math.round(raceProg * 500));
    drawWordReveal(ctx, `${secNow} s`, Math.min(trackEnd - 90, Math.max(trackStart + 70, waveX)), cy - 68, '700 42px Inter, sans-serif', P.goldHot, localT, vanishAt, 0.2, alpha, P.goldGlow);
  }

  // Earth at right (in Newton crack mode it breaks away at 0s; in Einstein resolved mode it waits full 500s!)
  const driftOff = mode === 'newton_crack'
    ? smoothstep(vanishAt + 0.2, vanishAt + 3.2, localT) * 145
    : smoothstep(0.95, 1.0, raceProg) * 95;
  const ey = cy - driftOff;
  ctx.fillStyle = '#1E1A15';
  ctx.beginPath(); ctx.arc(earthX, ey, 44, 0, Math.PI * 2); ctx.fill();
  glowStroke(ctx, () => { ctx.arc(earthX, ey, 44, 0, Math.PI * 2); }, P.ivory, P.platGlow, 2.2, 10, 0.32);

  // Clean bottom comparison stats (TV-safe >= 34px!)
  drawWordReveal(ctx, 'Sunlight delay: 8 min 20 sec (500 s)', 960, 840, '600 40px Inter, sans-serif', P.goldHot, localT, 0.8, 1.0, alpha, P.goldGlow);
  const botText = mode === 'newton_crack'
    ? 'Newton predicted instant orbit break: 0 seconds.'
    : 'Orbit and light vanish together at 500 seconds.';
  drawWordReveal(ctx, botText, 960, 916, '500 36px Inter, sans-serif', mode === 'newton_crack' ? P.ember : P.ivory, localT, vanishAt + 1.0, 1.0, alpha);

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 7. APOLLO 15 VACUUM DROP: Animated 1.32 kg Hammer & 30 g Falcon Feather */
function drawApollo15Vacuum(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const dur = Math.max(6, scene.endSec - scene.startSec);
  drawAmbientPool(ctx, 680, 560, 620, P.goldGlow, 0.10 * alpha);
  drawDustField(ctx, globalT, 0.45 * alpha, 0);

  // Repeating gentle smooth fall demonstration synchronized across scene duration
  const cycle = (localT % 6.2) / 6.2;
  const dropP = clamp01((cycle - 0.14) / 0.62);
  const cx = 680, topY = 235, groundY = 875;
  const startDropY = topY + 132;
  const dropY = startDropY + dropP * dropP * (groundY - startDropY - 88);

  // Subtle lunar horizon
  glowStroke(ctx, () => { ctx.arc(cx, groundY + 420, 620, Math.PI * 1.25, Math.PI * 1.75); }, P.platinum, P.platGlow, 1.6, 7, 0.18);

  // 1.6 m elevation scale
  const scaleX = 275;
  glowStroke(ctx, () => {
    ctx.moveTo(scaleX - 12, startDropY); ctx.lineTo(scaleX + 8, startDropY);
    ctx.moveTo(scaleX, startDropY); ctx.lineTo(scaleX, groundY);
    ctx.moveTo(scaleX - 12, groundY); ctx.lineTo(scaleX + 8, groundY);
  }, P.gold, P.goldGlow, 1.6, 7, 0.22);
  ctx.font = '600 32px Inter, sans-serif';
  ctx.fillStyle = P.gold; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
  ctx.fillText('1.6 m', scaleX - 24, (startDropY + groundY) * 0.5);

  // Lockstep dashed alignment line
  ctx.save();
  ctx.setLineDash([6, 8]);
  ctx.strokeStyle = 'rgba(245, 189, 79, 0.52)';
  ctx.lineWidth = 1.6;
  ctx.beginPath(); ctx.moveTo(395, dropY); ctx.lineTo(965, dropY); ctx.stroke();
  ctx.restore();

  const hx = 520, fx = 845;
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

  // Hammer (1.32 kg)
  ctx.save();
  ctx.translate(hx, dropY);
  ctx.rotate(-0.18);
  glowStroke(ctx, () => {
    ctx.moveTo(-54, -20); ctx.lineTo(34, -20); ctx.lineTo(62, -5); ctx.lineTo(34, 11); ctx.lineTo(-54, 11); ctx.closePath();
    ctx.rect(-12, 11, 22, 14);
    ctx.rect(-7, 25, 11, 116);
  }, P.ivory, P.platGlow, 2.0, 9, 0.26);
  ctx.restore();

  // Falcon feather (30 g)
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
  }, P.goldHot, P.goldGlow, 1.8, 9, 0.28);
  ctx.restore();

  ctx.textAlign = 'center';
  ctx.font = '600 32px Inter, sans-serif'; ctx.fillStyle = P.ivory;
  ctx.fillText('Hammer (1.32 kg)', hx, labelY);
  ctx.fillStyle = P.goldHot;
  ctx.fillText('Feather (30 g)', fx, labelY);

  // Borderless TV-safe right column
  const rx = 1150;
  const note = (y: number, k: string, v: string, col: string, at: number) => {
    drawWordReveal(ctx, k, rx, y, '500 32px Inter, sans-serif', P.muted, localT, at, 0.55, alpha, undefined, 'left');
    drawWordReveal(ctx, v, rx, y + 48, '700 42px Inter, sans-serif', col, localT, at + 0.25, 0.70, alpha, col === P.goldHot ? P.goldGlow : P.platGlow, 'left');
  };
  note(330, 'Apollo 15 on the Moon (1971)', 'Zero air resistance', P.platinum, 0.4);
  note(500, '44x heavier hammer', 'Hits at the exact same instant', P.goldHot, Math.min(3.5, dur * 0.25));
  note(670, 'Einstein saw the clue', 'Mass cancels out completely.', P.ivory, Math.min(7.5, dur * 0.55));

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

  // Phase B: Morph into 99% Bent Time Vertical Gradient + Stationary Mug Drifting Into Slower Time
  if (timeP > 0.01) {
    ctx.save();
    ctx.globalAlpha = timeP * alpha;
    const tx = 630;
    // Horizontal time-rate contour strata (bright gold faster at top -> deep ember slower at floor)
    for (let i = 0; i < 7; i++) {
      const y = 260 + i * 94;
      const frac = i / 6;
      const col = frac < 0.5 ? `rgba(245, 189, 79, ${(0.42 - frac * 0.25).toFixed(2)})` : `rgba(228, 102, 88, ${(0.18 + frac * 0.34).toFixed(2)})`;
      ctx.strokeStyle = col;
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      for (let x = 220; x <= 1040; x += 24) {
        const bend = Math.sin((x - 220) / 820 * Math.PI) * (18 + frac * 34);
        const yy = y + bend + Math.sin(globalT * (2.6 - frac * 1.5) + x * 0.02) * 3;
        if (x === 220) ctx.moveTo(x, yy);
        else ctx.lineTo(x, yy);
      }
      ctx.stroke();
    }
    const mugDriftY = 445 + smoothstep(morphTimeAt + 1.2, dur - 1.5, localT) * 165;
    drawCinemaMug(ctx, tx, mugDriftY, 1.18, -0.05, globalT, timeP * alpha, 0.55);

    const rx = 1135;
    drawWordReveal(ctx, '99% of Earth gravity', rx, 355, '700 54px Inter, sans-serif', P.goldHot, localT, morphTimeAt + 0.6, 0.9, timeP * alpha, P.goldGlow, 'left');
    drawWordReveal(ctx, 'comes from bent time.', rx, 425, '600 44px Inter, sans-serif', P.ivory, localT, morphTimeAt + 1.3, 0.9, timeP * alpha, P.platGlow, 'left');
    drawWordReveal(ctx, 'Top of mug: faster time', rx, 560, '500 34px Inter, sans-serif', P.gold, localT, morphTimeAt + 2.4, 0.7, timeP * alpha, undefined, 'left');
    drawWordReveal(ctx, 'Bottom of mug: slower time', rx, 622, '500 34px Inter, sans-serif', P.ember, localT, morphTimeAt + 3.0, 0.7, timeP * alpha, undefined, 'left');
    ctx.restore();
  }

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 9. HARVARD TOWER GAMMA: 22.5 m Jefferson Tower (Pound-Rebka 1959) */
function drawHarvardTowerGamma(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  drawAmbientPool(ctx, 640, 560, 580, P.goldGlow, 0.12 * alpha);
  drawDustField(ctx, globalT, 0.52 * alpha, 0);

  const tx = 640, topY = 230, botY = 860, tw = 175;
  // Architectural minimalist tower cross-section
  glowStroke(ctx, () => {
    ctx.rect(tx - tw * 0.5, topY, tw, botY - topY);
    ctx.moveTo(tx - tw * 0.65, botY); ctx.lineTo(tx + tw * 0.65, botY);
  }, P.platinum, P.platGlow, 1.8, 8, 0.24);

  // Height bracket (22.5 m)
  const bx = tx - tw * 0.5 - 64;
  glowStroke(ctx, () => {
    ctx.moveTo(bx - 12, topY); ctx.lineTo(bx + 12, topY);
    ctx.moveTo(bx, topY); ctx.lineTo(bx, botY);
    ctx.moveTo(bx - 12, botY); ctx.lineTo(bx + 12, botY);
  }, P.gold, P.goldGlow, 1.6, 7, 0.24);
  ctx.font = '600 34px Inter, sans-serif';
  ctx.fillStyle = P.goldHot; ctx.textAlign = 'right'; ctx.textBaseline = 'middle';
  ctx.fillText('22.5 m', bx - 22, (topY + botY) * 0.5);

  // Downward gamma-ray beam whose oscillation frequency visibly compresses as it reaches slower time at the bottom!
  const beamProg = clamp01((localT % 4.6) / 3.4);
  const beamEnd = topY + 28 + (botY - topY - 56) * beamProg;
  glowStroke(ctx, () => {
    for (let y = topY + 28; y <= beamEnd; y += 3) {
      const frac = (y - topY) / (botY - topY);
      const phase = (y - topY) * (0.08 + frac * 0.07) - globalT * 9.5;
      const x = tx + Math.sin(phase) * 32;
      if (y === topY + 28) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
  }, P.goldHot, P.goldGlow, 2.4, 12, 0.42);

  // Source & detector nodes
  ctx.fillStyle = P.goldHot; ctx.beginPath(); ctx.arc(tx, topY + 22, 10, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = P.ember; ctx.beginPath(); ctx.arc(tx, botY - 22, 10, 0, Math.PI * 2); ctx.fill();

  const rx = 1040;
  drawWordReveal(ctx, 'Harvard Jefferson Tower (1959)', rx, 315, '500 32px Inter, sans-serif', P.muted, localT, 0.3, 0.7, alpha, undefined, 'left');
  drawWordReveal(ctx, 'Pound & Rebka Experiment', rx, 368, '700 46px Inter, sans-serif', P.ivory, localT, 0.6, 0.8, alpha, P.platGlow, 'left');
  drawWordReveal(ctx, 'Gamma rays fired downward', rx, 510, '500 34px Inter, sans-serif', P.gold, localT, 2.4, 0.8, alpha, P.goldGlow, 'left');
  drawWordReveal(ctx, 'Frequency shifted at the floor.', rx, 566, '600 40px Inter, sans-serif', P.goldHot, localT, 3.1, 0.9, alpha, P.goldGlow, 'left');
  drawWordReveal(ctx, 'Bent time measured inside 1 building.', rx, 700, '600 38px Inter, sans-serif', P.ember, localT, 5.5, 0.9, alpha, P.emberGlow, 'left');

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 10. LIGO GRAVITATIONAL WAVES: Binary Inspiral -> 4 km Laser Arm Stretch (1/1000 Proton) */
function drawLigoGravitationalWaves(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const mode = String(scene.params?.mode ?? 'black_holes');
  drawAmbientPool(ctx, 560, 560, 620, P.goldGlow, 0.12 * alpha);
  drawDustField(ctx, globalT, 0.58 * alpha, 0);

  if (mode === 'black_holes' || mode === 'neutron_race') {
    const cx = 610, cy = 545;
    // Expanding spacetime quadrupole ripples
    for (let k = 0; k < 6; k++) {
      const phase = (globalT * 0.48 + k / 6) % 1;
      const rx = 95 + phase * 420;
      const ry = rx * (0.86 + 0.14 * Math.sin(globalT * 4.5 + k));
      ctx.strokeStyle = `rgba(245, 189, 79, ${((1 - phase) * 0.36 * alpha).toFixed(3)})`;
      ctx.lineWidth = 2.0;
      ctx.beginPath(); ctx.ellipse(cx, cy, rx, ry, globalT * 0.7, 0, Math.PI * 2); ctx.stroke();
    }

    // Two spiraling compact objects tightening toward merger
    const inspiral = clamp01(localT / Math.max(8, (scene.endSec - scene.startSec) * 0.72));
    const sep = 155 * (1 - inspiral * 0.72);
    const omega = 1.8 + inspiral * 4.5;
    const ang = globalT * omega;
    const b1x = cx + Math.cos(ang) * sep;
    const b1y = cy + Math.sin(ang) * sep * 0.62;
    const b2x = cx - Math.cos(ang) * sep;
    const b2y = cy - Math.sin(ang) * sep * 0.62;

    const r1 = mode === 'neutron_race' ? 24 : 38;
    const r2 = mode === 'neutron_race' ? 22 : 31;
    const col1 = mode === 'neutron_race' ? P.warmWhite : '#060505';
    const rim1 = mode === 'neutron_race' ? P.goldHot : P.gold;

    ctx.fillStyle = col1; ctx.beginPath(); ctx.arc(b1x, b1y, r1, 0, Math.PI * 2); ctx.fill();
    glowStroke(ctx, () => { ctx.arc(b1x, b1y, r1, 0, Math.PI * 2); }, rim1, P.goldGlow, 2.6, 14, 0.45);
    ctx.fillStyle = col1; ctx.beginPath(); ctx.arc(b2x, b2y, r2, 0, Math.PI * 2); ctx.fill();
    glowStroke(ctx, () => { ctx.arc(b2x, b2y, r2, 0, Math.PI * 2); }, rim1, P.goldGlow, 2.4, 12, 0.42);

    const rx = 1110;
    if (mode === 'neutron_race') {
      drawWordReveal(ctx, 'August 17, 2017 (130M ly away)', rx, 320, '500 32px Inter, sans-serif', P.muted, localT, 0.3, 0.7, alpha, undefined, 'left');
      drawWordReveal(ctx, 'Two neutron stars collided.', rx, 376, '700 44px Inter, sans-serif', P.ivory, localT, 0.6, 0.8, alpha, P.platGlow, 'left');
      drawWordReveal(ctx, 'Gravity wave vs gamma flash', rx, 515, '500 32px Inter, sans-serif', P.muted, localT, 3.0, 0.7, alpha, undefined, 'left');
      drawWordReveal(ctx, 'Arrived 1.7 seconds apart.', rx, 572, '700 46px Inter, sans-serif', P.goldHot, localT, 3.4, 0.9, alpha, P.goldGlow, 'left');
      drawWordReveal(ctx, 'Gravity speed = Speed of light', rx, 710, '700 42px Inter, sans-serif', P.ember, localT, 6.2, 0.9, alpha, P.emberGlow, 'left');
    } else {
      drawWordReveal(ctx, 'September 14, 2015', rx, 320, '500 32px Inter, sans-serif', P.muted, localT, 0.3, 0.7, alpha, undefined, 'left');
      drawWordReveal(ctx, '36 Suns + 29 Suns collided', rx, 376, '700 44px Inter, sans-serif', P.ivory, localT, 0.7, 0.8, alpha, P.platGlow, 'left');
      drawWordReveal(ctx, '1.3 billion light-years away', rx, 515, '500 32px Inter, sans-serif', P.muted, localT, 3.2, 0.7, alpha, undefined, 'left');
      drawWordReveal(ctx, '3 Suns turned into pure ripples.', rx, 572, '700 44px Inter, sans-serif', P.goldHot, localT, 3.6, 0.9, alpha, P.goldGlow, 'left');
      drawWordReveal(ctx, 'Just spacetime, shaking.', rx, 710, '600 40px Inter, sans-serif', P.ember, localT, 6.4, 0.8, alpha, P.emberGlow, 'left');
    }
  } else {
    // Animated LIGO 4 km Laser Interferometer (Blind-Verified 4.88/5)
    const ox = 395, oy = 775, armLen = 450;
    const osc = Math.sin(globalT * 5.2);
    const stretchX = osc * 16;
    const compY = -osc * 14;

    for (let i = 1; i <= 5; i++) {
      const rad = 160 + i * 115 + ((globalT * 60) % 115);
      ctx.strokeStyle = `rgba(245, 189, 79, ${(0.18 - i * 0.025).toFixed(3)})`;
      ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.arc(1050, 195, rad, Math.PI * 0.52, Math.PI * 1.05); ctx.stroke();
    }

    ctx.strokeStyle = 'rgba(232, 223, 209, 0.24)'; ctx.lineWidth = 1.6;
    ctx.strokeRect(ox - 22, oy - armLen - compY, 44, armLen + compY);
    ctx.strokeRect(ox, oy - 22, armLen + stretchX, 44);

    glowStroke(ctx, () => {
      ctx.moveTo(ox - 92, oy); ctx.lineTo(ox + armLen + stretchX - 10, oy);
      ctx.moveTo(ox, oy + 115); ctx.lineTo(ox, oy - armLen - compY + 10);
    }, '#FFF2C6', P.goldGlow, 2.3, 11, 0.34);

    glowStroke(ctx, () => { ctx.moveTo(ox - 22, oy + 22); ctx.lineTo(ox + 22, oy - 22); }, P.ivory, P.platGlow, 2.4, 8, 0.28);
    glowStroke(ctx, () => {
      ctx.moveTo(ox - 28, oy - armLen - compY); ctx.lineTo(ox + 28, oy - armLen - compY);
      ctx.moveTo(ox + armLen + stretchX, oy - 28); ctx.lineTo(ox + armLen + stretchX, oy + 28);
    }, P.gold, P.goldGlow, 3.0, 10, 0.36);

    ctx.font = '600 32px Inter, sans-serif'; ctx.fillStyle = P.goldHot; ctx.textAlign = 'center';
    ctx.fillText('4.0 km laser arm', ox + armLen * 0.52, oy + 62);
    ctx.save(); ctx.translate(ox - 58, oy - armLen * 0.5); ctx.rotate(-Math.PI / 2);
    ctx.fillStyle = P.ember; ctx.fillText('4.0 km arm', 0, 0); ctx.restore();

    const rx = 1095;
    drawWordReveal(ctx, 'LIGO Detectors (WA & LA)', rx, 315, '500 32px Inter, sans-serif', P.muted, localT, 0.3, 0.7, alpha, undefined, 'left');
    drawWordReveal(ctx, '4 km arms stretched by', rx, 372, '600 42px Inter, sans-serif', P.ivory, localT, 0.6, 0.8, alpha, P.platGlow, 'left');
    drawWordReveal(ctx, '1 / 1,000 of a proton.', rx, 444, '700 50px Inter, sans-serif', P.goldHot, localT, 2.2, 0.9, alpha, P.goldGlow, 'left');
    drawWordReveal(ctx, '2017 Nobel Prize in Physics', rx, 595, '600 38px Inter, sans-serif', P.ember, localT, 5.0, 0.8, alpha, P.emberGlow, 'left');
  }

  drawBeatCallouts(ctx, scene.callouts, localT, alpha);
}

/** 11. QUANTUM PLANCK & GRAVITON: Smooth Spacetime -> 10^-35 m Quantum Foam + Spin-2 Graviton + Outro Bridge */
function drawQuantumPlanckGraviton(ctx: CanvasRenderingContext2D, scene: TimelineScene, localT: number, globalT: number, alpha: number) {
  const mode = String(scene.params?.mode ?? 'planck');
  drawAmbientPool(ctx, 640, 540, 650, mode === 'cliffhanger' ? P.emberGlow : P.goldGlow, 0.13 * alpha);
  drawDustField(ctx, globalT, 0.65 * alpha, 0);

  if (mode === 'planck') {
    const cx = 610, cy = 545;
    const zoomP = smoothstep(0.6, 6.0, localT);
    // Smooth spacetime grid breaking into jittery quantum foam chunks at Planck scale
    const gridN = 8;
    for (let ix = -gridN; ix <= gridN; ix++) {
      for (let iy = -5; iy <= 5; iy++) {
        const bx = cx + ix * 52;
        const by = cy + iy * 52;
        const jitter = zoomP * 18;
        const jx = Math.sin(globalT * 8.5 + ix * 3.1 + iy * 1.7) * jitter;
        const jy = Math.cos(globalT * 7.9 + iy * 2.9 - ix * 1.3) * jitter;
        const r = 2.6 + zoomP * 3.5;
        ctx.fillStyle = (ix + iy) % 2 === 0 ? `rgba(245, 189, 79, ${(0.58 * alpha).toFixed(2)})` : `rgba(228, 102, 88, ${(0.45 * alpha).toFixed(2)})`;
        ctx.beginPath(); ctx.arc(bx + jx, by + jy, r, 0, Math.PI * 2); ctx.fill();
      }
    }

    const rx = 1120;
    drawWordReveal(ctx, 'Planck Scale Limit', rx, 315, '500 32px Inter, sans-serif', P.muted, localT, 0.3, 0.6, alpha, undefined, 'left');
    drawWordReveal(ctx, '10^-35 meters', rx, 378, '700 58px Inter, sans-serif', P.goldHot, localT, 0.6, 0.8, alpha, P.goldGlow, 'left');
    drawWordReveal(ctx, 'Smooth spacetime collides', rx, 515, '600 40px Inter, sans-serif', P.ivory, localT, 2.8, 0.8, alpha, P.platGlow, 'left');
    drawWordReveal(ctx, 'with jittery quantum chunks.', rx, 574, '600 40px Inter, sans-serif', P.ember, localT, 3.5, 0.9, alpha, P.emberGlow, 'left');
    drawWordReveal(ctx, 'No unified theory yet.', rx, 705, '600 38px Inter, sans-serif', P.muted, localT, 6.2, 0.8, alpha, undefined, 'left');
  } else if (mode === 'graviton') {
    const cx = 610, cy = 545;
    // Spin-2 Graviton shimmering double-quadrupole harmonic orbitals
    for (let k = 0; k < 3; k++) {
      const ang = globalT * (1.2 + k * 0.35) + (k * Math.PI) / 3;
      glowStroke(ctx, () => { ctx.ellipse(cx, cy, 195, 72, ang, 0, Math.PI * 2); }, k === 0 ? P.goldHot : P.platinum, k === 0 ? P.goldGlow : P.platGlow, 2.0, 10, 0.30);
    }
    ctx.fillStyle = P.goldHot;
    ctx.beginPath(); ctx.arc(cx, cy, 22 + Math.sin(globalT * 5) * 3, 0, Math.PI * 2); ctx.fill();

    const rx = 1120;
    drawWordReveal(ctx, 'The Candidate Particle', rx, 310, '500 32px Inter, sans-serif', P.muted, localT, 0.3, 0.6, alpha, undefined, 'left');
    drawWordReveal(ctx, 'The Graviton', rx, 374, '700 56px Inter, sans-serif', P.goldHot, localT, 0.6, 0.8, alpha, P.goldGlow, 'left');
    drawWordReveal(ctx, 'Zero mass · Spin 2', rx, 460, '500 36px Inter, sans-serif', P.ivory, localT, 1.8, 0.7, alpha, P.platGlow, 'left');
    drawWordReveal(ctx, '10^36x weaker than light', rx, 580, '700 42px Inter, sans-serif', P.ember, localT, 4.0, 0.9, alpha, P.emberGlow, 'left');
    drawWordReveal(ctx, '0 gravitons ever detected.', rx, 665, '600 38px Inter, sans-serif', P.muted, localT, 6.5, 0.8, alpha, undefined, 'left');
  } else {
    // Outro Next-Episode Cliffhanger: Time Arrow Only Flowing Forward (Binge Bridge!)
    drawCinemaClock(ctx, 960, 470, 165, -Math.PI * 0.5 + localT * 1.65, P.gold, P.goldGlow, globalT, 1.25, alpha);
    // Forward-only directional golden arrow sweeping below clock
    const aProg = smoothstep(0.8, 2.4, localT);
    const x0 = 640, x1 = 640 + 640 * aProg, ay = 708;
    if (aProg > 0.02) {
      glowStroke(ctx, () => {
        ctx.moveTo(x0, ay); ctx.lineTo(x1, ay);
        if (aProg > 0.85) {
          ctx.moveTo(x1 - 22, ay - 16); ctx.lineTo(x1, ay); ctx.lineTo(x1 - 22, ay + 16);
        }
      }, P.goldHot, P.goldGlow, 3.0, 14, 0.45);
    }
    drawWordReveal(ctx, 'Why does time only flow one way?', 960, 822, '700 56px Inter, sans-serif', P.warmWhite, localT, 0.6, 1.4, alpha, P.platGlow);
    drawWordReveal(ctx, 'Next episode: The Arrow of Time', 960, 906, '600 40px Inter, sans-serif', P.goldHot, localT, 4.2, 1.1, alpha, P.goldGlow);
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
  const alpha = sceneAlphaEnvelope(localT, dur, 0.36, 0.36);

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
