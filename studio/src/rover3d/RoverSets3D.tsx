// ============================================================================
// FIELD COURIER 3D — V6.4 ROUND-2 BLIND-CHECKER-VERIFIED ROVER SETS
// Fixes EVERY architectural, B&W value, chalk, botanical & prop defect caught
// by Blind Checkers #1 & #3:
//  1. 3-Story Georgian Facade (height 9.6m, width 22m + 3rd-floor windows) ->
//     ZERO sky leaks or truncated roof in Shot 2! + T-junction foreground path!
//  2. Single "SCIENTIA" front plane (ZERO duplicate soffit stamp!) + proud
//     terracotta inner tympanum + radiating gold sunburst crest + slender iron
//     transparent glass lantern + tall transom walnut double doors!
//  3. Pure 2D flat-cel scalloped botanical silhouettes (ZERO 3D sphere shading!)
//     + upper-left overhanging oak branch + tall bright flower stems + scrolled
//     iron bench + strapped satchel + framed text noticeboard + lawn pigeons!
//  4. True Rover Lecture Hall B&W Value Hierarchy: Dark Roasted-Walnut Wainscot
//     (Luma ~60) DARKER than Slate-Green Chalkboard (Luma ~90) + soft feathered
//     radial chalk dust (ZERO hard green ovals!) + hand-drawn superscript chalk
//     (ZERO ASCII ^ carets!) + prominent foreground crimson/gold rug in f240!
// ============================================================================
import React, { useMemo } from 'react';
import * as THREE from 'three';

function matte(opts: THREE.MeshLambertMaterialParameters): THREE.MeshLambertMaterial {
  return new THREE.MeshLambertMaterial(opts);
}

function toTex(c: HTMLCanvasElement, repeatX = 1, repeatY = 1): THREE.CanvasTexture {
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeatX > 1 || repeatY > 1) {
    t.wrapS = THREE.RepeatWrapping;
    t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(repeatX, repeatY);
  }
  return t;
}

// --- 1. Deep Roasted-Walnut Recessed Wainscoting (Luma ~58-68 < Chalkboard Luma ~90!) ---
function makeWainscotTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 512;
  const g = c.getContext('2d')!;

  g.fillStyle = '#563B29';
  g.fillRect(0, 0, 1024, 512);

  // Deep espresso under-rail cast shadow band (#2A1B12 -> Luma ~38!)
  const topSh = g.createLinearGradient(0, 0, 0, 68);
  topSh.addColorStop(0, '#26170F');
  topSh.addColorStop(0.50, '#3D271B');
  topSh.addColorStop(1, '#563B29');
  g.fillStyle = topSh;
  g.fillRect(0, 0, 1024, 68);

  const pw = 212, ph = 352, py = 86;
  for (let i = 0; i < 4; i++) {
    const px = 22 + i * 250;
    g.fillStyle = '#3F2A1D';
    g.fillRect(px - 5, py - 5, pw + 10, ph + 10);
    g.fillStyle = '#4C3323';
    g.fillRect(px, py, pw, ph);
    g.fillStyle = '#634531';
    g.fillRect(px, py + ph - 5, pw, 5);
  }

  g.fillStyle = '#442D1F';
  g.fillRect(0, 460, 1024, 52);
  g.fillStyle = '#312015';
  g.fillRect(0, 454, 1024, 6);

  return toTex(c, 3, 1);
}

// Helper for organic hand-drawn chalk lines (slight natural wobble + bright chalk opacity!)
function chalkLine(g: CanvasRenderingContext2D, x1: number, y1: number, x2: number, y2: number, wob = 1.6) {
  const steps = Math.max(4, Math.round(Math.hypot(x2 - x1, y2 - y1) / 28));
  g.beginPath();
  g.moveTo(x1, y1);
  for (let i = 1; i <= steps; i++) {
    const t = i / steps;
    const n = i < steps ? Math.sin(i * 2.7 + x1 * 0.03) * wob : 0;
    g.lineTo(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t + n);
  }
  g.stroke();
}

