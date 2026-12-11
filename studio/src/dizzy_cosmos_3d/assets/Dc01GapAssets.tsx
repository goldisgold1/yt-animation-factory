import React, { useEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { ThreeCanvas } from '@remotion/three';
import { continueRender, delayRender, useCurrentFrame } from 'remotion';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/jetbrains-mono/500.css';
import '@fontsource/jetbrains-mono/600.css';
import { mulberry32 } from '../primitives';

// ============================================================================
// DC-01 ASSET GAP FORGE — 3 MISSING HERO ASSETS (LOCKED OBSIDIAN & SOLAR GOLD)
// Palette: #000000 void | #FAF6F0 ivory | #F2B84B solar gold | #E06458 ember
// ============================================================================

const GOLD_PAL = {
  bgCenter: '#0A0806',
  bgMid: '#030303',
  bgEdge: '#000000',
  ivory: '#FAF6F0',
  platinum: '#E8DFD1',
  platGlow: '232, 223, 209',
  gold: '#F2B84B',
  goldGlow: '242, 184, 75',
  ember: '#E06458',
  emberGlow: '224, 100, 88',
  cardFill: 'rgba(14, 12, 10, 0.86)',
};

function drawObsidianBackdrop(ctx: CanvasRenderingContext2D, w: number, h: number, seed: number) {
  const bg = ctx.createRadialGradient(w * 0.5, h * 0.44, 40, w * 0.5, h * 0.5, w * 0.72);
  bg.addColorStop(0, GOLD_PAL.bgCenter);
  bg.addColorStop(0.55, GOLD_PAL.bgMid);
  bg.addColorStop(1, GOLD_PAL.bgEdge);
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, w, h);

  ctx.strokeStyle = 'rgba(220, 214, 205, 0.04)';
  ctx.lineWidth = 1;
  for (let x = 120; x < w; x += 120) {
    for (let y = 120; y < h; y += 120) {
      ctx.beginPath();
      ctx.moveTo(x - 4, y);
      ctx.lineTo(x + 4, y);
      ctx.moveTo(x, y - 4);
      ctx.lineTo(x, y + 4);
      ctx.stroke();
    }
  }
  const rng = mulberry32(seed);
  for (let i = 0; i < 120; i++) {
    ctx.fillStyle = `rgba(244, 236, 224, ${(0.08 + rng() * 0.34).toFixed(3)})`;
    ctx.beginPath();
    ctx.arc(rng() * w, rng() * h, 0.6 + rng() * 1.2, 0, Math.PI * 2);
    ctx.fill();
  }
}

function drawGlowPath(
  ctx: CanvasRenderingContext2D,
  drawFn: () => void,
  coreCol: string,
  glowRgb: string,
  coreW = 1.7,
  glowW = 8.5,
  glowAlpha = 0.24
) {
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.beginPath(); drawFn(); ctx.strokeStyle = `rgba(${glowRgb}, ${glowAlpha})`; ctx.lineWidth = glowW; ctx.stroke();
  ctx.beginPath(); drawFn(); ctx.strokeStyle = `rgba(${glowRgb}, ${(glowAlpha * 1.5).toFixed(2)})`; ctx.lineWidth = coreW * 2.0; ctx.stroke();
  ctx.beginPath(); drawFn(); ctx.strokeStyle = coreCol; ctx.lineWidth = coreW; ctx.stroke();
  ctx.restore();
}

