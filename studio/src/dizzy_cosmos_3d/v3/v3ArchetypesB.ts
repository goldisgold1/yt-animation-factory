import {
  accentHex,
  accentHot,
  accentRgb,
  clamp01,
  drawEditorialNavyBackdrop,
  drawEditorialYearStamp,
  drawHolographicEarth,
  drawLivePhaseClock,
  drawMicroLabel,
  drawNeonIcon,
  drawPunchyHeader,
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
import { drawPhotorealPlanet, getMoatAssetsSync } from './nasaPlanets';
import { BeatSpec } from './v3ArchetypesA';

// ============================================================================
// ARCHETYPE 7: WIREFRAME LAB CUTAWAY (Loop 2: full architectural shaft, bright snap spark, velocity streaks!)
// ============================================================================
export function renderWireframeLabCutaway(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number,
  stars: StarPoint[] = []
): void {
  const mode: string = beat.params.mode || 'elevator_snap';
  if (mode === 'apollo_moon_drop') {
    drawEditorialNavyBackdrop(ctx, stars, tSec);
  }
  const reveal = easeOutCubic(win(lt, 0.06, 0.4));

  ctx.save();
  ctx.globalAlpha = reveal;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';

  if (mode === 'elevator_snap' || mode === 'rocket_accel') {
    const isRocket = mode === 'rocket_accel';
    const snapT = beat.params.snapAt ?? 1.8;
    const snapped = !isRocket && lt >= snapT;
    const rushProg = isRocket
      ? easeInOutCubic(win(lt, 0.6, dur * 0.72))
      : easeInOutCubic(win(lt, snapT, dur - snapT));

    // Clean minimalist wireframe elevator cabin & airy guide rails (upscaled for mobile clarity!)
    const boxW = 438;
    const boxH = 466;
    const cx = 960;
    const boxY = isRocket ? 560 - rushProg * 90 : 536 + Math.sin(tSec * 2.5) * 3.5;

    // Airy floating guide rails directly on pure #000000 space
    const shaftW = 604;
    const shaftL = cx - shaftW / 2;
    const shaftR = cx + shaftW / 2;
    const railTop = 186;
    const railBot = 846;

    for (const rx of [shaftL, shaftR]) {
      const railG = ctx.createLinearGradient(rx, railTop, rx, railBot);
      railG.addColorStop(0, 'rgba(54, 245, 196, 0.0)');
      railG.addColorStop(0.15, 'rgba(54, 245, 196, 0.42)');
      railG.addColorStop(0.85, 'rgba(54, 245, 196, 0.42)');
      railG.addColorStop(1, 'rgba(54, 245, 196, 0.0)');
      ctx.strokeStyle = railG;
      ctx.lineWidth = 1.55;
      ctx.beginPath();
      ctx.moveTo(rx, railTop);
      ctx.lineTo(rx, railBot);
      ctx.stroke();

      // Delicate rushing floor marker ticks along rails
      for (let tick = 0; tick < 8; tick++) {
        const speed = isRocket ? 240 : snapped ? 280 : 30;
        const dir = isRocket ? 1 : -1;
        const ty = railTop + 26 + (((tick * 76 + lt * speed * dir) % 590) + 590) % 590;
        const edgeFade = Math.min(1, (ty - railTop) / 70) * Math.min(1, (railBot - ty) / 70);
        ctx.strokeStyle = `rgba(54, 245, 196, ${(0.55 * edgeFade).toFixed(3)})`;
        ctx.lineWidth = 1.35;
        ctx.beginPath();
        ctx.moveTo(rx - 9, ty);
        ctx.lineTo(rx + 9, ty);
        ctx.stroke();
      }
    }

    // Sparse delicate upward velocity hairlines outside rails
    const rand = seededRand(64219);
    for (let s = 0; s < 12; s++) {
      const side = s % 2 === 0 ? -1 : 1;
      const sx = cx + side * (312 + rand() * 190);
      const sy = 220 + (((rand() * 620 + lt * (snapped || isRocket ? 380 : 65) * (isRocket ? 1 : -1)) % 600) + 600) % 600;
      const len = 26 + rand() * 36;
      ctx.strokeStyle = s % 3 === 0 ? 'rgba(255, 212, 102, 0.28)' : 'rgba(54, 245, 196, 0.24)';
      ctx.lineWidth = 1.1;
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.lineTo(sx, sy + len);
      ctx.stroke();
    }

    // Pure transparent wireframe 3D cabin (no heavy tinted interior rectangle!)
    ctx.shadowColor = `rgba(${V3_COLORS.mintRgb}, 0.55)`;
    ctx.shadowBlur = 8;
    ctx.strokeStyle = V3_COLORS.mintHot;
    ctx.lineWidth = 2.0;
    ctx.strokeRect(cx - boxW / 2, boxY - boxH / 2, boxW, boxH);
    ctx.shadowBlur = 0;

    // Inner back wall perspective depth lines
    const inW = boxW * 0.72;
    const inH = boxH * 0.72;
    ctx.strokeStyle = 'rgba(54, 245, 196, 0.30)';
    ctx.lineWidth = 1.05;
    ctx.strokeRect(cx - inW / 2, boxY - inH / 2, inW, inH);
    for (const [sx, sy] of [
      [-1, -1],
      [1, -1],
      [1, 1],
      [-1, 1],
    ]) {
      ctx.beginPath();
      ctx.moveTo(cx + (sx * boxW) / 2, boxY + (sy * boxH) / 2);
      ctx.lineTo(cx + (sx * inW) / 2, boxY + (sy * inH) / 2);
      ctx.stroke();
    }

    // Subtle deep-navy volumetric depth aura + moving vertical shaft elevation ticks (eliminates static void!)
    const shaftGlow = ctx.createRadialGradient(cx, boxY, 40, cx, boxY, 540);
    shaftGlow.addColorStop(0, 'rgba(18, 52, 96, 0.28)');
    shaftGlow.addColorStop(0.65, 'rgba(6, 20, 44, 0.14)');
    shaftGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = shaftGlow;
    ctx.fillRect(0, 0, 1920, 1080);

    const tickScroll = (tSec * (snapped ? 260 : 52)) % 90;
    ctx.strokeStyle = 'rgba(140, 195, 255, 0.22)';
    ctx.lineWidth = 1.4;
    for (let ty = 130 + tickScroll; ty < 960; ty += 90) {
      ctx.beginPath();
      ctx.moveTo(cx - boxW / 2 - 48, ty);
      ctx.lineTo(cx - boxW / 2 - 22, ty);
      ctx.moveTo(cx + boxW / 2 + 22, ty);
      ctx.lineTo(cx + boxW / 2 + 48, ty);
      ctx.stroke();
    }

    if (!isRocket) {
      // Hairline steel cable + Carter soft concentric radial glow at break point (ZERO harsh starburst!)
      const breakY = boxY - boxH / 2 - 46;
      if (!snapped) {
        ctx.strokeStyle = V3_COLORS.goldHot;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(cx, railTop);
        ctx.lineTo(cx, boxY - boxH / 2);
        ctx.stroke();
      } else {
        const sp = easeOutCubic(win(lt, snapT, 0.55));
        ctx.strokeStyle = V3_COLORS.gold;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(cx, railTop);
        ctx.lineTo(cx - 10 * sp, breakY - 18);
        ctx.moveTo(cx, boxY - boxH / 2);
        ctx.lineTo(cx + 10 * sp, breakY + 18);
        ctx.stroke();

        // Soft concentric radial amber-coral optical glow + subtle pulsing ring
        const sparkG = ctx.createRadialGradient(cx, breakY, 1, cx, breakY, 44);
        sparkG.addColorStop(0, '#FFFFFF');
        sparkG.addColorStop(0.28, 'rgba(255, 224, 130, 0.72)');
        sparkG.addColorStop(0.62, 'rgba(255, 106, 125, 0.22)');
        sparkG.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = sparkG;
        ctx.beginPath();
        ctx.arc(cx, breakY, 44, 0, Math.PI * 2);
        ctx.fill();

        ctx.strokeStyle = `rgba(${V3_COLORS.coralRgb}, ${(0.62 * sp).toFixed(3)})`;
        ctx.lineWidth = 1.25;
        ctx.beginPath();
        ctx.arc(cx, breakY, 18 + Math.sin(tSec * 4) * 3, 0, Math.PI * 2);
        ctx.stroke();

        // Whisper-thin hairline leader line from "Cable snapped" to break point!
        ctx.strokeStyle = `rgba(${V3_COLORS.coralRgb}, ${(0.58 * sp).toFixed(3)})`;
        ctx.lineWidth = 1.2;
        ctx.setLineDash([4, 5]);
        ctx.beginPath();
        ctx.moveTo(cx + 28, breakY);
        ctx.lineTo(cx + 318, breakY);
        ctx.stroke();
        ctx.setLineDash([]);
        ctx.fillStyle = '#FFFFFF';
        ctx.beginPath();
        ctx.arc(cx + 28, breakY, 3.0, 0, Math.PI * 2);
        ctx.fill();

        drawMicroLabel(ctx, 'Cable snapped', cx + 356, breakY, 'coral', sp, 29, 'left', 600);
        drawMicroLabel(ctx, '0.0 g weightless', cx - 356, boxY - 24, 'mint', sp, 28, 'right', 600);
      }

      const snapElapsed = snapped ? Math.max(0, lt - snapT) : 0;
      const tumbleP = easeInOutCubic(Math.min(1, snapElapsed / 4.2));
      const mugY = boxY + 26 - tumbleP * 74 + Math.sin(snapElapsed * 2.6) * 14;
      const phoneY = boxY - 22 + tumbleP * 58 - Math.cos(snapElapsed * 2.2) * 14;
      const mugX = cx - 96 + tumbleP * 28;
      const phoneX = cx + 98 - tumbleP * 24;
      const mugRot = snapped ? 0.14 + snapElapsed * 0.24 : 0;
      const phoneRot = snapped ? -0.12 - snapElapsed * 0.22 : 0;
      drawNeonIcon(ctx, 'mug', mugX, mugY, 1.38, 'gold', tSec, 1.0, mugRot);
      drawNeonIcon(ctx, 'phone', phoneX, phoneY, 1.22, 'violet', tSec, 1.0, phoneRot);

      // Crisp upward coral acceleration vectors + animated rising floor wave!
      if (beat.params.floorPush || snapped) {
        const arrA = easeOutCubic(win(lt, snapped ? snapT + 0.2 : 0.3, 0.45));
        const floorY = boxY + boxH / 2;
        const pulseUp = (tSec * 48) % 30;
        ctx.shadowColor = `rgba(${V3_COLORS.coralRgb}, 0.88)`;
        ctx.shadowBlur = 11;
        ctx.strokeStyle = V3_COLORS.coralHot;
        ctx.lineWidth = 3.2;
        ctx.beginPath();
        ctx.moveTo(cx - boxW / 2, floorY);
        ctx.lineTo(cx + boxW / 2, floorY);
        ctx.stroke();
        ctx.shadowBlur = 0;

        for (const ox of [-132, -44, 44, 132]) {
          ctx.strokeStyle = `rgba(${V3_COLORS.coralRgb}, ${(0.96 * arrA).toFixed(3)})`;
          ctx.lineWidth = 3.0;
          const ayTop = floorY + 28 - pulseUp * 0.55;
          const ayBot = floorY + 96 - pulseUp * 0.55;
          ctx.beginPath();
          ctx.moveTo(cx + ox, ayBot);
          ctx.lineTo(cx + ox, ayTop);
          ctx.moveTo(cx + ox - 12, ayTop + 14);
          ctx.lineTo(cx + ox, ayTop);
          ctx.lineTo(cx + ox + 12, ayTop + 14);
          ctx.stroke();
        }
        drawMicroLabel(ctx, beat.params.floorLabel || 'Floor accelerates up at 9.8 m/s²', cx, floorY + 134, 'coral', arrA, 29, 'center', 600);
      }
    } else {
      const fl = 54 + Math.sin(tSec * 28) * 16;
      for (const ox of [-110, 0, 110]) {
        const g = ctx.createLinearGradient(cx + ox, boxY + boxH / 2, cx + ox, boxY + boxH / 2 + fl + 55);
        g.addColorStop(0, '#FFFFFF');
        g.addColorStop(0.45, V3_COLORS.gold);
        g.addColorStop(1, 'rgba(255, 106, 125, 0)');
        ctx.strokeStyle = g;
        ctx.lineWidth = 5.0;
        ctx.beginPath();
        ctx.moveTo(cx + ox, boxY + boxH / 2 + 4);
        ctx.lineTo(cx + ox, boxY + boxH / 2 + fl + 40);
        ctx.stroke();
      }
      const dropP = easeInOutCubic(win(lt, 1.8, 2.2));
      drawNeonIcon(ctx, 'mug', cx, boxY - 105 + dropP * 270, 1.3, 'gold', tSec, 1.0, 0.08);
      drawMicroLabel(ctx, '9.8 m/s² thrust', cx + 385, boxY + 130, 'gold', 0.98, 30, 'left', 600);
    }
  } else if (mode === 'apollo_moon_drop') {
    // LAYER 3 MOAT UPGRADE: REAL 1971 NASA PUBLIC-DOMAIN APOLLO 15 FOOTAGE + PHOTOREAL 3D NASA MOON + LIVE VACUUM SYNC!
    drawEditorialYearStamp(ctx, '1971', 152, 86, reveal);
    const apolloImg = getMoatAssetsSync()?.apolloStill;

    // Left: Documentary Archival NASA Frame (cropped 5% inward to remove 1971 VHS edge noise!)
    const fx = 136;
    const fy = 205;
    const fw = 840;
    const fh = 580;

    ctx.save();
    ctx.shadowColor = 'rgba(0, 0, 0, 0.72)';
    ctx.shadowBlur = 32;
    ctx.fillStyle = '#050912';
    ctx.fillRect(fx, fy, fw, fh);
    ctx.shadowBlur = 0;

    if (apolloImg) {
      const sx = apolloImg.width * 0.05;
      const sy = apolloImg.height * 0.04;
      const sw = apolloImg.width * 0.9;
      const sh = apolloImg.height * 0.91;
      ctx.drawImage(apolloImg, sx, sy, sw, sh, fx, fy, fw, fh);
    }

    // Crisp optical archival frame border + documentary source caption below
    ctx.strokeStyle = 'rgba(225, 238, 255, 0.45)';
    ctx.lineWidth = 2.0;
    ctx.strokeRect(fx, fy, fw, fh);
    ctx.restore();

    drawMicroLabel(
      ctx,
      'NASA Archive  ·  Apollo 15 Commander David Scott (Hadley Rille, Moon)',
      fx + fw * 0.5,
      fy + fh + 40,
      'white',
      0.95,
      26,
      'center',
      500
    );

    // Right: Photoreal 3D NASA Moon badge (cleanly top-right with >= 125px air gap from labels!) + synchronized vacuum drop test
    const colHammerX = 1215;
    const colFeatherX = 1505;
    const rightCx = (colHammerX + colFeatherX) * 0.5;
    drawPhotorealPlanet(ctx, {
      planet: 'moon',
      cx: 1768,
      cy: 156,
      radius: 56,
      lonDeg: -18 + tSec * 7,
      latTiltDeg: 8,
    });

    const dropProg = Math.pow(win(lt, 0.8, Math.max(2.2, dur * 0.48)), 1.85);
    const startY = 330;
    const groundY = 785;
    const curY = startY + (groundY - startY - 46) * dropProg;

    // Crisp faint vertical drop-trace guides behind hammer & feather for instant visual velocity tracking!
    ctx.save();
    ctx.strokeStyle = 'rgba(235, 244, 255, 0.24)';
    ctx.lineWidth = 1.4;
    ctx.setLineDash([5, 7]);
    for (const gx of [colHammerX, colFeatherX]) {
      ctx.beginPath();
      ctx.moveTo(gx, startY - 10);
      ctx.lineTo(gx, groundY - 8);
      ctx.stroke();
    }
    ctx.setLineDash([]);
    ctx.restore();

    ctx.strokeStyle = V3_COLORS.whiteSoft;
    ctx.lineWidth = 2.2;
    ctx.beginPath();
    ctx.moveTo(1085, groundY);
    ctx.quadraticCurveTo(rightCx, groundY - 18, 1745, groundY);
    ctx.stroke();
    drawMicroLabel(ctx, 'Lunar vacuum (0.0 air drag)', rightCx, groundY + 44, 'mint', 0.96, 28, 'center', 600);

    ctx.strokeStyle = 'rgba(54, 245, 196, 0.58)';
    ctx.lineWidth = 1.6;
    ctx.setLineDash([6, 6]);
    ctx.beginPath();
    ctx.moveTo(colHammerX - 55, curY);
    ctx.lineTo(colFeatherX + 55, curY);
    ctx.stroke();
    ctx.setLineDash([]);

    drawNeonIcon(ctx, 'hammer', colHammerX, curY, 1.38, 'gold', tSec, 1.0, 0.08);
    drawMicroLabel(ctx, '1.32 kg hammer', colHammerX, startY - 56, 'gold', 1.0, 29, 'center', 600);

    drawNeonIcon(ctx, 'feather', colFeatherX, curY, 1.38, 'mint', tSec, 1.0, -0.1);
    drawMicroLabel(ctx, '30 g feather', colFeatherX, startY - 56, 'mint', 1.0, 29, 'center', 600);

    if (dropProg >= 0.96) {
      const imp = easeOutCubic(win(lt, 0.8 + Math.max(2.2, dur * 0.48) - 0.1, 0.55));
      for (const ix of [colHammerX, colFeatherX]) {
        ctx.strokeStyle = `rgba(${V3_COLORS.goldRgb}, ${(1 - imp * 0.45).toFixed(3)})`;
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        ctx.ellipse(ix, groundY - 4, 26 + imp * 62, 9 + imp * 16, 0, 0, Math.PI * 2);
        ctx.stroke();
      }
      drawMicroLabel(ctx, 'Exact same instant', rightCx, 540, 'gold', imp, 32, 'center', 600);
    }
  } else if (mode === 'harvard_tower') {
    const towerX = 720;
    const topY = 220;
    const botY = 850;
    ctx.strokeStyle = V3_COLORS.mint;
    ctx.lineWidth = 2.2;
    ctx.strokeRect(towerX - 88, topY, 176, botY - topY);
    ctx.strokeStyle = 'rgba(54, 245, 196, 0.28)';
    ctx.lineWidth = 1.2;
    for (let y = topY + 62; y < botY; y += 62) {
      ctx.beginPath();
      ctx.moveTo(towerX - 88, y);
      ctx.lineTo(towerX + 88, y);
      ctx.stroke();
    }

    ctx.strokeStyle = V3_COLORS.gold;
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.moveTo(towerX - 140, topY);
    ctx.lineTo(towerX - 140, botY);
    ctx.moveTo(towerX - 154, topY);
    ctx.lineTo(towerX - 126, topY);
    ctx.moveTo(towerX - 154, botY);
    ctx.lineTo(towerX - 126, botY);
    ctx.stroke();
    drawMicroLabel(ctx, '22.5 m', towerX - 168, (topY + botY) * 0.5, 'gold', 1.0, 30, 'right', 600);

    const beamProg = easeOutCubic(win(lt, 0.4, 1.4));
    const endY = topY + (botY - topY) * beamProg;
    ctx.shadowColor = `rgba(${V3_COLORS.violetRgb}, 0.8)`;
    ctx.shadowBlur = 9;
    ctx.strokeStyle = V3_COLORS.violetHot;
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    for (let y = topY + 20; y <= endY - 15; y += 3) {
      const f = (y - topY) / (botY - topY);
      const x = towerX + Math.sin(y * (0.09 + f * 0.07) - tSec * 14) * 32;
      if (y === topY + 20) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.shadowBlur = 0;

    drawLivePhaseClock(ctx, 1170, 340, 58, tSec * 0.95, 1.0, 1.0, 0, 'mint');
    drawMicroLabel(ctx, 'Top: faster time', 1265, 340, 'mint', 1.0, 28, 'left', 600);
    drawLivePhaseClock(ctx, 1170, 730, 58, tSec * 0.42, 1.0, 1.0, 0.25, 'coral');
    drawMicroLabel(ctx, 'Bottom: slower time', 1265, 730, 'coral', 1.0, 28, 'left', 600);
    drawMicroLabel(ctx, 'Gamma frequency shift detected', 1265, 535, 'gold', easeOutCubic(win(lt, 1.8, 0.5)), 27, 'left', 600);
  } else if (mode === 'ligo_arms') {
    const origX = 480;
    const origY = 810;
    const stretch = Math.sin(tSec * 5.2) * 36;
    const armXLen = 700 + stretch;
    const armYLen = 530 - stretch * 0.8;

    for (let w = 0; w < 8; w++) {
      const shift = ((w * 230 + tSec * 150) % 1840) - 200;
      ctx.strokeStyle = `rgba(${V3_COLORS.violetRgb}, 0.26)`;
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.moveTo(shift, 160);
      ctx.lineTo(shift + 420, 940);
      ctx.stroke();
    }

    ctx.strokeStyle = 'rgba(220, 236, 250, 0.38)';
    ctx.lineWidth = 24;
    ctx.beginPath();
    ctx.moveTo(origX, origY - armYLen);
    ctx.lineTo(origX, origY);
    ctx.lineTo(origX + armXLen, origY);
    ctx.stroke();

    ctx.shadowColor = `rgba(${V3_COLORS.mintRgb}, 0.85)`;
    ctx.shadowBlur = 10;
    ctx.strokeStyle = V3_COLORS.mintHot;
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.moveTo(origX, origY);
    ctx.lineTo(origX + armXLen, origY);
    ctx.stroke();

    ctx.shadowColor = `rgba(${V3_COLORS.coralRgb}, 0.85)`;
    ctx.strokeStyle = V3_COLORS.coralHot;
    ctx.beginPath();
    ctx.moveTo(origX, origY);
    ctx.lineTo(origX, origY - armYLen);
    ctx.stroke();
    ctx.shadowBlur = 0;

    for (const [mx, my] of [
      [origX, origY],
      [origX + armXLen, origY],
      [origX, origY - armYLen],
    ]) {
      ctx.fillStyle = '#FFFFFF';
      ctx.beginPath();
      ctx.arc(mx, my, 9, 0, Math.PI * 2);
      ctx.fill();
    }

    drawMicroLabel(ctx, '4 km laser arm', origX + armXLen * 0.5, origY + 48, 'mint', 1.0, 26, 'center', 600);
    drawMicroLabel(ctx, '4 km arm', origX - 96, origY - armYLen * 0.5, 'coral', 1.0, 26, 'right', 600);

    const cwX = 1140;
    const cwY = 430;
    ctx.strokeStyle = V3_COLORS.gold;
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    for (let i = 0; i <= 140; i++) {
      const u = i / 140;
      const x = cwX + u * 580;
      const env = Math.pow(u, 1.4) * Math.exp(-Math.max(0, u - 0.82) * 14);
      const y = cwY + Math.sin(u * u * 58 - tSec * 12) * 86 * env;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
    drawMicroLabel(ctx, '1/1,000th proton width', cwX + 290, cwY + 124, 'gold', 1.0, 28, 'center', 600);
  } else {
    const jackLift = easeInOutCubic(win(lt, 1.2, 1.4)) * 140;
    const leftX = 620;
    const rightX = 1300;
    const baseY = 685;

    ctx.strokeStyle = V3_COLORS.violet;
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    ctx.moveTo(leftX + 82, baseY);
    ctx.bezierCurveTo(leftX + 220, baseY + 135, rightX - 220, baseY + 135, rightX - 82, baseY - jackLift);
    ctx.stroke();
    drawMicroLabel(ctx, '75 m optical fiber link', 960, baseY + 128, 'violet', 0.98, 25, 'center', 600);

    ctx.strokeStyle = V3_COLORS.gold;
    ctx.lineWidth = 2.4;
    ctx.strokeRect(rightX - 64, baseY - jackLift + 86, 128, 14);
    ctx.beginPath();
    ctx.moveTo(rightX - 46, baseY + 96);
    ctx.lineTo(rightX + 46, baseY - jackLift + 100);
    ctx.moveTo(rightX + 46, baseY + 96);
    ctx.lineTo(rightX - 46, baseY - jackLift + 100);
    ctx.stroke();

    drawLivePhaseClock(ctx, leftX, baseY, 78, tSec * 0.45, 1.0, 1.0, 0.2, 'coral');
    drawLivePhaseClock(ctx, rightX, baseY - jackLift, 78, tSec * 0.95, 1.0, 1.0, 0.3, 'mint');
    drawMicroLabel(ctx, 'Reference clock', leftX, baseY - 116, 'coral', 1.0, 26, 'center', 600);
    drawMicroLabel(ctx, '+33 cm lifted clock', rightX, baseY - jackLift - 116, 'mint', 1.0, 26, 'center', 600);
  }

  ctx.restore();
  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 84, 52);
}

// ============================================================================
// ARCHETYPE 8: SPEEDOMETER ARC GAUGE (Loop 2: 1.6x multi-zone glowing arc + left visual anchor!)
// ============================================================================
export function renderSpeedometerArcGauge(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number,
  stars: StarPoint[] = []
): void {
  drawEditorialNavyBackdrop(ctx, stars, tSec);
  const cx = 1160;
  const cy = 620;
  const R = 335;
  const sweepProg = easeOutCubic(win(lt, 0.16, Math.min(1.5, dur * 0.38)));
  const fillFrac = (beat.params.fillFrac ?? 0.92) * sweepProg;

  // LEFT HERO VISUAL ANCHOR (razor-crisp high-contrast split meter like Carter P2L 1:49 `c` anchor — zero muddy tan circles!)
  const leftCx = 425;
  const leftCy = 540;
  const lIn = easeOutCubic(win(lt, 0.12, 0.42));
  ctx.save();
  ctx.globalAlpha = lIn;

  // Crisp glowing twin comparison rows: 1% Bent Space (dim violet sliver) vs 99% Bent Time (blazing gold-white bar)
  const meterL = leftCx - 160;
  const meterW = 320;
  const spaceY = leftCy - 72;
  const timeY = leftCy + 56;

  // Row 1: Space curvature (~1%)
  drawMicroLabel(ctx, 'Bent space', meterL, spaceY - 34, 'violet', 0.92, 24, 'left', 500);
  drawMicroLabel(ctx, '~1%', meterL + meterW, spaceY - 34, 'violet', 0.96, 26, 'right', 600);
  ctx.strokeStyle = 'rgba(210, 228, 250, 0.22)';
  ctx.lineWidth = 6.0;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(meterL, spaceY);
  ctx.lineTo(meterL + meterW, spaceY);
  ctx.stroke();
  ctx.shadowColor = `rgba(${V3_COLORS.violetRgb}, 0.85)`;
  ctx.shadowBlur = 10;
  ctx.strokeStyle = V3_COLORS.violetHot;
  ctx.lineWidth = 7.0;
  ctx.beginPath();
  ctx.moveTo(meterL, spaceY);
  ctx.lineTo(meterL + Math.max(12, meterW * (1 - fillFrac) * 0.9), spaceY);
  ctx.stroke();
  ctx.shadowBlur = 0;

  // Crisp glowing horizontal divider tick
  ctx.strokeStyle = 'rgba(220, 236, 252, 0.18)';
  ctx.lineWidth = 1.0;
  ctx.beginPath();
  ctx.moveTo(meterL, leftCy - 14);
  ctx.lineTo(meterL + meterW, leftCy - 14);
  ctx.stroke();

  // Row 2: Time curvature (99%)
  drawMicroLabel(ctx, beat.params.leftAnchorTitle || 'Bent time', meterL, timeY - 34, beat.accent, 1.0, 26, 'left', 600);
  drawMicroLabel(ctx, `${Math.round(fillFrac * 100)}%`, meterL + meterW, timeY - 34, beat.accent, 1.0, 28, 'right', 600);
  ctx.strokeStyle = 'rgba(210, 228, 250, 0.22)';
  ctx.lineWidth = 6.0;
  ctx.beginPath();
  ctx.moveTo(meterL, timeY);
  ctx.lineTo(meterL + meterW, timeY);
  ctx.stroke();
  ctx.shadowColor = `rgba(${accentRgb(beat.accent)}, 0.9)`;
  ctx.shadowBlur = 12;
  ctx.strokeStyle = accentHot(beat.accent);
  ctx.lineWidth = 7.5;
  ctx.beginPath();
  ctx.moveTo(meterL, timeY);
  ctx.lineTo(meterL + meterW * fillFrac, timeY);
  ctx.stroke();
  ctx.shadowBlur = 0;

  // Crisp glowing endpoint jewel dot on active time bar
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath();
  ctx.arc(meterL + meterW * fillFrac, timeY, 6.0, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  // RIGHT HERO MULTI-ZONE SPEEDOMETER DIAL
  ctx.save();
  // Subtle crisp dial back-glow
  const dg = ctx.createRadialGradient(cx, cy - 40, 40, cx, cy - 40, R * 1.12);
  dg.addColorStop(0, `rgba(${accentRgb(beat.accent)}, 0.13)`);
  dg.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = dg;
  ctx.beginPath();
  ctx.arc(cx, cy - 40, R * 1.12, 0, Math.PI * 2);
  ctx.fill();

  // Outer crisp track & inner double-ring track
  ctx.strokeStyle = 'rgba(230, 244, 255, 0.36)';
  ctx.lineWidth = 2.6;
  ctx.beginPath();
  ctx.arc(cx, cy, R, Math.PI, Math.PI * 2);
  ctx.stroke();
  ctx.strokeStyle = 'rgba(220, 236, 252, 0.20)';
  ctx.lineWidth = 1.25;
  ctx.beginPath();
  ctx.arc(cx, cy, R - 34, Math.PI, Math.PI * 2);
  ctx.stroke();

  // Razor-sharp high-contrast radial ticks (40 precision ticks!)
  for (let i = 0; i <= 40; i++) {
    const a = Math.PI + (i / 40) * Math.PI;
    const maj = i % 5 === 0;
    const r0 = R - (maj ? 28 : 14);
    ctx.strokeStyle = maj ? '#FFFFFF' : 'rgba(224, 240, 255, 0.58)';
    ctx.lineWidth = maj ? 2.5 : 1.35;
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
    ctx.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R);
    ctx.stroke();
  }

  // Multi-zone luminous colored progress arc (Mint 0-68% -> Gold 68-90% -> Coral 90-100%!)
  const zones: [number, number, string, string][] = [
    [0.0, 0.68, V3_COLORS.mint, V3_COLORS.mintRgb],
    [0.68, 0.9, V3_COLORS.gold, V3_COLORS.goldRgb],
    [0.9, 1.0, V3_COLORS.coral, V3_COLORS.coralRgb],
  ];
  for (const [z0, z1, hex, rgb] of zones) {
    if (fillFrac <= z0) continue;
    const endF = Math.min(fillFrac, z1);
    ctx.shadowColor = `rgba(${rgb}, 0.85)`;
    ctx.shadowBlur = 12;
    ctx.strokeStyle = hex;
    ctx.lineWidth = 6.5;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.arc(cx, cy, R, Math.PI + Math.PI * z0, Math.PI + Math.PI * endF);
    ctx.stroke();
  }

  // Razor-sharp tapered needle + crisp solid metallic pivot pin (zero blurry blob!)
  const needleAng = Math.PI + Math.PI * fillFrac;
  const nx = Math.cos(needleAng);
  const ny = Math.sin(needleAng);
  const px = -ny;
  const py = nx;

  ctx.shadowColor = `rgba(${accentRgb(beat.accent)}, 0.8)`;
  ctx.shadowBlur = 9;
  ctx.fillStyle = '#FFFFFF';
  ctx.beginPath();
  ctx.moveTo(cx + px * 4.5, cy + py * 4.5);
  ctx.lineTo(cx + nx * (R - 20), cy + ny * (R - 20));
  ctx.lineTo(cx - px * 4.5, cy - py * 4.5);
  ctx.closePath();
  ctx.fill();

  ctx.shadowBlur = 0;
  ctx.fillStyle = '#04060A';
  ctx.strokeStyle = '#FFFFFF';
  ctx.lineWidth = 2.4;
  ctx.beginPath();
  ctx.arc(cx, cy, 13, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  ctx.fillStyle = accentHex(beat.accent);
  ctx.beginPath();
  ctx.arc(cx, cy, 5.5, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();

  const heroText: string =
    beat.params.countTo !== undefined
      ? `${Math.round(beat.params.countTo * sweepProg).toLocaleString()}${beat.params.unitSuffix || ''}`
      : beat.params.heroNumber || '99%';

  ctx.save();
  ctx.font = '600 98px "Inter", sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.shadowColor = `rgba(${accentRgb(beat.accent)}, 0.8)`;
  ctx.shadowBlur = 18;
  ctx.fillStyle = accentHot(beat.accent);
  ctx.fillText(heroText, cx, cy + 114);
  ctx.restore();

  if (beat.params.subLabel) {
    drawMicroLabel(ctx, beat.params.subLabel, cx, cy + 194, 'white', easeOutCubic(win(lt, 0.5, 0.4)), 26, 'center', 500);
  }
  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 84, 52);
}

// ============================================================================
// ARCHETYPE 9: DUAL-CURVE POTENTIAL GRAPH (Loop 2: 68% frame fill, gridlines, Earth origin, shaded area, 3 glowing nodes!)
// ============================================================================
export function renderDualCurvePotentialGraph(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number,
  stars: StarPoint[] = []
): void {
  drawEditorialNavyBackdrop(ctx, stars, tSec);
  const mode: string = beat.params.mode || 'inverse_square';
  const left = 310;
  const right = 1610;
  const top = 215;
  const bot = 855;
  const spanX = right - left;
  const spanY = bot - top;
  const drawP = easeOutCubic(win(lt, 0.14, Math.min(1.6, dur * 0.4)));

  ctx.save();
  // Subtle scientific coordinate gridlines (replaces raw matplotlib bare void!)
  ctx.strokeStyle = 'rgba(180, 215, 245, 0.10)';
  ctx.lineWidth = 1.0;
  for (let gx = 1; gx <= 4; gx++) {
    const x = left + (gx / 4) * spanX;
    ctx.beginPath();
    ctx.moveTo(x, top);
    ctx.lineTo(x, bot);
    ctx.stroke();
  }
  for (let gy = 1; gy <= 4; gy++) {
    const y = bot - (gy / 4) * spanY;
    ctx.beginPath();
    ctx.moveTo(left, y);
    ctx.lineTo(right, y);
    ctx.stroke();
  }

  // Crisp 2.0px glowing coordinate axes
  ctx.strokeStyle = 'rgba(235, 246, 255, 0.72)';
  ctx.lineWidth = 2.0;
  ctx.beginPath();
  ctx.moveTo(left, top);
  ctx.lineTo(left, bot);
  ctx.lineTo(right, bot);
  ctx.stroke();

  if (mode === 'inverse_square') {
    // Miniature photoreal NASA Earth cleanly 14px further LEFT of the Y-axis (ZERO axis edge touch!)
    drawHolographicEarth(ctx, left - 96, bot - 8, 40, -55 + tSec * 12, 16, 1.0, 1.18);
    drawMicroLabel(ctx, 'Earth', left - 96, bot + 54, 'mint', 0.95, 26, 'center', 600);

    // Distance ticks along x-axis (1r, 2r, 3r, 4r)
    for (let k = 1; k <= 4; k++) {
      const tx = left + (k / 4.2) * spanX;
      ctx.strokeStyle = 'rgba(235, 246, 255, 0.72)';
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.moveTo(tx, bot - 8);
      ctx.lineTo(tx, bot + 8);
      ctx.stroke();
      drawMicroLabel(ctx, `${k}r`, tx, bot + 34, 'white', 0.96, 28, 'center', 600);
    }

    const curveY = (u: number) => {
      // Exact 1 / (x/r)^2 mapped cleanly: u=1/4.2 -> 1.00, u=2/4.2 -> 0.25, u=3/4.2 -> 0.111
      const rUnits = Math.max(1.0, u * 4.2);
      const val = Math.min(1.0, 1.0 / (rUnits * rUnits));
      return bot - val * spanY * 0.9;
    };

    const startU = 1 / 4.2;
    const endU = startU + (0.96 - startU) * drawP;
    const nPts = 110;

    // Smooth translucent gradient fill beneath decay curve (fades smoothly from 1r — ZERO clipped vertical wall!)
    const fillG = ctx.createLinearGradient(left + startU * spanX, top, right, bot);
    fillG.addColorStop(0, 'rgba(255, 106, 125, 0.04)');
    fillG.addColorStop(0.08, 'rgba(255, 106, 125, 0.22)');
    fillG.addColorStop(0.42, 'rgba(255, 212, 102, 0.14)');
    fillG.addColorStop(1, 'rgba(54, 245, 196, 0.03)');
    ctx.fillStyle = fillG;
    ctx.beginPath();
    ctx.moveTo(left + startU * spanX, bot);
    for (let i = 0; i <= nPts; i++) {
      const u = startU + (i / nPts) * (endU - startU);
      ctx.lineTo(left + u * spanX, curveY(u));
    }
    ctx.lineTo(left + endU * spanX, bot);
    ctx.closePath();
    ctx.fill();

    // Multi-hue glowing curve stroke (Coral -> Gold -> Mint!)
    const strokeG = ctx.createLinearGradient(left + startU * spanX, top, right, bot);
    strokeG.addColorStop(0, V3_COLORS.coralHot);
    strokeG.addColorStop(0.35, V3_COLORS.gold);
    strokeG.addColorStop(1, V3_COLORS.mint);

    ctx.shadowColor = 'rgba(255, 212, 102, 0.65)';
    ctx.shadowBlur = 9;
    ctx.strokeStyle = strokeG;
    ctx.lineWidth = 3.2;
    ctx.beginPath();
    for (let i = 0; i <= nPts; i++) {
      const u = startU + (i / nPts) * (endU - startU);
      const x = left + u * spanX;
      const y = curveY(u);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.shadowBlur = 0;

    // 3 Glowing Circular Data Nodes with EQUALLY CRISP vertical & horizontal dashed drop lines!
    const nodes: [number, string, V3Accent][] = [
      [1 / 4.2, '1r : 100% pull', 'coral'],
      [2 / 4.2, '2r : 25% (1/4 pull)', 'gold'],
      [3 / 4.2, '3r : 11% (1/9 pull)', 'mint'],
    ];
    for (let idx = 0; idx < nodes.length; idx++) {
      const [nu, lbl, acc] = nodes[idx];
      if (nu > endU + 0.01) continue;
      const nx = left + nu * spanX;
      const ny = curveY(nu);
      const nIn = easeOutCubic(win(lt, 0.45 + idx * 0.38, 0.38));

      // Crisp dashed drop lines to BOTH X and Y axes!
      ctx.save();
      ctx.globalAlpha = nIn * 0.82;
      ctx.strokeStyle = accentHex(acc);
      ctx.lineWidth = 1.5;
      ctx.setLineDash([5, 6]);
      ctx.beginPath();
      ctx.moveTo(nx, bot);
      ctx.lineTo(nx, ny);
      ctx.lineTo(left, ny);
      ctx.stroke();
      ctx.setLineDash([]);

      // Node bloom + crisp white center
      const ng = ctx.createRadialGradient(nx, ny, 2, nx, ny, 22);
      ng.addColorStop(0, '#FFFFFF');
      ng.addColorStop(0.42, `rgba(${accentRgb(acc)}, 0.82)`);
      ng.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = ng;
      ctx.beginPath();
      ctx.arc(nx, ny, 22, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();

      drawMicroLabel(ctx, lbl, nx + 24, ny - 32, acc, nIn, 29, 'left', 600);
    }
  } else if (mode === 'spacetime_rotation') {
    const R = 520;
    ctx.strokeStyle = 'rgba(196, 144, 255, 0.45)';
    ctx.lineWidth = 2.0;
    ctx.beginPath();
    ctx.arc(left, bot, R, -Math.PI / 2, 0);
    ctx.stroke();

    const tilt = 0.08 + 0.42 * easeInOutCubic(win(lt, 1.2, 2.2)) + Math.sin(tSec * 2.0) * 0.03;
    const vx = left + Math.sin(tilt) * R;
    const vy = bot - Math.cos(tilt) * R;

    ctx.shadowColor = `rgba(${V3_COLORS.goldRgb}, 0.8)`;
    ctx.shadowBlur = 11;
    ctx.strokeStyle = V3_COLORS.goldHot;
    ctx.lineWidth = 3.6;
    ctx.beginPath();
    ctx.moveTo(left, bot);
    ctx.lineTo(vx, vy);
    ctx.stroke();
    ctx.shadowBlur = 0;

    ctx.fillStyle = '#FFFFFF';
    ctx.beginPath();
    ctx.arc(vx, vy, 9, 0, Math.PI * 2);
    ctx.fill();
    drawMicroLabel(ctx, 'Motion through Time', left + 26, top + 10, 'mint', 1.0, 28, 'left', 600);
    drawMicroLabel(ctx, 'Motion through Space', right - 10, bot + 44, 'violet', 1.0, 28, 'right', 600);
    drawMicroLabel(ctx, '99% motion is through time', vx + 36, vy, 'gold', 1.0, 28, 'left', 600);
  } else {
    const isBreak = mode === 'gr_vs_quantum';
    const steps = Math.max(8, Math.round(100 * drawP));

    ctx.shadowColor = `rgba(${V3_COLORS.mintRgb}, 0.65)`;
    ctx.shadowBlur = 8;
    ctx.strokeStyle = V3_COLORS.mint;
    ctx.lineWidth = 3.4;
    ctx.beginPath();
    for (let i = 0; i <= steps; i++) {
      const u = i / 100;
      const x = left + u * spanX;
      const y = isBreak
        ? bot - (0.72 - u * 0.45 + Math.sin(u * 6) * 0.04) * spanY
        : bot - (0.15 + u * 0.72) * spanY;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();

    ctx.shadowColor = `rgba(${V3_COLORS.coralRgb}, 0.65)`;
    ctx.strokeStyle = V3_COLORS.coral;
    ctx.lineWidth = 3.4;
    ctx.beginPath();
    for (let i = 0; i <= steps; i++) {
      const u = i / 100;
      const x = left + u * spanX;
      const y = isBreak
        ? bot - (0.18 + Math.pow(u, 2.3) * 0.74 + Math.sin(u * 26 - tSec * 6) * 0.045 * u) * spanY
        : bot - (0.15 + u * 0.72) * spanY + 10;
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.shadowBlur = 0;

    drawMicroLabel(ctx, beat.params.curve1Label || 'General Relativity (smooth)', left + 40, top + 64, 'mint', 1.0, 27, 'left', 600);
    drawMicroLabel(ctx, beat.params.curve2Label || 'Quantum Mechanics (discrete)', left + 40, top + 114, 'coral', 1.0, 27, 'left', 600);
  }

  if (beat.params.xLabel) drawMicroLabel(ctx, beat.params.xLabel, (left + right) * 0.5, bot + 78, 'white', 0.96, 28, 'center', 500);
  if (beat.params.yLabel) drawMicroLabel(ctx, beat.params.yLabel, left - 32, (top + bot) * 0.5, 'white', 0.96, 27, 'right', 500);

  ctx.restore();
  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 84, 52);
}

// ============================================================================
// ARCHETYPE 10: HORIZONTAL SCALE LINEUP (Loop 2: ALL 7 distinct nodes across 84% width, normalized sockets!)
// ============================================================================
export function renderHorizontalScaleLineup(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number,
  stars: StarPoint[] = []
): void {
  drawEditorialNavyBackdrop(ctx, stars, tSec);
  const items: { icon: NeonIconKind; label: string; sub?: string; accent: V3Accent }[] =
    beat.params.items || [
      { icon: 'apple', label: 'Level 1', sub: 'Apple', accent: 'gold' },
      { icon: 'moon', label: 'Level 2', sub: 'Moon', accent: 'mint' },
      { icon: 'elevator', label: 'Level 3', sub: 'Freefall', accent: 'violet' },
      { icon: 'clock', label: 'Level 4', sub: 'Bent Time', accent: 'gold' },
      { icon: 'tower', label: 'Level 5', sub: 'Proofs', accent: 'mint' },
      { icon: 'blackhole', label: 'Level 6', sub: 'LIGO', accent: 'coral' },
      { icon: 'quantum', label: 'Level 7', sub: 'Planck', accent: 'violet' },
    ];

  const n = items.length;
  const startX = n >= 6 ? 185 : 310;
  const endX = n >= 6 ? 1735 : 1610;
  const iconY = 490;
  const railY = 626;
  const activeIdx = Math.min(n - 1, Math.floor((lt / Math.max(1, dur)) * n * 1.1));

  // Whisper-thin luminous horizontal progression rail BELOW the free-standing icons (Carter JEE 18:05!)
  const railGrad = ctx.createLinearGradient(startX, railY, endX, railY);
  railGrad.addColorStop(0, 'rgba(255, 212, 102, 0.65)');
  railGrad.addColorStop(0.5, 'rgba(54, 245, 196, 0.65)');
  railGrad.addColorStop(1, 'rgba(196, 144, 255, 0.65)');
  ctx.save();
  ctx.strokeStyle = railGrad;
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  ctx.moveTo(startX, railY);
  ctx.lineTo(endX, railY);
  ctx.stroke();
  ctx.restore();

  for (let i = 0; i < n; i++) {
    const x = startX + (i / Math.max(1, n - 1)) * (endX - startX);
    const it = items[i];
    const pop = easeOutBack(win(lt, 0.12 + i * 0.22, 0.36));
    if (pop <= 0.02) continue;
    const isActive = i === activeIdx;
    const rgb = accentRgb(it.accent);

    // Subtle unboxed radial optical aura behind free-standing wireframe icon (ZERO repetitive circle container badges!)
    const ng = ctx.createRadialGradient(x, iconY, 8, x, iconY, 96);
    ng.addColorStop(0, `rgba(${rgb}, ${isActive ? 0.28 : 0.14})`);
    ng.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = ng;
    ctx.beginPath();
    ctx.arc(x, iconY, 96, 0, Math.PI * 2);
    ctx.fill();

    // Vertical hairline tether dropping cleanly to glowing milestone node on the progression rail
    ctx.save();
    ctx.strokeStyle = `rgba(${rgb}, ${isActive ? 0.85 : 0.42})`;
    ctx.lineWidth = 1.25;
    ctx.setLineDash([4, 5]);
    ctx.beginPath();
    ctx.moveTo(x, iconY + 64);
    ctx.lineTo(x, railY - 8);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.shadowColor = `rgba(${rgb}, 0.85)`;
    ctx.shadowBlur = isActive ? 10 : 5;
    ctx.fillStyle = isActive ? '#FFFFFF' : accentHex(it.accent);
    ctx.beginPath();
    ctx.arc(x, railY, isActive ? 6.2 : 4.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    const iconKind: NeonIconKind = it.icon === 'question' ? 'quantum' : it.icon;
    const iconScale = (n >= 6 ? 1.32 : 1.54) * (isActive ? 1.12 : 1.0) * pop;
    drawNeonIcon(ctx, iconKind, x, iconY, iconScale, it.accent, tSec, 1.0);

    // Crisp Step Number above icon + mobile-proof Label & Sub-label below progression rail!
    drawMicroLabel(ctx, `0${i + 1}`, x, iconY - 92, it.accent, 0.96, 27, 'center', 600);
    drawMicroLabel(ctx, it.label, x, railY + 42, it.accent, 1.0, n >= 6 ? 29 : 31, 'center', 600);
    if (it.sub) {
      drawMicroLabel(ctx, it.sub, x, railY + 80, 'white', 0.96, n >= 6 ? 27 : 28, 'center', 500);
    }
  }

  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 84, 52);
}

// ============================================================================
// ARCHETYPE 11: VOLUMETRIC ORBITAL CLOUD (Loop 2: 900+ volumetric golden/violet spiral particles + photon rings!)
// ============================================================================
export function renderVolumetricOrbitalCloud(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number
): void {
  const mode: string = beat.params.mode || 'binary_black_holes';
  const cx = 960;
  const cy = 550;

  if (mode === 'binary_black_holes') {
    drawEditorialYearStamp(ctx, beat.params.yearStamp, 152, 86, easeOutCubic(win(lt, 0.08, 0.35)));
    const inspiral = easeInOutCubic(win(lt, 0.3, Math.max(4.0, dur * 0.78)));
    const sep = 195 * (1 - inspiral * 0.85);
    const omega = 1.5 + inspiral * 6.0;
    const ang = lt * omega;

    ctx.save();
    // Subtle polar strain measurement reticle rings (Carter JEE 9:00 orbital frame!)
    for (const rr of [210, 340, 480]) {
      ctx.strokeStyle = 'rgba(180, 212, 245, 0.14)';
      ctx.lineWidth = 1.1;
      ctx.beginPath();
      ctx.ellipse(cx, cy, rr * 1.35, rr * 0.72, 0, 0, Math.PI * 2);
      ctx.stroke();
    }

    // TRUE VOLUMETRIC POINT-CLOUD INTERFERENCE WAVEFRONTS (organic nebula scatter, zero parametric striping!)
    const rand = seededRand(77219);
    for (let i = 0; i < 940; i++) {
      const arm = i % 2;
      const u = Math.pow(rand(), 0.82);
      const radialJitter = (rand() - 0.5) * 44;
      const spread = (rand() - 0.5) * (0.72 + u * 1.05);
      const r = Math.max(58, 72 + u * 640 + radialJitter);
      const theta = ang + arm * Math.PI - u * 8.2 + spread;
      const px = cx + Math.cos(theta) * r;
      const py = cy + Math.sin(theta) * r * 0.54;
      const radialFade = Math.sin(Math.min(1, u * 1.15) * Math.PI);
      const isGold = u < 0.45 ? rand() < 0.72 : rand() < 0.34;
      const isViolet = !isGold && rand() < 0.65;
      const rgb = isGold ? V3_COLORS.goldRgb : isViolet ? V3_COLORS.violetRgb : V3_COLORS.mintRgb;
      const alpha = (0.18 + 0.74 * radialFade) * (0.65 + 0.35 * Math.sin(i + tSec * 4));
      ctx.fillStyle = `rgba(${rgb}, ${alpha.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(px, py, 0.95 + rand() * 1.65 * (1.15 - u * 0.6), 0, Math.PI * 2);
      ctx.fill();
    }

    // Luminous central ambient accretion nebula glow
    const coreG = ctx.createRadialGradient(cx, cy, 30, cx, cy, 320);
    coreG.addColorStop(0, 'rgba(255, 212, 102, 0.24)');
    coreG.addColorStop(0.5, 'rgba(196, 144, 255, 0.12)');
    coreG.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = coreG;
    ctx.beginPath();
    ctx.arc(cx, cy, 320, 0, Math.PI * 2);
    ctx.fill();

    // Two pitch-black event horizons rimmed with blazing white-gold photon rings!
    for (const [sign, massLbl, rad] of [
      [1, '36 M☉', 48],
      [-1, '29 M☉', 40],
    ] as const) {
      const bx = cx + Math.cos(ang) * sep * sign;
      const by = cy + Math.sin(ang) * sep * 0.52 * sign;

      const ringHalo = ctx.createRadialGradient(bx, by, rad * 0.85, bx, by, rad * 2.2);
      ringHalo.addColorStop(0, 'rgba(255, 245, 200, 0.85)');
      ringHalo.addColorStop(0.35, 'rgba(255, 196, 86, 0.42)');
      ringHalo.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = ringHalo;
      ctx.beginPath();
      ctx.arc(bx, by, rad * 2.2, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#000000';
      ctx.beginPath();
      ctx.arc(bx, by, rad, 0, Math.PI * 2);
      ctx.fill();

      ctx.shadowColor = `rgba(${V3_COLORS.goldRgb}, 0.95)`;
      ctx.shadowBlur = 14;
      ctx.strokeStyle = '#FFFFFF';
      ctx.lineWidth = 3.0;
      ctx.beginPath();
      ctx.arc(bx, by, rad + 2, 0, Math.PI * 2);
      ctx.stroke();
      ctx.shadowBlur = 0;

      if (inspiral < 0.72) {
        drawMicroLabel(ctx, massLbl, bx, by + rad + 36, 'gold', 1 - inspiral, 23, 'center', 600);
      }
    }
    ctx.restore();
    drawMicroLabel(ctx, beat.params.bottomTag || '36 & 29 solar masses spiraling into one', cx, 932, 'violet', 0.98, 28, 'center', 600);
  } else if (mode === 'gps_constellation') {
    drawHolographicEarth(ctx, cx, cy, 158, -55 + tSec * 12, 18, 1.0, 1.3);
    const orbitRx = 460;
    const orbitRy = 215;
    ctx.save();
    for (const tilt of [-0.35, 0.35]) {
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(tilt);
      ctx.strokeStyle = 'rgba(54, 245, 196, 0.36)';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.ellipse(0, 0, orbitRx, orbitRy, 0, 0, Math.PI * 2);
      ctx.stroke();
      ctx.restore();
    }
    for (let s = 0; s < 4; s++) {
      const tilt = s % 2 === 0 ? -0.35 : 0.35;
      const a = s * 1.57 + tSec * 0.55;
      const lx = Math.cos(a) * orbitRx;
      const ly = Math.sin(a) * orbitRy;
      const sx = cx + lx * Math.cos(tilt) - ly * Math.sin(tilt);
      const sy = cy + lx * Math.sin(tilt) + ly * Math.cos(tilt);
      ctx.strokeStyle = `rgba(${V3_COLORS.goldRgb}, ${(0.45 + 0.35 * Math.sin(tSec * 6 + s)).toFixed(3)})`;
      ctx.lineWidth = 1.6;
      ctx.setLineDash([4, 6]);
      ctx.beginPath();
      ctx.moveTo(sx, sy);
      ctx.lineTo(cx, cy);
      ctx.stroke();
      ctx.setLineDash([]);
      drawNeonIcon(ctx, 'satellite', sx, sy, 0.85, 'gold', tSec, 1.0);
    }
    ctx.restore();
    drawMicroLabel(ctx, beat.params.bottomTag || '20,200 km orbit  |  +38 microseconds/day', cx, 932, 'gold', 0.98, 28, 'center', 600);
  } else if (mode === 'rubber_sheet_shatter') {
    const shatterP = easeOutCubic(win(lt, 2.2, 0.8));
    ctx.save();
    ctx.strokeStyle = `rgba(${V3_COLORS.mintRgb}, ${(0.62 - shatterP * 0.2).toFixed(3)})`;
    ctx.lineWidth = 1.7;
    for (let r = -5; r <= 5; r++) {
      ctx.beginPath();
      for (let c = -6; c <= 6; c++) {
        const d = Math.hypot(r * 0.45, c * 0.45);
        const dip = Math.exp(-d * d * 0.55) * 155;
        const x = cx + c * 102 + r * 14;
        const y = cy - 25 + r * 30 + dip;
        if (c === -6) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    ctx.fillStyle = '#060910';
    ctx.strokeStyle = V3_COLORS.gold;
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.arc(cx, cy + 56, 62, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    const arrIn = easeOutCubic(win(lt, 1.4, 0.6));
    if (arrIn > 0.01) {
      ctx.strokeStyle = V3_COLORS.coralHot;
      ctx.lineWidth = 3.6;
      ctx.beginPath();
      ctx.moveTo(cx, cy + 170);
      ctx.lineTo(cx, cy + 170 + 115 * arrIn);
      ctx.moveTo(cx - 15, cy + 170 + 96 * arrIn);
      ctx.lineTo(cx, cy + 170 + 115 * arrIn);
      ctx.lineTo(cx + 15, cy + 170 + 96 * arrIn);
      ctx.stroke();
      drawMicroLabel(ctx, 'Uses gravity to explain gravity!', cx, cy + 322, 'coral', arrIn, 30, 'center', 600);
    }

    if (shatterP > 0.01) {
      ctx.shadowColor = `rgba(${V3_COLORS.coralRgb}, 0.9)`;
      ctx.shadowBlur = 12;
      ctx.strokeStyle = V3_COLORS.coralHot;
      ctx.lineWidth = 4.6;
      ctx.beginPath();
      ctx.moveTo(cx - 210, cy - 120);
      ctx.lineTo(cx - 210 + 420 * shatterP, cy - 120 + 260 * shatterP);
      ctx.moveTo(cx + 210, cy - 120);
      ctx.lineTo(cx + 210 - 420 * shatterP, cy - 120 + 260 * shatterP);
      ctx.stroke();
    }
    ctx.restore();
  } else {
    const rand = seededRand(99213);
    const rotY = tSec * 0.55;
    const cosY = Math.cos(rotY);
    const sinY = Math.sin(rotY);

    ctx.save();
    for (let i = 0; i < 420; i++) {
      const u = rand() * 2 - 1;
      const theta = rand() * Math.PI * 2;
      const rSphere = (110 + rand() * 225) * (1 + 0.08 * Math.sin(theta * 2 + tSec * 4.5));
      const x0 = Math.sqrt(1 - u * u) * Math.cos(theta) * rSphere;
      const y0 = u * rSphere;
      const z0 = Math.sqrt(1 - u * u) * Math.sin(theta) * rSphere;

      const rx = x0 * cosY - z0 * sinY;
      const rz = x0 * sinY + z0 * cosY;
      const scale = 680 / (680 + rz);
      const sx = cx + rx * scale;
      const sy = cy + y0 * scale;
      const depthA = clamp01((rz + 340) / 660);
      const rgb =
        i % 3 === 0 ? V3_COLORS.violetRgb : i % 3 === 1 ? V3_COLORS.mintRgb : V3_COLORS.goldRgb;
      ctx.fillStyle = `rgba(${rgb}, ${(0.28 + 0.72 * depthA).toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(sx, sy, (1.5 + 2.4 * depthA) * scale, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.strokeStyle = 'rgba(220, 236, 250, 0.42)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.arc(cx, cy, 345, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
    drawMicroLabel(ctx, beat.params.bottomTag || 'Spin-2 Graviton  |  10⁻³⁵ m Planck scale', cx, 932, beat.accent, 0.98, 28, 'center', 600);
  }

  drawPunchyHeader(ctx, beat.title, beat.highlight, beat.accent, lt, 84, 52);
}

// ============================================================================
// ARCHETYPE 12: 2-ACT DOCUMENTARY CHAPTER REVEAL (ZERO 10s STATIC CARDS!)
// Act 1 (0.0s -> 3.0s): Crisp centered documentary title + clean outer rings
// Act 2 (3.0s -> end):  Glides header cleanly up + animates LIVE 3D NASA planet
//                       & physics scene matching the chapter topic!
// ============================================================================
export function renderKineticBreatherPunch(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  lt: number,
  dur: number,
  tSec: number
): void {
  const cx = 960;
  const cy = 530;
  const pop = easeOutBack(win(lt, 0.04, 0.36));
  const rgb = accentRgb(beat.accent);

  // Smooth Act 1 -> Act 2 transition at 2.8s (only if beat > 4.2s)
  const act2 = dur > 4.2 ? easeInOutCubic(win(lt, 2.75, 0.85)) : 0;

  ctx.save();
  // Subtle deep documentary space radial glow (zero noisy streaks behind text!)
  const bgGlow = ctx.createRadialGradient(cx, cy, 40, cx, cy, 760);
  bgGlow.addColorStop(0, `rgba(12, 34, 68, ${(0.34 + act2 * 0.16).toFixed(3)})`);
  bgGlow.addColorStop(0.65, 'rgba(2, 12, 28, 0.22)');
  bgGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
  ctx.fillStyle = bgGlow;
  ctx.fillRect(0, 0, 1920, 1080);

  // Clean outer concentric wavefront rings strictly OUTSIDE text zone (zero stray dot near icon or subtitle!)
  for (let i = 0; i < 3; i++) {
    const prog = (lt * 0.32 + i * 0.33) % 1.0;
    const r = 340 + prog * 420;
    const a = (1 - prog) * 0.28 * (1 - act2 * 0.45);
    ctx.strokeStyle = i === 0 ? `rgba(218, 234, 255, ${a.toFixed(3)})` : `rgba(${rgb}, ${(a * 1.1).toFixed(3)})`;
    ctx.lineWidth = 1.3;
    ctx.setLineDash(i === 1 ? [8, 12] : [16, 20]);
    ctx.beginPath();
    ctx.arc(cx, cy + act2 * 30, r, 0, Math.PI * 2);
    ctx.stroke();
  }
  ctx.setLineDash([]);

  const rawIcon = beat.params.icon as NeonIconKind | undefined;
  const iconKind: NeonIconKind | undefined =
    rawIcon === 'atom' || rawIcon === 'question' ? 'graviton_wave' : rawIcon;

  // Act 1 icon fades smoothly out as live 3D visual scene opens in Act 2
  if (iconKind && act2 < 0.96) {
    ctx.save();
    ctx.globalAlpha = 1 - act2;
    drawNeonIcon(ctx, iconKind, cx, cy - 166 - act2 * 80, 1.52 * pop * (1 - act2 * 0.35), beat.accent, tSec, 1.0);
    ctx.restore();
  }

  // Chapter headline glides smoothly from centered punch -> crisp top documentary header!
  const baseMainY = iconKind ? cy + 28 : cy - 10;
  const mainY = baseMainY + (96 - baseMainY) * act2;
  const baseFont = Math.max(88, (beat.params.bigSize || 66) + 30);
  const curFont = Math.round(baseFont + (56 - baseFont) * act2);
  ctx.font = `600 ${curFont}px "Inter", sans-serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.shadowColor = `rgba(${rgb}, 0.5)`;
  ctx.shadowBlur = 10;
  ctx.fillStyle = '#FFFFFF';
  ctx.fillText(beat.title, cx, mainY);
  ctx.shadowBlur = 0;

  // Delicate crisp accent rule dividing headline and subtitle
  ctx.strokeStyle = accentHex(beat.accent);
  ctx.lineWidth = 2.0;
  ctx.beginPath();
  const ruleY = mainY + (64 - act2 * 24);
  ctx.moveTo(cx - 48, ruleY);
  ctx.lineTo(cx + 48, ruleY);
  ctx.stroke();
  ctx.restore();

  if (beat.params.subline) {
    const subY = mainY + (112 - act2 * 38);
    drawMicroLabel(ctx, beat.params.subline, cx, subY, 'white', easeOutCubic(win(lt, 0.22, 0.36)) * (1 - act2 * 0.15), 32 - Math.round(act2 * 4), 'center', 500);
  }

  // ================== ACT 2 (3.0s -> END): LIVE ANIMATED 3D NASA DOCUMENTARY VISUAL ==================
  if (act2 > 0.02) {
    const a2 = act2;
    const t2 = Math.max(0, lt - 2.75);
    const idLow = beat.id.toLowerCase();
    ctx.save();
    ctx.globalAlpha = a2;

    if (idLow.includes('newton') || idLow.includes('absurdity') || rawIcon === 'apple') {
      // Photoreal 3D NASA Earth + orbiting 3D NASA Moon + invisible force bridge + falling apple arc!
      const ex = 620;
      const ey = 600;
      const mx = 1360;
      const my = 505 + Math.sin(t2 * 0.8) * 28;
      // Dashed invisible reach tether pulsing between Earth & Moon
      ctx.strokeStyle = `rgba(${V3_COLORS.goldRgb}, 0.72)`;
      ctx.lineWidth = 2.2;
      ctx.setLineDash([8, 10]);
      ctx.beginPath();
      ctx.moveTo(ex + 175, ey - 18);
      ctx.lineTo(mx - 64, my + 8);
      ctx.stroke();
      ctx.setLineDash([]);
      // Traveling mystery signal dot along empty space
      const sigU = (t2 * 0.45) % 1.0;
      const sx = ex + 175 + (mx - 64 - (ex + 175)) * sigU;
      const sy = ey - 18 + (my + 8 - (ey - 18)) * sigU;
      ctx.fillStyle = V3_COLORS.goldHot;
      ctx.beginPath();
      ctx.arc(sx, sy, 6.5, 0, Math.PI * 2);
      ctx.fill();

      drawPhotorealPlanet(ctx, {
        planet: 'earth',
        cx: ex,
        cy: ey,
        radius: 182,
        lonDeg: -58 + tSec * 11,
        latTiltDeg: -8,
      });
      drawPhotorealPlanet(ctx, {
        planet: 'moon',
        cx: mx,
        cy: my,
        radius: 58,
        lonDeg: -20 + tSec * 8,
        latTiltDeg: 6,
      });
      // Golden apple falling cleanly toward Earth's top horizon
      const dropY = 300 + easeInOutCubic((t2 * 0.36) % 1.0) * 95;
      drawNeonIcon(ctx, 'apple', ex, dropY, 1.05, 'gold', tSec, 1.0);
      drawMicroLabel(ctx, 'Earth', ex, ey + 216, 'white', a2, 28, 'center', 600);
      drawMicroLabel(ctx, '384,400 km of empty space', (ex + mx) * 0.5, ey - 85, 'gold', a2, 28, 'center', 600);
      drawMicroLabel(ctx, 'Moon', mx, my + 92, 'mint', a2, 28, 'center', 600);
    } else if (idLow.includes('apollo') || rawIcon === 'moon') {
      // Rotating photoreal 3D NASA Moon + descending Apollo 15 landing arc to Hadley Rille!
      drawPhotorealPlanet(ctx, {
        planet: 'moon',
        cx: 960,
        cy: 610,
        radius: 215,
        lonDeg: -14 + tSec * 9,
        latTiltDeg: 8,
      });
      const landU = Math.min(1, t2 / 4.2);
      const lx = 540 + landU * 390;
      const ly = 320 + Math.pow(landU, 1.45) * 165;
      ctx.strokeStyle = V3_COLORS.mint;
      ctx.lineWidth = 2.4;
      ctx.setLineDash([7, 7]);
      ctx.beginPath();
      ctx.moveTo(540, 320);
      ctx.quadraticCurveTo(750, 345, lx, ly);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = V3_COLORS.goldHot;
      ctx.beginPath();
      ctx.arc(lx, ly, 7.5, 0, Math.PI * 2);
      ctx.fill();
      drawMicroLabel(ctx, 'Hadley Rille Landing Site (0.0 air resistance)', 960, 882, 'mint', a2, 28, 'center', 600);
    } else if (idLow.includes('einstein') || idLow.includes('box') || idLow.includes('circular')) {
      // Live curved spacetime orbital grid + twin phase clocks ticking at distinct rates!
      const gx = 960;
      const gy = 605;
      for (let k = 1; k <= 5; k++) {
        ctx.strokeStyle = `rgba(140, 210, 255, ${(0.16 + k * 0.05).toFixed(3)})`;
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.ellipse(gx, gy, 140 + k * 105, 58 + k * 42, 0, 0, Math.PI * 2);
        ctx.stroke();
      }
      drawPhotorealPlanet(ctx, {
        planet: 'earth',
        cx: gx,
        cy: gy,
        radius: 138,
        lonDeg: -65 + tSec * 12,
        latTiltDeg: -6,
      });
      drawLivePhaseClock(ctx, 430, 585, 76, tSec * 1.15, a2, 1.0, 0.25, 'mint');
      drawMicroLabel(ctx, 'Freefall: weightless frame', 430, 700, 'mint', a2, 28, 'center', 600);
      drawLivePhaseClock(ctx, 1490, 585, 76, tSec * 0.42, a2, 1.0, 0.25, 'coral');
      drawMicroLabel(ctx, 'Near mass: slower time', 1490, 700, 'coral', a2, 28, 'center', 600);
    } else {
      // LIGO / Planck / Quantum / Next Episode: Photoreal 3D NASA Sun or Earth + live expanding spacetime ripple waves!
      const gx = 960;
      const gy = 600;
      for (let w = 0; w < 5; w++) {
        const p = (t2 * 0.42 + w * 0.2) % 1.0;
        const rr = 130 + p * 540;
        ctx.strokeStyle = `rgba(${rgb}, ${((1 - p) * 0.65).toFixed(3)})`;
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        ctx.ellipse(gx, gy, rr * 1.25, rr * 0.52, 0, 0, Math.PI * 2);
        ctx.stroke();
      }
      drawPhotorealPlanet(ctx, {
        planet: idLow.includes('shake') || idLow.includes('made') ? 'sun' : 'earth',
        cx: gx,
        cy: gy,
        radius: 132,
        lonDeg: -45 + tSec * 12,
        latTiltDeg: 8,
      });
      // ZERO duplicate subline (subline already sits cleanly under the top chapter header!)
      if (!idLow.includes('next_episode')) {
        drawMicroLabel(ctx, 'Spacetime geometry in motion', gx, 886, beat.accent, a2, 28, 'center', 600);
      }
    }

    ctx.restore();
  }
}