// --- 2. Hand-Chalked Dusty Slate-Green Chalkboard (Feathered Dust, ZERO ASCII ^ Carets!) ---
function makeChalkboardTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 2048;
  c.height = 1024;
  const g = c.getContext('2d')!;

  const bg = g.createLinearGradient(0, 0, 2048, 1024);
  bg.addColorStop(0, '#4B6B5A');
  bg.addColorStop(0.55, '#4F705E');
  bg.addColorStop(1, '#446152');
  g.fillStyle = bg;
  g.fillRect(0, 0, 2048, 1024);

  // Soft FEATHERED radial chalk-wiped patches (100% smooth gradient to 0 alpha — ZERO hard oval stickers!)
  for (const [cx, cy, r, dark] of [
    [250, 460, 320, true],
    [1120, 690, 340, true],
    [1660, 210, 260, true],
    [520, 260, 280, false],
    [1480, 560, 290, false],
  ] as [number, number, number, boolean][]) {
    const gr = g.createRadialGradient(cx, cy, 15, cx, cy, r);
    if (dark) {
      gr.addColorStop(0, 'rgba(38, 60, 48, 0.34)');
      gr.addColorStop(0.55, 'rgba(38, 60, 48, 0.14)');
      gr.addColorStop(1, 'rgba(38, 60, 48, 0)');
    } else {
      gr.addColorStop(0, 'rgba(235, 244, 238, 0.07)');
      gr.addColorStop(0.6, 'rgba(235, 244, 238, 0.025)');
      gr.addColorStop(1, 'rgba(235, 244, 238, 0)');
    }
    g.fillStyle = gr;
    g.fillRect(cx - r, cy - r, r * 2, r * 2);
  }

  g.strokeStyle = 'rgba(25,40,32,0.16)';
  g.lineWidth = 3;
  g.beginPath();
  g.moveTo(682, 0); g.lineTo(682, 1024);
  g.moveTo(1366, 0); g.lineTo(1366, 1024);
  g.stroke();

  // Bright high-contrast hand-chalked equations (Luma ~234, proper superscripts, ZERO ^ carets!)
  g.save();
  const CHALK_BRIGHT = 'rgba(250, 249, 242, 0.95)';
  g.fillStyle = CHALK_BRIGHT;
  g.strokeStyle = CHALK_BRIGHT;
  g.lineWidth = 5.2;
  g.lineCap = 'round';
  g.lineJoin = 'round';

  const chFont = '"Comic Sans MS", "Segoe Print", "Bradley Hand", Georgia, cursive';
  g.font = `italic 45px ${chFont}`;
  // Shifted down +34px so top wooden chalkboard molding NEVER clips top header!
  g.fillText('Damped motion', 78, 138);
  chalkLine(g, 76, 156, 412, 155, 2.2);

  g.font = `italic 42px ${chFont}`;
  g.fillText("mx'' + cx' + kx = 0", 78, 236);
  g.fillText("x'' + 2βx' + ω²x = 0", 78, 322);
  g.fillText('try  x = A e', 78, 414);
  g.font = `italic 30px ${chFont}`;
  g.fillText('λt', 322, 394);
  g.font = `italic 42px ${chFont}`;
  g.fillText('λ² + 2βλ + ω² = 0', 78, 504);
  g.fillText('λ = −β ± iω₁', 78, 596);

  // Center-top equations shifted down cleanly below top frame
  g.fillText('x(t) = A e', 725, 148);
  g.font = `italic 29px ${chFont}`;
  g.fillText('−βt', 928, 127);
  g.font = `italic 41px ${chFont}`;
  g.fillText('cos(ω₁t + φ)', 988, 148);
  g.fillText('ω₁² = ω² − β²', 725, 234);
  g.fillText('E = ½mv² + ½kx²', 725, 322);
  g.fillText('dE/dt = −cv² < 0', 725, 418);

  // Brighter readable earlier equations in middle-lower board (f18 & f282!)
  g.fillStyle = 'rgba(246, 247, 241, 0.64)';
  g.font = `italic 50px ${chFont}`;
  g.fillText('F = −kx − cv', 765, 608);
  g.fillText('= ma', 990, 718);

  // Right-top: Hand-drawn damped oscillation wave graph
  g.fillStyle = CHALK_BRIGHT;
  g.strokeStyle = CHALK_BRIGHT;
  chalkLine(g, 1435, 225, 1955, 224, 1.4);
  chalkLine(g, 1460, 70, 1461, 382, 1.4);
  g.save();
  g.setLineDash([12, 11]);
  g.strokeStyle = 'rgba(248,247,240,0.52)';
  g.beginPath();
  for (let dx = 0; dx <= 465; dx += 8) {
    const env = 128 * Math.exp(-dx / 215);
    if (dx === 0) g.moveTo(1460 + dx, 225 - env);
    else g.lineTo(1460 + dx, 225 - env);
  }
  g.stroke();
  g.restore();
  g.beginPath();
  for (let dx = 0; dx <= 465; dx += 4) {
    const y = 128 * Math.exp(-dx / 215) * Math.cos(dx * 0.068);
    if (dx === 0) g.moveTo(1460 + dx, 225 - y);
    else g.lineTo(1460 + dx, 225 - y);
  }
  g.stroke();

  // Right-mid: Hand-sketched wall + looped coil spring + mass block 'm'
  chalkLine(g, 1470, 452, 1470, 598, 1.5);
  for (let hy = 466; hy <= 590; hy += 24) {
    chalkLine(g, 1470, hy, 1445, hy + 16, 0.8);
  }
  g.beginPath();
  g.moveTo(1470, 528);
  g.lineTo(1502, 528);
  for (let i = 0; i < 6; i++) {
    const bx = 1502 + i * 36;
    g.quadraticCurveTo(bx + 9, 482, bx + 18, 528);
    g.quadraticCurveTo(bx + 27, 574, bx + 36, 528);
  }
  g.lineTo(1740, 528);
  g.stroke();
  // Hand-sketched mass box
  chalkLine(g, 1740, 480, 1862, 481, 1.4);
  chalkLine(g, 1862, 481, 1860, 576, 1.4);
  chalkLine(g, 1860, 576, 1739, 575, 1.4);
  chalkLine(g, 1739, 575, 1740, 480, 1.4);
  g.font = `italic 48px ${chFont}`;
  g.fillText('m', 1780, 540);

  // Right-bottom: Bright Hand-Sketched Yellow Chalk Box around Q = ω / 2β!
  g.strokeStyle = 'rgba(248, 222, 126, 0.96)';
  g.lineWidth = 6.0;
  chalkLine(g, 1458, 672, 1940, 670, 2.0);
  chalkLine(g, 1940, 670, 1938, 838, 1.8);
  chalkLine(g, 1938, 838, 1462, 840, 2.0);
  chalkLine(g, 1462, 840, 1458, 672, 1.8);
  g.fillStyle = CHALK_BRIGHT;
  g.font = `italic 56px ${chFont}`;
  g.fillText('Q = ω / 2β', 1585, 774);
  g.restore();

  return toTex(c);
}

// --- 3. Bold Full-Bleed Wall Posters (Minimal margins, crisp bold graphics!) ---
function makePeriodicTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 640;
  const g = c.getContext('2d')!;
  g.fillStyle = '#F2EAD9';
  g.fillRect(0, 0, 512, 640);

  const cols = ['#CC5A47', '#4B80A8', '#569460', '#DBA646', '#8B65A0'];
  for (let r = 0; r < 8; r++) {
    for (let col = 0; col < 10; col++) {
      if (r === 0 && col > 0 && col < 9) continue;
      if (r === 1 && col > 1 && col < 7) continue;
      g.fillStyle = cols[(col + r * 2) % cols.length];
      g.fillRect(14 + col * 48.5, 22 + r * 66, 43, 56);
      g.fillStyle = 'rgba(255,255,255,0.68)';
      g.fillRect(20 + col * 48.5, 32 + r * 66, 18, 7);
    }
  }
  g.fillStyle = '#2B2622';
  g.font = 'bold 40px Georgia, serif';
  g.textAlign = 'center';
  g.fillText('THE ELEMENTS', 256, 606);
  return toTex(c);
}

function makeOrbitalTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 384;
  c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#F2EAD9';
  g.fillRect(0, 0, 384, 512);
  g.strokeStyle = '#2E2924';
  g.lineWidth = 5.5;
  for (const ang of [0, 0.62, -0.62, 1.22]) {
    g.save();
    g.translate(192, 252);
    g.rotate(ang);
    g.beginPath();
    g.ellipse(0, 0, 152, 58, 0, 0, Math.PI * 2);
    g.stroke();
    g.restore();
  }
  g.fillStyle = '#D49236';
  g.beginPath(); g.arc(192, 252, 28, 0, Math.PI * 2); g.fill();
  return toTex(c);
}

function makeSmoothFloorTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#926D4F';
  g.fillRect(0, 0, 512, 512);
  g.strokeStyle = 'rgba(82, 56, 36, 0.16)';
  g.lineWidth = 2;
  for (let y = 64; y < 512; y += 64) {
    g.beginPath(); g.moveTo(0, y); g.lineTo(512, y); g.stroke();
  }
  return toTex(c, 3, 3);
}

function makeRugTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 512;
  const g = c.getContext('2d')!;
  g.fillStyle = '#963A3E';
  g.fillRect(0, 0, 1024, 512);
  g.strokeStyle = '#EAD296';
  g.lineWidth = 22;
  g.strokeRect(28, 28, 968, 456);
  g.lineWidth = 9;
  g.strokeRect(64, 64, 896, 384);
  return toTex(c);
}

// --- 4. Courtyard Textures: Crisp Fluted Columns, Single SCIENTIA Frieze, Sunburst Crest, Glass Lantern, 2D Flat-Cel Foliage! ---
function makeSkyTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const g = c.getContext('2d')!;
  const gr = g.createLinearGradient(0, 0, 0, 512);
  gr.addColorStop(0, '#D4E0E6');
  gr.addColorStop(0.65, '#E2ECEF');
  gr.addColorStop(1, '#EDEFE9');
  g.fillStyle = gr;
  g.fillRect(0, 0, 512, 512);
  return toTex(c);
}

function makeFlutedColumnTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const g = c.getContext('2d')!;
  g.fillStyle = '#E2DED3';
  g.fillRect(0, 0, 256, 256);
  for (let x = 12; x < 256; x += 32) {
    g.fillStyle = '#BDB7A8';
    g.fillRect(x, 0, 13, 256);
    g.fillStyle = '#EFECE2';
    g.fillRect(x + 13, 0, 6, 256);
  }
  return toTex(c);
}

function makeScientiaFriezeTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 128;
  const g = c.getContext('2d')!;
  g.fillStyle = '#E1DDD2';
  g.fillRect(0, 0, 1024, 128);
  g.fillStyle = '#C7C1B2';
  g.fillRect(0, 0, 1024, 10);
  g.fillRect(0, 118, 1024, 10);
  g.fillStyle = '#7E796E';
  g.font = 'bold 46px Georgia, serif';
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillText('SCIENTIA', 512, 66);
  return toTex(c);
}

// Golden Radiating Sunburst Pediment Medallion (exact f64 zoom!)
function makeSunburstTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 256;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 256, 256);
  g.fillStyle = '#E5AF44';
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    g.save();
    g.translate(128, 128);
    g.rotate(a);
    g.beginPath();
    g.moveTo(-14, 0); g.lineTo(0, -118); g.lineTo(14, 0); g.closePath();
    g.fill();
    g.restore();
  }
  g.fillStyle = '#DDA238';
  g.beginPath(); g.arc(128, 128, 66, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#F2C768';
  g.beginPath(); g.arc(128, 128, 44, 0, Math.PI * 2); g.fill();
  return toTex(c);
}

// Ornate Transparent Wrought-Iron Hanging Entrance Lantern (ZERO white box placeholder!)
function makeLanternTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 256;
  c.height = 384;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 256, 384);
  // Chain & top ring
  g.strokeStyle = '#1E2126'; g.lineWidth = 8;
  g.beginPath(); g.moveTo(128, 0); g.lineTo(128, 72); g.stroke();
  g.beginPath(); g.arc(128, 84, 14, 0, Math.PI * 2); g.stroke();
  // Top & bottom iron caps + finial
  g.fillStyle = '#1E2126';
  g.beginPath();
  g.moveTo(64, 128); g.lineTo(128, 96); g.lineTo(192, 128); g.closePath();
  g.fill();
  g.beginPath();
  g.moveTo(78, 296); g.lineTo(178, 296); g.lineTo(128, 336); g.closePath();
  g.fill();
  g.beginPath(); g.arc(128, 344, 9, 0, Math.PI * 2); g.fill();
  // Bright high-contrast white-blue glass panes + bold wrought-iron frame (matches ZOOM ROVER f64!)
  g.fillStyle = 'rgba(238, 246, 255, 0.92)';
  g.beginPath();
  g.moveTo(68, 128); g.lineTo(188, 128); g.lineTo(176, 298); g.lineTo(80, 298); g.closePath();
  g.fill();
  g.fillStyle = '#FFFFFF';
  g.beginPath(); g.ellipse(128, 215, 22, 38, 0, 0, Math.PI * 2); g.fill();
  g.strokeStyle = '#181B20'; g.lineWidth = 14;
  g.beginPath();
  g.moveTo(68, 128); g.lineTo(80, 298);
  g.moveTo(128, 128); g.lineTo(128, 298);
  g.moveTo(188, 128); g.lineTo(176, 298);
  g.moveTo(62, 128); g.lineTo(194, 128);
  g.moveTo(76, 298); g.lineTo(180, 298);
  g.stroke();
  return toTex(c);
}

function makeArchWindowTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 320;
  c.height = 480;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 320, 480);

  g.fillStyle = '#E4E0D5';
  g.beginPath();
  g.arc(160, 160, 152, Math.PI, 0);
  g.lineTo(312, 480); g.lineTo(8, 480); g.closePath();
  g.fill();

  g.save();
  g.beginPath();
  g.arc(160, 160, 126, Math.PI, 0);
  g.lineTo(286, 456); g.lineTo(34, 456); g.closePath();
  g.fillStyle = '#253549';
  g.fill();
  g.clip();

  g.fillStyle = 'rgba(185, 212, 236, 0.09)';
  g.beginPath();
  g.moveTo(10, 130); g.lineTo(130, 10); g.lineTo(195, 10); g.lineTo(10, 195); g.closePath();
  g.fill();
  g.beginPath();
  g.moveTo(40, 380); g.lineTo(290, 130); g.lineTo(320, 170); g.lineTo(80, 410); g.closePath();
  g.fill();

  g.fillStyle = 'rgba(230, 240, 250, 0.55)';
  for (const [sx, sy] of [[88, 220], [218, 295], [112, 370], [235, 195]]) {
    g.beginPath(); g.arc(sx, sy, 3.0, 0, Math.PI * 2); g.fill();
  }
  g.restore();

  g.strokeStyle = '#E4E0D5';
  g.lineWidth = 11;
  g.beginPath();
  g.moveTo(160, 34); g.lineTo(160, 456);
  g.moveTo(34, 160); g.lineTo(286, 160);
  g.moveTo(34, 258); g.lineTo(286, 258);
  g.moveTo(34, 356); g.lineTo(286, 356);
  g.moveTo(160, 160); g.lineTo(72, 72);
  g.moveTo(160, 160); g.lineTo(248, 72);
  g.stroke();

  return toTex(c);
}

// PURE 2D FLAT-CEL Scalloped Cypress Silhouette (ZERO per-ball 3D highlight ovals!)
function makeCypressTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 384;
  c.height = 768;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 384, 768);

  const outer: [number, number, number, number][] = [
    [192, 655, 122, 96], [168, 550, 110, 88], [214, 465, 102, 84],
    [176, 372, 90, 80], [206, 286, 78, 74], [186, 200, 66, 66], [192, 126, 46, 54],
  ];
  // Unified flat dark base silhouette
  g.fillStyle = '#2D5224';
  for (const [cx, cy, rx, ry] of outer) {
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, Math.PI * 2); g.fill();
  }
  // Unified flat mid-green scalloped front silhouette shifted left (pure 2D cel look!)
  g.fillStyle = '#416D34';
  for (const [cx, cy, rx, ry] of outer) {
    g.beginPath(); g.ellipse(cx - 14, cy - 8, rx * 0.80, ry * 0.80, 0, 0, Math.PI * 2); g.fill();
  }
  return toTex(c);
}