// ----------------------------------------------------------------------------
// GAP 1 (PRP-05): APOLLO 15 HAMMER (1.32 kg) & FALCON FEATHER (30 g) VACUUM DROP
// ----------------------------------------------------------------------------
export const GapApollo15Drop: React.FC<{ width: number; height: number; progress?: number }> = ({
  width,
  height,
  progress = 0.62,
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const handleRef = useRef<number | null>(null);
  if (handleRef.current === null && typeof document !== 'undefined') {
    handleRef.current = delayRender('Fonts Apollo 15');
  }

  useEffect(() => {
    let active = true;
    const render = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([document.fonts.load('600 42px Inter'), document.fonts.load('600 26px "JetBrains Mono"')]);
      }
      if (!active) return;
      const canvas = canvasRef.current; if (!canvas) return;
      const ctx = canvas.getContext('2d'); if (!ctx) return;

      drawObsidianBackdrop(ctx, width, height, 1971);

      ctx.font = '600 42px Inter, sans-serif';
      ctx.fillStyle = GOLD_PAL.ivory;
      ctx.textAlign = 'center';
      ctx.fillText('Apollo 15 (1971): Hammer and feather in vacuum.', width * 0.5, 118);

      // Sleek architectural lunar vacuum frame (left-center)
      const cx = 690;
      const topY = 230;
      const groundY = 850;
      const dropY = topY + 60 + progress * progress * (groundY - topY - 120);

      // Subtle curved lunar horizon floor
      const floorGrad = ctx.createRadialGradient(cx, groundY + 420, 320, cx, groundY + 420, 680);
      floorGrad.addColorStop(0, 'rgba(242, 184, 75, 0.14)');
      floorGrad.addColorStop(0.6, 'rgba(30, 26, 22, 0.45)');
      floorGrad.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.fillStyle = floorGrad;
      ctx.beginPath();
      ctx.arc(cx, groundY + 420, 620, Math.PI * 1.15, Math.PI * 1.85);
      ctx.fill();
      drawGlowPath(ctx, () => { ctx.arc(cx, groundY + 420, 620, Math.PI * 1.24, Math.PI * 1.76); }, GOLD_PAL.platinum, GOLD_PAL.platGlow, 1.5, 7, 0.18);

      // Height elevation scale on far left (1.6 m)
      const scaleX = 270;
      drawGlowPath(ctx, () => {
        ctx.moveTo(scaleX - 14, topY + 60); ctx.lineTo(scaleX + 10, topY + 60);
        ctx.moveTo(scaleX, topY + 60); ctx.lineTo(scaleX, groundY);
        ctx.moveTo(scaleX - 14, groundY); ctx.lineTo(scaleX + 10, groundY);
      }, GOLD_PAL.gold, GOLD_PAL.goldGlow, 1.5, 6, 0.22);
      for (let i = 1; i < 8; i++) {
        const ty = topY + 60 + ((groundY - topY - 60) * i) / 8;
        ctx.strokeStyle = 'rgba(242,184,75,0.32)'; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(scaleX - 6, ty); ctx.lineTo(scaleX + 6, ty); ctx.stroke();
      }
      ctx.font = '600 22px "JetBrains Mono", monospace';
      ctx.fillStyle = GOLD_PAL.gold; ctx.textAlign = 'right';
      ctx.fillText('h = 1.6 m', scaleX - 24, (topY + groundY) * 0.5 + 8);

      // Horizontal lockstep laser alignment line proving identical fall height!
      ctx.save();
      ctx.setLineDash([7, 7]);
      ctx.strokeStyle = 'rgba(242, 184, 75, 0.58)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(390, dropY);
      ctx.lineTo(990, dropY);
      ctx.stroke();
      ctx.restore();

      // Ghost motion trails from drop release
      const hx = 520, fx = 860;
      for (const frac of [0.18, 0.36, 0.50]) {
        const ty = topY + 60 + frac * frac * (groundY - topY - 120);
        ctx.fillStyle = 'rgba(232,223,209,0.16)';
        ctx.beginPath(); ctx.arc(hx, ty, 3, 0, Math.PI * 2); ctx.arc(fx, ty, 3, 0, Math.PI * 2); ctx.fill();
      }

      // 1. PRECISION OPTICAL GEOLOGICAL HAMMER (1.32 kg) — CAD bevels, grip & cross-peen head
      ctx.save();
      ctx.translate(hx, dropY);
      ctx.rotate(-0.18);
      drawGlowPath(ctx, () => {
        // Hammer steel head (flat striking face + tapered geological pick)
        ctx.moveTo(-58, -22); ctx.lineTo(36, -22); ctx.lineTo(66, -6); ctx.lineTo(36, 12); ctx.lineTo(-58, 12); ctx.closePath();
        // Collar sleeve
        ctx.rect(-14, 12, 24, 16);
        // Handle shaft + grip grooves
        ctx.roundRect(-8, 28, 12, 122, 4);
      }, GOLD_PAL.ivory, GOLD_PAL.platGlow, 1.9, 9, 0.24);
      // Grip bands
      ctx.strokeStyle = GOLD_PAL.gold; ctx.lineWidth = 1.4;
      for (let g = 98; g <= 136; g += 10) { ctx.beginPath(); ctx.moveTo(-8, g); ctx.lineTo(4, g); ctx.stroke(); }
      ctx.restore();
      ctx.font = '600 21px "JetBrains Mono", monospace';
      ctx.fillStyle = GOLD_PAL.ivory; ctx.textAlign = 'center';
      ctx.fillText('ALUMINUM HAMMER', hx, topY + 14);
      ctx.fillStyle = GOLD_PAL.gold;
      ctx.fillText('1.32 kg', hx, topY + 44);

      // 2. SURGICAL OPTICAL FALCON FEATHER (30 g) — curved rachis quill + delicate vane barbs
      ctx.save();
      ctx.translate(fx, dropY);
      ctx.rotate(0.22);
      drawGlowPath(ctx, () => {
        // Central quill (rachis)
        ctx.moveTo(-4, 92);
        ctx.quadraticCurveTo(8, 10, 4, -76);
        // Outer feather vane contour with natural barb notches
        ctx.moveTo(4, -76);
        ctx.bezierCurveTo(-30, -52, -34, -8, -18, 24);
        ctx.lineTo(-9, 18); ctx.lineTo(-14, 34);
        ctx.quadraticCurveTo(-8, 52, -2, 60);
        ctx.moveTo(4, -76);
        ctx.bezierCurveTo(36, -46, 38, -2, 20, 28);
        ctx.lineTo(12, 22); ctx.lineTo(16, 38);
        ctx.quadraticCurveTo(8, 54, 0, 62);
      }, GOLD_PAL.gold, GOLD_PAL.goldGlow, 1.7, 9, 0.26);
      // Delicate diagonal barb striations
      ctx.strokeStyle = 'rgba(250, 246, 240, 0.35)'; ctx.lineWidth = 1;
      for (let b = -56; b <= 40; b += 14) {
        ctx.beginPath(); ctx.moveTo(3, b); ctx.lineTo(-20, b + 12); ctx.moveTo(3, b); ctx.lineTo(22, b + 12); ctx.stroke();
      }
      ctx.restore();
      ctx.font = '600 21px "JetBrains Mono", monospace';
      ctx.fillStyle = GOLD_PAL.ivory; ctx.textAlign = 'center';
      ctx.fillText('FALCON FEATHER', fx, topY + 14);
      ctx.fillStyle = GOLD_PAL.gold;
      ctx.fillText('30 g', fx, topY + 44);

      // Right-column clean scientific cards
      const rx = 1190;
      const card = (y: number, k: string, v: string, col: string) => {
        ctx.fillStyle = GOLD_PAL.cardFill; ctx.strokeStyle = col; ctx.lineWidth = 1.3;
        ctx.beginPath(); ctx.roundRect(rx, y, 560, 126, 12); ctx.fill(); ctx.stroke();
        ctx.font = '500 17px "JetBrains Mono", monospace'; ctx.fillStyle = 'rgba(220,214,205,0.68)'; ctx.textAlign = 'left'; ctx.fillText(k, rx + 28, y + 44);
        ctx.font = '600 30px "JetBrains Mono", monospace'; ctx.fillStyle = col; ctx.fillText(v, rx + 28, y + 94);
      };
      card(295, 'LUNAR SURFACE PRESSURE', '0.00 ATM · TRUE VACUUM', GOLD_PAL.platinum);
      card(465, '44× MASS DIFFERENCE', 'IDENTICAL FALL: 1.62 m/s²', GOLD_PAL.gold);
      card(635, 'WHAT IT PROVES', 'MASS CANCELS COMPLETELY', GOLD_PAL.ivory);

      if (handleRef.current !== null) { continueRender(handleRef.current); handleRef.current = null; }
    };
    render();
    return () => { active = false; };
  }, [width, height, progress]);

  return <canvas ref={canvasRef} width={width} height={height} style={{ width, height, display: 'block' }} />;
};

// ----------------------------------------------------------------------------
// GAP 2 (GEO-01): THREE.JS r187 CURVED SPHERE GEODESIC PROOF (TWO PARALLEL TRAVELERS)
// ----------------------------------------------------------------------------
export const GapCurvedSphereGeodesic: React.FC<{ width: number; height: number; progress?: number }> = ({
  width,
  height,
  progress = 0.78,
}) => {
  const { latLonGeo, eqGeo, path1Geo, path2Geo, p1Pos, p2Pos, polePos } = useMemo(() => {
    const R = 2.05;
    const pts: number[] = [];
    for (let lat = -60; lat <= 60; lat += 20) {
      const phi = (lat * Math.PI) / 180;
      const y = Math.sin(phi) * R, rc = Math.cos(phi) * R;
      for (let i = 0; i < 96; i++) {
        const a0 = (i / 96) * Math.PI * 2, a1 = ((i + 1) / 96) * Math.PI * 2;
        pts.push(Math.cos(a0) * rc, y, Math.sin(a0) * rc, Math.cos(a1) * rc, y, Math.sin(a1) * rc);
      }
    }
    for (let lon = 0; lon < 180; lon += 20) {
      const th = (lon * Math.PI) / 180;
      for (let i = 0; i < 96; i++) {
        const p0 = (i / 96) * Math.PI * 2, p1 = ((i + 1) / 96) * Math.PI * 2;
        pts.push(Math.cos(p0) * Math.cos(th) * R, Math.sin(p0) * R, Math.cos(p0) * Math.sin(th) * R,
                 Math.cos(p1) * Math.cos(th) * R, Math.sin(p1) * R, Math.cos(p1) * Math.sin(th) * R);
      }
    }
    const ll = new THREE.BufferGeometry();
    ll.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));

    const eqPts: THREE.Vector3[] = [];
    for (let i = 0; i <= 128; i++) {
      const a = (i / 128) * Math.PI * 2;
      eqPts.push(new THREE.Vector3(Math.cos(a) * (R + 0.015), 0, Math.sin(a) * (R + 0.015)));
    }

    const buildMeridian = (lonRad: number, frac: number) => {
      const mPts: THREE.Vector3[] = [];
      const steps = 64;
      for (let i = 0; i <= steps; i++) {
        const phi = (i / steps) * (Math.PI * 0.5) * frac;
        const rOut = R + 0.03;
        mPts.push(new THREE.Vector3(Math.cos(phi) * Math.sin(lonRad) * rOut, Math.sin(phi) * rOut, Math.cos(phi) * Math.cos(lonRad) * rOut));
      }
      return { geo: new THREE.BufferGeometry().setFromPoints(mPts), end: mPts[mPts.length - 1] };
    };

    const m1 = buildMeridian(-0.56, progress);
    const m2 = buildMeridian(0.56, progress);

    return {
      latLonGeo: ll,
      eqGeo: new THREE.BufferGeometry().setFromPoints(eqPts),
      path1Geo: m1.geo,
      path2Geo: m2.geo,
      p1Pos: m1.end,
      p2Pos: m2.end,
      polePos: new THREE.Vector3(0, R + 0.04, 0),
    };
  }, [progress]);

  return (
    <div style={{ width, height, background: 'radial-gradient(ellipse at 50% 45%, #0B0805 0%, #020202 64%, #000000 100%)', position: 'relative' }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [0, 1.35, 7.6], fov: 37 }}>
        <ambientLight intensity={0.28} />
        <directionalLight position={[6, 5, 6]} intensity={1.9} color="#FFF6E5" />
        <group rotation={[0.18, 0.0, 0]} position={[-1.15, -0.35, 0]}>
          {/* Dark smoked obsidian sphere core */}
          <mesh>
            <sphereGeometry args={[2.03, 64, 64]} />
            <meshStandardMaterial color="#0C0A09" roughness={0.62} metalness={0.25} transparent opacity={0.92} />
          </mesh>
          {/* Fine latitude/longitude geodesic cage */}
          <lineSegments geometry={latLonGeo}>
            <lineBasicMaterial color="#9E9487" transparent opacity={0.24} />
          </lineSegments>
          {/* Highlighted Equator (90° parallel start line) */}
          <line geometry={eqGeo}>
            <lineBasicMaterial color="#FAF6F0" transparent opacity={0.68} />
          </line>
          {/* Two glowing Solar-Gold converging geodesics */}
          <line geometry={path1Geo}>
            <lineBasicMaterial color="#F2B84B" linewidth={2} />
          </line>
          <line geometry={path2Geo}>
            <lineBasicMaterial color="#F2B84B" linewidth={2} />
          </line>
          {/* Moving luminous travelers + pole convergence point */}
          <mesh position={p1Pos}><sphereGeometry args={[0.085, 24, 24]} /><meshBasicMaterial color="#FFF7DB" /></mesh>
          <mesh position={p2Pos}><sphereGeometry args={[0.085, 24, 24]} /><meshBasicMaterial color="#FFF7DB" /></mesh>
          <mesh position={polePos}><sphereGeometry args={[0.07, 24, 24]} /><meshBasicMaterial color="#E06458" /></mesh>
        </group>
      </ThreeCanvas>
      {/* Crisp right-side overlay typography (Obsidian & Gold) */}
      <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', fontFamily: 'Inter, sans-serif' }}>
        <div style={{ position: 'absolute', top: 68, width: '100%', textAlign: 'center', fontSize: 42, fontWeight: 600, color: '#FAF6F0' }}>
          Two parallel straight paths on a curved surface.
        </div>
        <div style={{ position: 'absolute', right: 120, top: 310, width: 530, display: 'flex', flexDirection: 'column', gap: 28 }}>
          {[
            ['START AT EQUATOR', '90° · PERFECTLY PARALLEL', '#FAF6F0'],
            ['NEITHER TURNS', 'CURVATURE PULLS THEM TOGETHER', '#F2B84B'],
            ['NO INVISIBLE ROPE', 'ONLY CURVED GEOMETRY', '#E06458'],
          ].map(([k, v, c], idx) => (
            <div key={idx} style={{ background: 'rgba(14,12,10,0.86)', border: `1.4px solid ${c}`, borderRadius: 12, padding: '20px 26px' }}>
              <div style={{ fontFamily: '"JetBrains Mono", monospace', fontSize: 16, color: 'rgba(220,214,205,0.7)' }}>{k}</div>
              <div style={{ fontFamily: '"JetBrains Mono", monospace', fontSize: 27, fontWeight: 600, color: c, marginTop: 8 }}>{v}</div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

// ----------------------------------------------------------------------------
// GAP 3 (PRP-06): LIGO 4 KM LASER INTERFEROMETER ARMS (GW150914 · 1/1000 PROTON)
// ----------------------------------------------------------------------------
export const GapLigoInterferometer: React.FC<{ width: number; height: number }> = ({ width, height }) => {
  const frame = useCurrentFrame();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const handleRef = useRef<number | null>(null);
  if (handleRef.current === null && typeof document !== 'undefined') {
    handleRef.current = delayRender('Fonts LIGO');
  }

  useEffect(() => {
    let active = true;
    const render = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([document.fonts.load('600 42px Inter'), document.fonts.load('600 24px "JetBrains Mono"')]);
      }
      if (!active) return;
      const canvas = canvasRef.current; if (!canvas) return;
      const ctx = canvas.getContext('2d'); if (!ctx) return;

      drawObsidianBackdrop(ctx, width, height, 2015);
      ctx.font = '600 42px Inter, sans-serif'; ctx.fillStyle = GOLD_PAL.ivory; ctx.textAlign = 'center';
      ctx.fillText('LIGO (2015): Two 4-kilometer laser arms caught spacetime shaking.', width * 0.5, 114);

      // Passing gravitational wave spacetime ripples radiating from upper-right!
      const waveOriginX = 1120, waveOriginY = 180;
      for (let i = 1; i <= 7; i++) {
        const rad = 180 + i * 115 + (frame % 30) * 1.5;
        ctx.strokeStyle = `rgba(242, 184, 75, ${(0.20 - i * 0.022).toFixed(3)})`;
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(waveOriginX, waveOriginY, rad, Math.PI * 0.52, Math.PI * 1.05);
        ctx.stroke();
      }

      // L-shaped LIGO Observatory coordinates (origin at beam splitter)
      const ox = 410, oy = 760;
      const armLen = 470;
      const stretchX = 16; // visual exaggerated wave stretch on X arm
      const compY = -14;   // orthogonal compression on Y arm

      // Vacuum tunnel outer housings (4.0 km steel tubes)
      ctx.strokeStyle = 'rgba(232, 223, 209, 0.28)'; ctx.lineWidth = 1.6;
      ctx.strokeRect(ox - 24, oy - armLen - compY, 48, armLen + compY);
      ctx.strokeRect(ox, oy - 24, armLen + stretchX, 48);

      // Laser Source (left of splitter) & Photodetector (below splitter)
      ctx.fillStyle = GOLD_PAL.cardFill; ctx.strokeStyle = GOLD_PAL.platinum; ctx.lineWidth = 1.5;
      ctx.strokeRect(ox - 165, oy - 20, 74, 40);
      ctx.font = '600 15px "JetBrains Mono", monospace'; ctx.fillStyle = GOLD_PAL.ivory; ctx.textAlign = 'center';
      ctx.fillText('LASER', ox - 128, oy + 5);

      ctx.beginPath(); ctx.arc(ox, oy + 128, 22, 0, Math.PI); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillText('DETECTOR', ox, oy + 172);

      // Laser Beams (Molten Solar Gold primary + standing sinusoidal interference phase!)
      drawGlowPath(ctx, () => {
        ctx.moveTo(ox - 91, oy); ctx.lineTo(ox + armLen + stretchX - 10, oy);
        ctx.moveTo(ox, oy + 124); ctx.lineTo(ox, oy - armLen - compY + 10);
      }, '#FFF2C6', GOLD_PAL.goldGlow, 2.2, 11, 0.34);

      // Standing optical wave phase along X and Y arms
      ctx.strokeStyle = 'rgba(250, 246, 240, 0.55)'; ctx.lineWidth = 1.3;
      ctx.beginPath();
      for (let x = ox + 36; x <= ox + armLen + stretchX - 16; x += 4) {
        const y = oy + Math.sin((x - ox) * 0.085) * 14;
        if (x === ox + 36) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
      ctx.beginPath();
      for (let y = oy - 36; y >= oy - armLen - compY + 16; y -= 4) {
        const x = ox + Math.sin((oy - y) * 0.092) * 14;
        if (y === oy - 36) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // 45-degree Beam Splitter + End Test-Mass Mirrors
      drawGlowPath(ctx, () => { ctx.moveTo(ox - 24, oy + 24); ctx.lineTo(ox + 24, oy - 24); }, GOLD_PAL.ivory, GOLD_PAL.platGlow, 2.4, 8, 0.3);
      drawGlowPath(ctx, () => {
        ctx.moveTo(ox - 30, oy - armLen - compY); ctx.lineTo(ox + 30, oy - armLen - compY);
        ctx.moveTo(ox + armLen + stretchX, oy - 30); ctx.lineTo(ox + armLen + stretchX, oy + 30);
      }, GOLD_PAL.gold, GOLD_PAL.goldGlow, 3.0, 10, 0.35);

      // Arm length dimension labels
      ctx.font = '600 22px "JetBrains Mono", monospace'; ctx.fillStyle = GOLD_PAL.gold; ctx.textAlign = 'center';
      ctx.fillText('4.0 km ARM (+ΔL)', ox + armLen * 0.52, oy + 58);
      ctx.save(); ctx.translate(ox - 54, oy - armLen * 0.5); ctx.rotate(-Math.PI / 2);
      ctx.fillStyle = GOLD_PAL.ember; ctx.fillText('4.0 km ARM (−ΔL)', 0, 0); ctx.restore();

      // Right-column precision cards + proton-scale callout
      const rx = 1140;
      const card = (y: number, k: string, v: string, col: string) => {
        ctx.fillStyle = GOLD_PAL.cardFill; ctx.strokeStyle = col; ctx.lineWidth = 1.3;
        ctx.beginPath(); ctx.roundRect(rx, y, 620, 126, 12); ctx.fill(); ctx.stroke();
        ctx.font = '500 17px "JetBrains Mono", monospace'; ctx.fillStyle = 'rgba(220,214,205,0.68)'; ctx.textAlign = 'left'; ctx.fillText(k, rx + 28, y + 44);
        ctx.font = '600 29px "JetBrains Mono", monospace'; ctx.fillStyle = col; ctx.fillText(v, rx + 28, y + 94);
      };
      card(270, 'GW150914 · 1.3 BILLION LIGHT-YEARS', '36 M☉ + 29 M☉ BLACK HOLES', GOLD_PAL.ivory);
      card(440, 'MEASURED ARM STRETCH (ΔL)', '1 / 1,000 PROTON WIDTH (10⁻¹⁸ m)', GOLD_PAL.gold);
      card(610, 'GW170817 SPEED RACE (130M LY)', 'GRAVITY = SPEED OF LIGHT (±1.7s)', GOLD_PAL.ember);

      if (handleRef.current !== null) { continueRender(handleRef.current); handleRef.current = null; }
    };
    render();
    return () => { active = false; };
  }, [frame, width, height]);

  return <canvas ref={canvasRef} width={width} height={height} style={{ width, height, display: 'block' }} />;
};