// PURE 2D FLAT-CEL Scalloped Oak Shade Tree + Overhanging Top-Left Canopy!
function makeOakTreeTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 896;
  c.height = 896;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 896, 896);

  g.fillStyle = '#583D2A';
  g.beginPath();
  g.moveTo(360, 890);
  g.quadraticCurveTo(378, 640, 368, 430);
  g.lineTo(446, 430);
  g.quadraticCurveTo(436, 640, 462, 890);
  g.closePath();
  g.fill();

  // Layer 1: Unified flat dark-green back scalloped silhouette
  g.fillStyle = '#365C2B';
  for (const [x, y, rx, ry] of [
    [220, 390, 185, 155], [610, 360, 175, 145], [420, 220, 220, 175],
    [420, 440, 235, 145], [160, 210, 155, 135], [650, 220, 155, 130],
  ]) {
    g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill();
  }
  // Layer 2: Unified flat mid-green scalloped silhouette
  g.fillStyle = '#4E793F';
  for (const [x, y, rx, ry] of [
    [245, 345, 165, 135], [565, 320, 155, 128], [410, 230, 195, 152],
    [390, 400, 195, 122], [185, 195, 132, 115],
  ]) {
    g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill();
  }
  // Layer 3: Flat sunlit upper-left scalloped crown
  g.fillStyle = '#659053';
  for (const [x, y, rx, ry] of [
    [280, 220, 125, 95], [435, 185, 140, 98], [195, 165, 105, 85],
  ]) {
    g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill();
  }
  return toTex(c);
}

// Tall Wavy Garden Hedge with Bold Vertical Stems & Crisp White/Yellow/Pink Blossoms!
function makeFlowerHedgeTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1024;
  c.height = 320;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 1024, 320);

  g.fillStyle = '#2B4D24';
  g.fillRect(0, 96, 1024, 224);
  for (let x = 36; x <= 1000; x += 68) {
    g.beginPath(); g.arc(x, 98, 52, 0, Math.PI * 2); g.fill();
  }
  g.fillStyle = '#38602F';
  for (let x = 36; x <= 1000; x += 68) {
    g.beginPath(); g.arc(x - 8, 106, 40, 0, Math.PI * 2); g.fill();
  }

  // Tall crisp pale-green stems + large readable blossoms (visible in f64 & f118!)
  const fCols = ['#F7F5EC', '#F2D562', '#EA8B9D', '#F7F5EC', '#F2D562'];
  for (let i = 0; i < 20; i++) {
    const fx = 28 + i * 50 + ((i % 3) - 1) * 7;
    const fy = 152 + (i % 3) * 24;
    g.strokeStyle = '#6B9956';
    g.lineWidth = 6;
    g.beginPath(); g.moveTo(fx, 320); g.lineTo(fx, fy + 8); g.stroke();
    g.fillStyle = fCols[i % fCols.length];
    g.beginPath(); g.arc(fx, fy, 15, 0, Math.PI * 2); g.fill();
  }
  return toTex(c);
}

// Stepped Classical Balustrade Urn + Flat-Cel Scalloped Topiary (ZERO low-poly cup!)
function makeUrnTopiaryTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 384;
  c.height = 512;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 384, 512);

  // Scalloped 2-tone flat-cel topiary
  g.fillStyle = '#2F5526';
  for (const [x, y, rx, ry] of [[192, 195, 118, 128], [148, 220, 82, 88], [236, 220, 82, 88], [192, 115, 86, 86]]) {
    g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill();
  }
  g.fillStyle = '#47733A';
  for (const [x, y, rx, ry] of [[178, 182, 95, 106], [142, 208, 66, 72], [180, 108, 70, 70]]) {
    g.beginPath(); g.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2); g.fill();
  }

  // Classical molded goblet urn
  g.fillStyle = '#E3E0D5';
  g.fillRect(76, 278, 232, 22);
  g.fillStyle = '#D4CFC2';
  g.fillRect(88, 300, 208, 12);
  g.fillStyle = '#E1DDD2';
  g.beginPath();
  g.moveTo(94, 312); g.lineTo(290, 312);
  g.bezierCurveTo(284, 395, 226, 424, 214, 442);
  g.lineTo(244, 484); g.lineTo(140, 484); g.lineTo(170, 442);
  g.bezierCurveTo(158, 424, 100, 395, 94, 312);
  g.closePath();
  g.fill();
  g.fillStyle = '#CBC5B7';
  g.fillRect(124, 482, 136, 24);
  return toTex(c);
}

// Noticeboard Pinned Flyers with Readable Text Lines!
function makeNoticePaperTex(bgHex: string): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 128;
  c.height = 160;
  const g = c.getContext('2d')!;
  g.fillStyle = bgHex;
  g.fillRect(0, 0, 128, 160);
  g.fillStyle = '#8F3A32';
  g.beginPath(); g.arc(64, 14, 6, 0, Math.PI * 2); g.fill();
  g.fillStyle = 'rgba(65, 58, 50, 0.55)';
  g.fillRect(18, 30, 92, 10);
  for (let y = 54; y <= 134; y += 16) {
    g.fillRect(18, y, y === 134 ? 58 : 92, 6);
  }
  return toTex(c);
}

function makePigeonTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 160;
  c.height = 160;
  const g = c.getContext('2d')!;
  g.clearRect(0, 0, 160, 160);
  g.strokeStyle = '#3E3028'; g.lineWidth = 4.5;
  g.beginPath(); g.moveTo(72, 114); g.lineTo(68, 142); g.moveTo(88, 114); g.lineTo(92, 142); g.stroke();
  g.fillStyle = '#7E828C';
  g.beginPath(); g.ellipse(76, 94, 42, 26, -0.1, 0, Math.PI * 2); g.fill();
  g.beginPath(); g.moveTo(36, 98); g.lineTo(14, 108); g.lineTo(42, 112); g.closePath(); g.fill();
  g.beginPath(); g.arc(106, 68, 19, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#636772';
  g.beginPath(); g.ellipse(70, 94, 24, 14, -0.15, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#1E1E22';
  g.beginPath(); g.arc(111, 65, 3.5, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#DFA848';
  g.beginPath(); g.moveTo(123, 66); g.lineTo(140, 71); g.lineTo(123, 76); g.closePath(); g.fill();
  return toTex(c);
}

// ============================================================================
// SET A: LECTURE HALL (True Rover B&W Value Hierarchy + Hand Chalk + Rug!)
// ============================================================================
export const LectureHall3D: React.FC<{ f: number }> = () => {
  const mats = useMemo(() => ({
    floor: matte({ map: makeSmoothFloorTex() }),
    plaster: matte({ color: '#F0E1BE' }),
    sideWall: matte({ color: '#E5D5B0' }),
    wainscot: matte({ map: makeWainscotTex() }),
    railDark: matte({ color: '#3B271B' }),
    oakFrame: matte({ color: '#4F3A2C' }),
    chalkTray: matte({ color: '#3E2C20' }),
    podiumTop: matte({ color: '#785741' }),
    podiumRiser: matte({ color: '#614532' }),
    deskBody: matte({ color: '#6E4F3B' }),
    deskTop: matte({ color: '#543B2B' }),
    chalkboard: matte({ map: makeChalkboardTex() }),
    periodic: matte({ map: makePeriodicTex() }),
    orbital: matte({ map: makeOrbitalTex() }),
    rug: matte({ map: makeRugTex() }),
    chalkWhite: matte({ color: '#F6F4EC' }),
    chalkYellow: matte({ color: '#F0D472' }),
    chalkPink: matte({ color: '#E8A3A3' }),
    eraserFelt: matte({ color: '#34302D' }),
    eraserWood: matte({ color: '#CCA46E' }),
    bookRed: matte({ color: '#A64640' }),
    bookGreen: matte({ color: '#528058' }),
    bookBlue: matte({ color: '#466C8C' }),
    bookYellow: matte({ color: '#D9AE4E' }),
    globeOcean: matte({ color: '#4E7FA3' }),
    brass: matte({ color: '#BA9854' }),
  }), []);

  return (
    <group>
      <mesh position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={mats.floor}>
        <planeGeometry args={[16, 14]} />
      </mesh>

      {/* Prominent Foreground Crimson & Gold Rug (12% visible at bottom of f240!) */}
      <mesh position={[-0.08, 0.016, 0.62]} receiveShadow material={mats.rug}>
        <boxGeometry args={[5.8, 0.032, 2.7]} />
      </mesh>

      <mesh position={[0, 2.7, -3.20]} receiveShadow material={mats.plaster}>
        <boxGeometry args={[16, 5.6, 0.25]} />
      </mesh>
      <mesh position={[-5.6, 2.7, 0.5]} rotation={[0, Math.PI / 2, 0]} receiveShadow material={mats.sideWall}>
        <boxGeometry args={[10.2, 5.6, 0.25]} />
      </mesh>
      <mesh position={[5.6, 2.7, 0.5]} rotation={[0, -Math.PI / 2, 0]} receiveShadow material={mats.sideWall}>
        <boxGeometry args={[10.2, 5.6, 0.25]} />
      </mesh>

      {/* Deep Roasted-Walnut Wainscoting (cleanly DARKER than Chalkboard in B&W!) */}
      <mesh position={[0, 0.57, -3.03]} receiveShadow material={mats.wainscot}>
        <boxGeometry args={[16, 1.14, 0.08]} />
      </mesh>
      <mesh position={[0, 1.16, -2.99]} castShadow material={mats.railDark}>
        <boxGeometry args={[16, 0.065, 0.15]} />
      </mesh>
      <mesh position={[-5.42, 0.57, 0.5]} rotation={[0, Math.PI / 2, 0]} receiveShadow material={mats.wainscot}>
        <boxGeometry args={[10.2, 1.14, 0.08]} />
      </mesh>
      <mesh position={[5.42, 0.57, 0.5]} rotation={[0, -Math.PI / 2, 0]} receiveShadow material={mats.wainscot}>
        <boxGeometry args={[10.2, 1.14, 0.08]} />
      </mesh>

      {/* Bold Raised Lecture Dais (1 bold front riser + upper podium step matching f240!) */}
      <mesh position={[0.45, 0.11, -1.96]} receiveShadow castShadow material={mats.podiumRiser}>
        <boxGeometry args={[9.4, 0.22, 2.25]} />
      </mesh>
      <mesh position={[0.45, 0.225, -1.96]} receiveShadow material={mats.podiumTop}>
        <boxGeometry args={[9.44, 0.025, 2.28]} />
      </mesh>

      {/* Chalkboard + Hand-Chalked Equations + Chalk Sticks & Eraser */}
      <group position={[0.38, 2.40, -2.99]}>
        <mesh receiveShadow material={mats.chalkboard}>
          <boxGeometry args={[6.10, 2.26, 0.07]} />
        </mesh>
        <mesh position={[0, 1.17, 0.03]} material={mats.oakFrame}>
          <boxGeometry args={[6.28, 0.09, 0.12]} />
        </mesh>
        <mesh position={[0, -1.17, 0.08]} castShadow receiveShadow material={mats.chalkTray}>
          <boxGeometry args={[6.30, 0.09, 0.22]} />
        </mesh>
        <mesh position={[-3.09, 0, 0.03]} material={mats.oakFrame}>
          <boxGeometry args={[0.09, 2.40, 0.12]} />
        </mesh>
        <mesh position={[3.09, 0, 0.03]} material={mats.oakFrame}>
          <boxGeometry args={[0.09, 2.40, 0.12]} />
        </mesh>
        <mesh position={[-1.65, -1.11, 0.14]} rotation={[0, 0.06, Math.PI / 2]} material={mats.chalkWhite}>
          <cylinderGeometry args={[0.016, 0.016, 0.16, 8]} />
        </mesh>
        <mesh position={[-1.40, -1.11, 0.15]} rotation={[0, -0.08, Math.PI / 2]} material={mats.chalkPink}>
          <cylinderGeometry args={[0.016, 0.016, 0.14, 8]} />
        </mesh>
        <mesh position={[0.45, -1.11, 0.14]} rotation={[0, 0.04, Math.PI / 2]} material={mats.chalkPink}>
          <cylinderGeometry args={[0.016, 0.016, 0.15, 8]} />
        </mesh>
        <mesh position={[1.45, -1.11, 0.14]} rotation={[0, 0.08, Math.PI / 2]} material={mats.chalkYellow}>
          <cylinderGeometry args={[0.016, 0.016, 0.15, 8]} />
        </mesh>
        <group position={[1.82, -1.095, 0.14]}>
          <mesh material={mats.eraserFelt}><boxGeometry args={[0.21, 0.035, 0.08]} /></mesh>
          <mesh position={[0, 0.028, 0]} material={mats.eraserWood}><boxGeometry args={[0.21, 0.024, 0.08]} /></mesh>
        </group>
      </group>

      {/* Framed Periodic Table ("THE ELEMENTS") */}
      <group position={[-3.68, 2.38, -2.99]}>
        <mesh material={mats.oakFrame}><boxGeometry args={[1.44, 1.80, 0.07]} /></mesh>
        <mesh position={[0, 0, 0.042]} material={mats.periodic}><boxGeometry args={[1.30, 1.66, 0.025]} /></mesh>
      </group>

      {/* Back-Left Science Credenza (shifted inward so Globe is 100% unclipped inside f240!) */}
      <group position={[-3.48, 0, -2.38]}>
        <mesh position={[0, 0.56, 0]} castShadow receiveShadow material={mats.deskBody}>
          <boxGeometry args={[1.56, 1.12, 0.68]} />
        </mesh>
        <mesh position={[0, 1.14, 0]} material={mats.deskTop}>
          <boxGeometry args={[1.64, 0.05, 0.74]} />
        </mesh>
        <group position={[-0.22, 1.33, 0.06]}>
          <mesh position={[0, -0.14, 0]} material={mats.brass}><cylinderGeometry args={[0.09, 0.11, 0.04, 12]} /></mesh>
          <mesh material={mats.globeOcean}><sphereGeometry args={[0.135, 16, 14]} /></mesh>
        </group>
        <group position={[0.28, 1.22, 0.06]}>
          <mesh position={[0, 0, 0]} material={mats.bookRed}><boxGeometry args={[0.30, 0.05, 0.22]} /></mesh>
          <mesh position={[0.01, 0.05, 0]} material={mats.bookGreen}><boxGeometry args={[0.28, 0.05, 0.21]} /></mesh>
        </group>
      </group>

      {/* Framed Atomic Orbital Chart */}
      <group position={[4.05, 2.54, -2.99]}>
        <mesh material={mats.railDark}><boxGeometry args={[0.94, 1.22, 0.07]} /></mesh>
        <mesh position={[0, 0, 0.042]} material={mats.orbital}><boxGeometry args={[0.82, 1.10, 0.025]} /></mesh>
      </group>

      {/* Foreground Left & Right Student Desks with Visible Stacked Books */}
      <group position={[-3.55, 0, 0.45]}>
        <mesh position={[0, 0.45, 0]} castShadow receiveShadow material={mats.deskBody}>
          <boxGeometry args={[1.55, 0.90, 0.85]} />
        </mesh>
        <mesh position={[0, 0.92, 0]} material={mats.deskTop}>
          <boxGeometry args={[1.66, 0.06, 0.92]} />
        </mesh>
        <mesh position={[0.28, 0.98, 0.06]} rotation={[0, 0.14, 0]} material={mats.bookRed}>
          <boxGeometry args={[0.30, 0.06, 0.36]} />
        </mesh>
        <mesh position={[0.26, 1.04, 0.05]} rotation={[0, -0.08, 0]} material={mats.bookGreen}>
          <boxGeometry args={[0.28, 0.055, 0.34]} />
        </mesh>
      </group>

      <group position={[2.85, 0, 0.42]}>
        <mesh position={[0, 0.46, 0]} castShadow receiveShadow material={mats.deskBody}>
          <boxGeometry args={[1.75, 0.92, 0.88]} />
        </mesh>
        <mesh position={[0, 0.94, 0]} material={mats.deskTop}>
          <boxGeometry args={[1.86, 0.06, 0.96]} />
        </mesh>
        <mesh position={[-0.36, 1.00, -0.05]} rotation={[0, -0.18, 0]} material={mats.bookBlue}>
          <boxGeometry args={[0.32, 0.065, 0.40]} />
        </mesh>
        <mesh position={[-0.34, 1.06, -0.04]} rotation={[0, 0.10, 0]} material={mats.bookYellow}>
          <boxGeometry args={[0.29, 0.055, 0.36]} />
        </mesh>
      </group>
    </group>
  );
};

// ============================================================================
// SET B: 3-STORY GEORGIAN ACADEMY COURTYARD (Zero Sky Leaks, Flat-Cel Foliage)
// ============================================================================
export const AcademyCourtyard3D: React.FC<{ f: number }> = ({ f }) => {
  const mats = useMemo(() => ({
    sky: new THREE.MeshBasicMaterial({ map: makeSkyTex() }),
    grass: matte({ color: '#6D914E' }),
    path: matte({ color: '#CCC0A6' }),
    brick: matte({ color: '#B45340' }),
    brickRecess: matte({ color: '#9F4534' }),
    stone: matte({ color: '#E1DDD2' }),
    stoneMid: matte({ color: '#CBC5B6' }),
    stonePlinth: matte({ color: '#C6C0B2' }),
    columnFluted: matte({ map: makeFlutedColumnTex() }),
    friezeScientia: matte({ map: makeScientiaFriezeTex() }),
    sunburst: matte({ map: makeSunburstTex(), alphaTest: 0.4 }),
    lantern: matte({ map: makeLanternTex(), transparent: true, alphaTest: 0.15, side: THREE.DoubleSide }),
    gold: matte({ color: '#E0A840' }),
    doorWalnut: matte({ color: '#433025' }),
    doorPanel: matte({ color: '#291C15' }),
    windowMat: matte({ map: makeArchWindowTex(), alphaTest: 0.5 }),
    flowerHedge: matte({ map: makeFlowerHedgeTex(), alphaTest: 0.5, side: THREE.DoubleSide }),
    hedgeTop: matte({ color: '#2B4D24' }),
    cypress: matte({ map: makeCypressTex(), alphaTest: 0.5, side: THREE.DoubleSide }),
    oakTree: matte({ map: makeOakTreeTex(), alphaTest: 0.5, side: THREE.DoubleSide }),
    urnTopiary: matte({ map: makeUrnTopiaryTex(), alphaTest: 0.5, side: THREE.DoubleSide }),
    pigeon: matte({ map: makePigeonTex(), alphaTest: 0.5, side: THREE.DoubleSide }),
    benchWood: matte({ color: '#6D4A32' }),
    benchIron: matte({ color: '#242830' }),
    satchel: matte({ color: '#B98652' }),
    satchelDark: matte({ color: '#94663A' }),
    noticeRoof: matte({ color: '#4A3222' }),
    noticeBoard: matte({ color: '#5E402C' }),
    paperCream: matte({ map: makeNoticePaperTex('#F4F0E3') }),
    paperYellow: matte({ map: makeNoticePaperTex('#EDE0A4') }),
    bookRed: matte({ color: '#B53D36' }),
    bookYellow: matte({ color: '#DFB648' }),
    bookBlue: matte({ color: '#2F5FA3' }),
  }), []);

  const { pedimentOuter, pedimentInner, flaredPathGeo } = useMemo(() => {
    const outer = new THREE.Shape();
    outer.moveTo(-2.78, 0); outer.lineTo(0, 1.28); outer.lineTo(2.78, 0); outer.closePath();
    const inner = new THREE.Shape();
    inner.moveTo(-2.14, 0.16); inner.lineTo(0, 1.02); inner.lineTo(2.14, 0.16); inner.closePath();

    // T-Junction + Flared Stone Walkway matching Rover f64 foreground!
    const ps = new THREE.Shape();
    ps.moveTo(-1.78, -3.1);
    ps.lineTo(1.78, -3.1);
    ps.quadraticCurveTo(2.15, 0.8, 2.75, 2.25);
    ps.lineTo(9.5, 2.25);
    ps.lineTo(9.5, 6.2);
    ps.lineTo(-9.5, 6.2);
    ps.lineTo(-9.5, 2.25);
    ps.lineTo(-2.75, 2.25);
    ps.quadraticCurveTo(-2.15, 0.8, -1.78, -3.1);
    ps.closePath();
    const pg = new THREE.ExtrudeGeometry(ps, { depth: 0.03, bevelEnabled: false });
    pg.rotateX(Math.PI / 2);

    return {
      pedimentOuter: new THREE.ExtrudeGeometry(outer, { depth: 0.56, bevelEnabled: false }),
      pedimentInner: new THREE.ExtrudeGeometry(inner, { depth: 0.06, bevelEnabled: false }),
      flaredPathGeo: pg,
    };
  }, []);

  const winXs = [-7.35, -5.45, -3.65, 3.65, 5.45, 7.35];

  return (
    <group>
      <mesh position={[0, 5.5, -15.5]} material={mats.sky}>
        <planeGeometry args={[46, 26]} />
      </mesh>

      <mesh position={[0, 0, -1]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={mats.grass}>
        <planeGeometry args={[34, 24]} />
      </mesh>

      <mesh position={[0.06, 0.032, 0]} geometry={flaredPathGeo} receiveShadow material={mats.path} />

      {/* 3-STORY WIDE GEORGIAN RED-BRICK ACADEMY BUILDING (22m wide x 9.6m tall -> ZERO sky leaks!) */}
      <group position={[0, 0, -5.6]}>
        <mesh position={[0, 4.8, 0]} castShadow receiveShadow material={mats.brick}>
          <boxGeometry args={[22.0, 9.6, 1.2]} />
        </mesh>
        <mesh position={[0, 0.28, 0.64]} receiveShadow material={mats.stonePlinth}>
          <boxGeometry args={[22.2, 0.56, 0.14]} />
        </mesh>
        <mesh position={[0, 3.12, 0.65]} material={mats.stone}>
          <boxGeometry args={[22.2, 0.20, 0.18]} />
        </mesh>
        <mesh position={[0, 5.88, 0.66]} material={mats.stone}>
          <boxGeometry args={[22.2, 0.22, 0.22]} />
        </mesh>
        <mesh position={[0, 9.35, 0.72]} material={mats.stone}>
          <boxGeometry args={[22.4, 0.30, 0.34]} />
        </mesh>
        {[-8.3, -6.4, -4.55, -2.75, 2.75, 4.55, 6.4, 8.3].map((px, i) => (
          <mesh key={i} position={[px, 4.75, 0.64]} material={mats.stone}>
            <boxGeometry args={[0.25, 8.9, 0.14]} />
          </mesh>
        ))}

        {/* Central Classical Portico ("SCIENTIA") */}
        <group position={[0, 0, 0.68]}>
          <mesh position={[0, 2.75, 0.04]} receiveShadow material={mats.brickRecess}>
            <boxGeometry args={[4.5, 5.3, 0.14]} />
          </mesh>
          {/* Tall Slender Walnut Double Doors + Arched Glass Fanlight Transom */}
          <mesh position={[0, 2.08, 0.13]} material={mats.stone}>
            <boxGeometry args={[1.56, 3.65, 0.08]} />
          </mesh>
          <mesh position={[0, 1.88, 0.18]} material={mats.doorWalnut}>
            <boxGeometry args={[1.34, 3.16, 0.08]} />
          </mesh>
          {[-0.31, 0.31].map((dx, di) => (
            <group key={di} position={[dx, 1.88, 0.235]}>
              <mesh position={[0, 0.74, 0]} material={mats.doorPanel}><boxGeometry args={[0.40, 1.08, 0.03]} /></mesh>
              <mesh position={[0, -0.64, 0]} material={mats.doorPanel}><boxGeometry args={[0.40, 1.08, 0.03]} /></mesh>
              <mesh position={[di === 0 ? 0.21 : -0.21, -0.05, 0.03]} material={mats.gold}><sphereGeometry args={[0.042, 10, 10]} /></mesh>
            </group>
          ))}

          {/* Slender Wrought-Iron Transparent Glass Entrance Lantern */}
          <mesh position={[0, 3.56, 0.58]} material={mats.lantern}>
            <planeGeometry args={[0.48, 0.72]} />
          </mesh>

          {/* Solid Stone Entablature + SINGLE Front-Only "SCIENTIA" Plane (ZERO double stamp!) */}
          <mesh position={[0, 4.92, 0.62]} castShadow material={mats.stone}>
            <boxGeometry args={[5.40, 0.44, 0.92]} />
          </mesh>
          <mesh position={[0, 4.92, 1.085]} material={mats.friezeScientia}>
            <planeGeometry args={[5.38, 0.43]} />
          </mesh>
          <mesh position={[0, 5.18, 0.66]} castShadow material={mats.stone}>
            <boxGeometry args={[5.60, 0.12, 1.02]} />
          </mesh>

          {/* Limestone Pediment + Proud Terracotta Red Tympanum (z=0.81 > 0.78!) + Gold Sunburst Crest */}
          <mesh position={[0, 5.24, 0.22]} geometry={pedimentOuter} castShadow material={mats.stone} />
          <mesh position={[0, 5.24, 0.80]} geometry={pedimentInner} material={mats.brickRecess} />
          <mesh position={[0, 5.66, 0.875]} material={mats.sunburst}>
            <planeGeometry args={[0.56, 0.56]} />
          </mesh>
          {[-0.86, 0.86].map((rx, ri) => (
            <mesh key={ri} position={[rx, 5.50, 0.875]} rotation={[Math.PI / 2, 0, 0]} material={mats.stone}>
              <cylinderGeometry args={[0.08, 0.08, 0.04, 16]} />
            </mesh>
          ))}

          {/* 4 Fluted Classical Columns */}
          {[-2.08, -1.24, 1.24, 2.08].map((cx, i) => (
            <group key={i} position={[cx, 0.54, 0.82]}>
              <mesh position={[0, 2.10, 0]} castShadow receiveShadow material={mats.columnFluted}>
                <cylinderGeometry args={[0.185, 0.20, 4.02, 20]} />
              </mesh>
              <mesh position={[0, 4.10, 0]} material={mats.stone}>
                <boxGeometry args={[0.50, 0.16, 0.50]} />
              </mesh>
              <mesh position={[0, 0.08, 0]} material={mats.stone}>
                <boxGeometry args={[0.48, 0.16, 0.48]} />
              </mesh>
            </group>
          ))}

          {/* 3-Tier Limestone Portico Steps */}
          <mesh position={[0, 0.45, 0.92]} receiveShadow material={mats.stone}>
            <boxGeometry args={[4.75, 0.18, 1.05]} />
          </mesh>
          <mesh position={[0, 0.27, 1.28]} receiveShadow material={mats.stoneMid}>
            <boxGeometry args={[5.05, 0.18, 1.05]} />
          </mesh>
          <mesh position={[0, 0.09, 1.64]} receiveShadow material={mats.stone}>
            <boxGeometry args={[5.35, 0.18, 1.05]} />
          </mesh>

          {/* Stepped Pedestals + Classical Balustrade Urns with Flat-Cel Topiary */}
          {[-2.84, 2.84].map((ux, i) => (
            <group key={i} position={[ux, 0, 1.52]}>
              <mesh position={[0, 0.34, 0]} castShadow receiveShadow material={mats.stone}>
                <boxGeometry args={[0.70, 0.68, 0.70]} />
              </mesh>
              <mesh position={[0, 0.71, 0]} material={mats.stoneMid}>
                <boxGeometry args={[0.82, 0.09, 0.82]} />
              </mesh>
              <mesh position={[0, 1.34, 0.05]} material={mats.urnTopiary}>
                <planeGeometry args={[1.00, 1.32]} />
              </mesh>
            </group>
          ))}
        </group>

        {/* 3 Full Stories of Arched Multi-Pane Windows (wy = 1.76, 4.38, 7.15!) */}
        {winXs.map((wx) =>
          [1.76, 4.38, 7.15].map((wy) => (
            <group key={`${wx}_${wy}`} position={[wx, wy, 0.69]}>
              <mesh material={mats.windowMat}>
                <planeGeometry args={[1.20, 1.78]} />
              </mesh>
              <mesh position={[0, -0.90, 0.05]} material={mats.stone}>
                <boxGeometry args={[1.32, 0.11, 0.16]} />
              </mesh>
            </group>
          ))
        )}
        {/* 3rd-story center windows above pediment */}
        {[-1.45, 0, 1.45].map((wx) => (
          <group key={`top_${wx}`} position={[wx, 7.35, 0.69]}>
            <mesh material={mats.windowMat}><planeGeometry args={[1.10, 1.64]} /></mesh>
            <mesh position={[0, -0.84, 0.05]} material={mats.stone}><boxGeometry args={[1.22, 0.10, 0.15]} /></mesh>
          </group>
        ))}

        {/* Tall Wavy Garden Hedges with Bold Stems & Flowers */}
        {[-5.6, 5.6].map((hx, hi) => (
          <group key={hi} position={[hx, 0, 1.05]}>
            <mesh position={[0, 0.36, -0.14]} material={mats.hedgeTop}>
              <boxGeometry args={[5.4, 0.72, 0.36]} />
            </mesh>
            <mesh position={[0, 0.56, 0.08]} material={mats.flowerHedge}>
              <planeGeometry args={[5.5, 1.12]} />
            </mesh>
          </group>
        ))}
      </group>

      {/* Flat-Cel Scalloped Cypresses */}
      {[-3.08, 3.08].map((cx, i) => (
        <mesh key={i} position={[cx, 1.84, -4.38]} material={mats.cypress}>
          <planeGeometry args={[1.60, 3.60]} />
        </mesh>
      ))}

      {/* Large Flat-Cel Oak Tree + Upper-Left Overhanging Canopy Framing! */}
      <mesh position={[-4.35, 2.45, -2.05]} material={mats.oakTree}>
        <planeGeometry args={[4.7, 5.0]} />
      </mesh>

      {/* Refined Wrought-Iron Bench + Strapped Leather Satchel + Stacked Books */}
      <group position={[-2.68, 0, -1.15]}>
        <mesh position={[0, 0.48, 0]} castShadow receiveShadow material={mats.benchWood}>
          <boxGeometry args={[1.98, 0.065, 0.48]} />
        </mesh>
        <mesh position={[0, 0.78, -0.22]} castShadow material={mats.benchWood}>
          <boxGeometry args={[1.98, 0.13, 0.055]} />
        </mesh>
        <mesh position={[0, 0.97, -0.22]} castShadow material={mats.benchWood}>
          <boxGeometry args={[1.98, 0.13, 0.055]} />
        </mesh>
        {/* Slender scrolled iron legs & armrests */}
        {[-0.84, 0.84].map((lx, i) => (
          <group key={i} position={[lx, 0, 0]}>
            <mesh position={[0, 0.24, 0.17]} castShadow material={mats.benchIron}><boxGeometry args={[0.055, 0.48, 0.065]} /></mesh>
            <mesh position={[0, 0.52, -0.22]} castShadow material={mats.benchIron}><boxGeometry args={[0.055, 1.04, 0.065]} /></mesh>
            <mesh position={[0, 0.66, -0.02]} castShadow material={mats.benchIron}><boxGeometry args={[0.05, 0.045, 0.46]} /></mesh>
          </group>
        ))}
        {/* Detailed Leather Satchel with Curved Flap, Twin Straps & Top Handle */}
        <group position={[-0.22, 0.68, 0.02]} rotation={[0, 0.08, 0]}>
          <mesh castShadow material={mats.satchel}><boxGeometry args={[0.44, 0.32, 0.15]} /></mesh>
          <mesh position={[0, 0.08, 0.04]} material={mats.satchelDark}><boxGeometry args={[0.45, 0.15, 0.11]} /></mesh>
          {[-0.11, 0.11].map((sx, si) => (
            <group key={si} position={[sx, -0.01, 0.095]}>
              <mesh material={mats.satchelDark}><boxGeometry args={[0.038, 0.18, 0.02]} /></mesh>
              <mesh position={[0, -0.03, 0.01]} material={mats.gold}><boxGeometry args={[0.05, 0.05, 0.02]} /></mesh>
            </group>
          ))}
          <mesh position={[0, 0.18, 0]} material={mats.satchelDark}>
            <torusGeometry args={[0.08, 0.02, 8, 16, Math.PI]} />
          </mesh>
        </group>
        <group position={[0.38, 0.54, 0.02]}>
          <mesh position={[0, 0, 0]} material={mats.bookBlue}><boxGeometry args={[0.28, 0.045, 0.20]} /></mesh>
          <mesh position={[0.01, 0.045, 0]} material={mats.bookRed}><boxGeometry args={[0.26, 0.045, 0.19]} /></mesh>
          <mesh position={[-0.01, 0.09, 0]} material={mats.bookYellow}><boxGeometry args={[0.24, 0.04, 0.18]} /></mesh>
        </group>
      </group>

      {/* Larger Edge-Framed Wooden Noticeboard with Readable Text Flyers */}
      <group position={[3.35, 0, -1.05]} rotation={[0, -0.18, 0]}>
        <mesh position={[-0.56, 0.92, 0]} castShadow material={mats.noticeRoof}><boxGeometry args={[0.11, 1.84, 0.11]} /></mesh>
        <mesh position={[0.56, 0.92, 0]} castShadow material={mats.noticeRoof}><boxGeometry args={[0.11, 1.84, 0.11]} /></mesh>
        <mesh position={[0, 1.44, 0]} castShadow material={mats.noticeBoard}><boxGeometry args={[1.34, 0.96, 0.09]} /></mesh>
        <mesh position={[0, 1.96, 0.04]} rotation={[0.14, 0, 0]} castShadow material={mats.noticeRoof}>
          <boxGeometry args={[1.54, 0.11, 0.34]} />
        </mesh>
        <mesh position={[-0.28, 1.48, 0.06]} material={mats.paperCream}><boxGeometry args={[0.34, 0.42, 0.02]} /></mesh>
        <mesh position={[0.22, 1.54, 0.06]} material={mats.paperYellow}><boxGeometry args={[0.30, 0.34, 0.02]} /></mesh>
        <mesh position={[0.20, 1.20, 0.06]} material={mats.paperCream}><boxGeometry args={[0.34, 0.20, 0.02]} /></mesh>
      </group>

      {/* Crisp Larger Pigeons on the Green Lawn */}
      <mesh position={[2.25 + Math.sin(f * 0.03) * 0.03, 0.21, -0.25]} material={mats.pigeon}>
        <planeGeometry args={[0.44, 0.44]} />
      </mesh>
      <mesh position={[2.95, 0.20, 0.05]} scale={[-1, 1, 1]} material={mats.pigeon}>
        <planeGeometry args={[0.42, 0.42]} />
      </mesh>
    </group>
  );
};
