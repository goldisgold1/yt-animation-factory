import React, { useEffect, useMemo, useRef } from 'react';
import * as THREE from 'three';
import { ThreeCanvas } from '@remotion/three';
import { continueRender, delayRender, useCurrentFrame } from 'remotion';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';

// ============================================================================
// DC-01 ASSET GAP FORGE V3 (PURE #000000 MINIMALIST RESTRAINT, ZERO HUD BOXES)
// Palette: #000000 void | #FAF6F0 ivory | #F2B84B solar gold | #E06458 ember
// ============================================================================

const GOLD_PAL = {
  ivory: '#FAF6F0',
  muted: '#9A9288',
  platinum: '#E8DFD1',
  platGlow: '232, 223, 209',
  gold: '#F2B84B',
  goldGlow: '242, 184, 75',
  ember: '#E06458',
  emberGlow: '224, 100, 88',
};

function drawGlowPath(
  ctx: CanvasRenderingContext2D,
  drawFn: () => void,
  coreCol: string,
  glowRgb: string,
  coreW = 1.7,
  glowW = 8.0,
  glowAlpha = 0.22
) {
  ctx.save();
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
  ctx.beginPath(); drawFn(); ctx.strokeStyle = `rgba(${glowRgb}, ${glowAlpha})`; ctx.lineWidth = glowW; ctx.stroke();
  ctx.beginPath(); drawFn(); ctx.strokeStyle = `rgba(${glowRgb}, ${(glowAlpha * 1.45).toFixed(2)})`; ctx.lineWidth = coreW * 1.9; ctx.stroke();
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
    handleRef.current = delayRender('Fonts Apollo 15 V3');
  }

  useEffect(() => {
    let active = true;
    const render = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([document.fonts.load('500 42px Inter'), document.fonts.load('600 34px Inter')]);
      }
      if (!active) return;
      const canvas = canvasRef.current; if (!canvas) return;
      const ctx = canvas.getContext('2d'); if (!ctx) return;

      ctx.fillStyle = '#000000';
      ctx.fillRect(0, 0, width, height);

      ctx.font = '500 42px Inter, sans-serif';
      ctx.fillStyle = GOLD_PAL.ivory;
      ctx.textAlign = 'center';
      ctx.fillText('Apollo 15 (1971): Hammer and feather in vacuum.', width * 0.5, 118);

      const cx = 680;
      const topY = 235;
      const groundY = 855;
      const dropY = topY + 60 + progress * progress * (groundY - topY - 120);

      // Subtle lunar horizon curve
      drawGlowPath(ctx, () => { ctx.arc(cx, groundY + 420, 620, Math.PI * 1.25, Math.PI * 1.75); }, GOLD_PAL.platinum, GOLD_PAL.platGlow, 1.5, 6, 0.16);

      // Clean 1.6 m elevation scale on left
      const scaleX = 275;
      drawGlowPath(ctx, () => {
        ctx.moveTo(scaleX - 12, topY + 60); ctx.lineTo(scaleX + 8, topY + 60);
        ctx.moveTo(scaleX, topY + 60); ctx.lineTo(scaleX, groundY);
        ctx.moveTo(scaleX - 12, groundY); ctx.lineTo(scaleX + 8, groundY);
      }, GOLD_PAL.gold, GOLD_PAL.goldGlow, 1.4, 6, 0.20);
      ctx.font = '500 24px Inter, sans-serif';
      ctx.fillStyle = GOLD_PAL.gold; ctx.textAlign = 'right';
      ctx.fillText('1.6 m', scaleX - 22, (topY + groundY) * 0.5 + 8);

      // Lockstep alignment line proving identical fall speed
      ctx.save();
      ctx.setLineDash([6, 8]);
      ctx.strokeStyle = 'rgba(242, 184, 75, 0.48)';
      ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(395, dropY); ctx.lineTo(965, dropY); ctx.stroke();
      ctx.restore();

      const hx = 520, fx = 845;
      // Geological hammer (1.32 kg)
      ctx.save();
      ctx.translate(hx, dropY);
      ctx.rotate(-0.18);
      drawGlowPath(ctx, () => {
        ctx.moveTo(-54, -20); ctx.lineTo(34, -20); ctx.lineTo(62, -5); ctx.lineTo(34, 11); ctx.lineTo(-54, 11); ctx.closePath();
        ctx.rect(-12, 11, 22, 14);
        ctx.rect(-7, 25, 11, 116);
      }, GOLD_PAL.ivory, GOLD_PAL.platGlow, 1.8, 8, 0.22);
      ctx.restore();
      ctx.font = '500 24px Inter, sans-serif';
      ctx.fillStyle = GOLD_PAL.ivory; ctx.textAlign = 'center';
      ctx.fillText('Hammer', hx, topY + 12);
      ctx.fillStyle = GOLD_PAL.muted;
      ctx.fillText('1.32 kg', hx, topY + 46);

      // Falcon feather (30 g)
      ctx.save();
      ctx.translate(fx, dropY);
      ctx.rotate(0.22);
      drawGlowPath(ctx, () => {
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
      }, GOLD_PAL.gold, GOLD_PAL.goldGlow, 1.6, 8, 0.24);
      ctx.restore();
      ctx.font = '500 24px Inter, sans-serif';
      ctx.fillStyle = GOLD_PAL.ivory; ctx.textAlign = 'center';
      ctx.fillText('Falcon feather', fx, topY + 12);
      ctx.fillStyle = GOLD_PAL.muted;
      ctx.fillText('30 g', fx, topY + 46);

      // Clean borderless right-column typography (zero boxed cards)
      const rx = 1170;
      const note = (y: number, k: string, v: string, col: string) => {
        ctx.textAlign = 'left';
        ctx.font = '400 23px Inter, sans-serif'; ctx.fillStyle = GOLD_PAL.muted; ctx.fillText(k, rx, y);
        ctx.font = '600 38px Inter, sans-serif'; ctx.fillStyle = col; ctx.fillText(v, rx, y + 46);
      };
      note(355, 'Lunar surface', 'True vacuum (0 atm)', GOLD_PAL.platinum);
      note(510, '44x heavier hammer', 'Identical fall: 1.62 m/s²', GOLD_PAL.gold);
      note(665, 'What it proves', 'Mass cancels out completely.', GOLD_PAL.ivory);

      if (handleRef.current !== null) { continueRender(handleRef.current); handleRef.current = null; }
    };
    render();
    return () => { active = false; };
  }, [width, height, progress]);

  return <canvas ref={canvasRef} width={width} height={height} style={{ width, height, display: 'block' }} />;
};

// ----------------------------------------------------------------------------
// GAP 2 (GEO-01): THREE.JS r187 CURVED SPHERE GEODESIC PROOF (ZERO HUD BOXES)
// ----------------------------------------------------------------------------
export const GapCurvedSphereGeodesic: React.FC<{ width: number; height: number; progress?: number; hideLabels?: boolean; animFrame?: number }> = ({
  width,
  height,
  progress = 0.78,
  hideLabels = false,
  animFrame = 0,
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
    <div style={{ width, height, background: '#000000', position: 'relative' }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [0, 1.35, 7.6], fov: 37 }}>
        <ambientLight intensity={0.28} />
        <directionalLight position={[6, 5, 6]} intensity={1.9} color="#FFF6E5" />
        <group rotation={[0.18 + Math.sin(animFrame * 0.012) * 0.06, animFrame * 0.0075, 0]} position={[-1.15, -0.35, 0]}>
          <mesh>
            <sphereGeometry args={[2.03, 64, 64]} />
            <meshStandardMaterial color="#0A0908" roughness={0.65} metalness={0.22} transparent opacity={0.94} />
          </mesh>
          <lineSegments geometry={latLonGeo}>
            <lineBasicMaterial color="#9E9487" transparent opacity={0.20} />
          </lineSegments>
          <line geometry={eqGeo}>
            <lineBasicMaterial color="#FAF6F0" transparent opacity={0.62} />
          </line>
          <line geometry={path1Geo}>
            <lineBasicMaterial color="#F2B84B" linewidth={2} />
          </line>
          <line geometry={path2Geo}>
            <lineBasicMaterial color="#F2B84B" linewidth={2} />
          </line>
          <mesh position={p1Pos}><sphereGeometry args={[0.08, 24, 24]} /><meshBasicMaterial color="#FFF7DB" /></mesh>
          <mesh position={p2Pos}><sphereGeometry args={[0.08, 24, 24]} /><meshBasicMaterial color="#FFF7DB" /></mesh>
          <mesh position={polePos}><sphereGeometry args={[0.068, 24, 24]} /><meshBasicMaterial color="#E06458" /></mesh>
        </group>
      </ThreeCanvas>
      {!hideLabels && (
      <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', fontFamily: 'Inter, sans-serif' }}>
        <div style={{ position: 'absolute', top: 76, width: '100%', textAlign: 'center', fontSize: 42, fontWeight: 500, color: '#FAF6F0' }}>
          Two parallel straight paths on a curved surface.
        </div>
        <div style={{ position: 'absolute', right: 150, top: 345, width: 520, display: 'flex', flexDirection: 'column', gap: 52 }}>
          {[
            ['At the equator', '90 degrees, perfectly parallel.', '#FAF6F0'],
            ['Neither traveler turns', 'Curvature brings them together.', '#F2B84B'],
            ['No invisible rope', 'Only curved geometry.', '#E06458'],
          ].map(([k, v, c], idx) => (
            <div key={idx}>
              <div style={{ fontSize: 23, color: '#9A9288' }}>{k}</div>
              <div style={{ fontSize: 36, fontWeight: 600, color: c, marginTop: 8 }}>{v}</div>
            </div>
          ))}
        </div>
      </div>
      )}
    </div>
  );
};

// ----------------------------------------------------------------------------
// GAP 3 (PRP-06): LIGO 4 KM LASER INTERFEROMETER ARMS (ZERO HUD BOXES)
// ----------------------------------------------------------------------------
export const GapLigoInterferometer: React.FC<{ width: number; height: number }> = ({ width, height }) => {
  const frame = useCurrentFrame();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const handleRef = useRef<number | null>(null);
  if (handleRef.current === null && typeof document !== 'undefined') {
    handleRef.current = delayRender('Fonts LIGO V3');
  }

  useEffect(() => {
    let active = true;
    const render = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([document.fonts.load('500 42px Inter'), document.fonts.load('600 34px Inter')]);
      }
      if (!active) return;
      const canvas = canvasRef.current; if (!canvas) return;
      const ctx = canvas.getContext('2d'); if (!ctx) return;

      ctx.fillStyle = '#000000';
      ctx.fillRect(0, 0, width, height);

      ctx.font = '500 42px Inter, sans-serif'; ctx.fillStyle = GOLD_PAL.ivory; ctx.textAlign = 'center';
      ctx.fillText('LIGO (2015): Two 4-kilometer laser arms caught spacetime shaking.', width * 0.5, 114);

      const waveOriginX = 1080, waveOriginY = 180;
      for (let i = 1; i <= 6; i++) {
        const rad = 180 + i * 115 + (frame % 30) * 1.5;
        ctx.strokeStyle = `rgba(242, 184, 75, ${(0.18 - i * 0.022).toFixed(3)})`;
        ctx.lineWidth = 1.3;
        ctx.beginPath(); ctx.arc(waveOriginX, waveOriginY, rad, Math.PI * 0.52, Math.PI * 1.05); ctx.stroke();
      }

      const ox = 415, oy = 760;
      const armLen = 460;
      const stretchX = 16;
      const compY = -14;

      ctx.strokeStyle = 'rgba(232, 223, 209, 0.24)'; ctx.lineWidth = 1.5;
      ctx.strokeRect(ox - 22, oy - armLen - compY, 44, armLen + compY);
      ctx.strokeRect(ox, oy - 22, armLen + stretchX, 44);

      ctx.strokeStyle = GOLD_PAL.platinum; ctx.lineWidth = 1.4;
      ctx.strokeRect(ox - 155, oy - 18, 68, 36);
      ctx.font = '500 18px Inter, sans-serif'; ctx.fillStyle = GOLD_PAL.ivory; ctx.textAlign = 'center';
      ctx.fillText('Laser', ox - 121, oy + 6);

      ctx.beginPath(); ctx.arc(ox, oy + 124, 20, 0, Math.PI); ctx.closePath(); ctx.stroke();
      ctx.fillText('Detector', ox, oy + 168);

      drawGlowPath(ctx, () => {
        ctx.moveTo(ox - 87, oy); ctx.lineTo(ox + armLen + stretchX - 10, oy);
        ctx.moveTo(ox, oy + 120); ctx.lineTo(ox, oy - armLen - compY + 10);
      }, '#FFF2C6', GOLD_PAL.goldGlow, 2.1, 10, 0.30);

      drawGlowPath(ctx, () => { ctx.moveTo(ox - 22, oy + 22); ctx.lineTo(ox + 22, oy - 22); }, GOLD_PAL.ivory, GOLD_PAL.platGlow, 2.2, 7, 0.26);
      drawGlowPath(ctx, () => {
        ctx.moveTo(ox - 28, oy - armLen - compY); ctx.lineTo(ox + 28, oy - armLen - compY);
        ctx.moveTo(ox + armLen + stretchX, oy - 28); ctx.lineTo(ox + armLen + stretchX, oy + 28);
      }, GOLD_PAL.gold, GOLD_PAL.goldGlow, 2.8, 9, 0.32);

      ctx.font = '500 22px Inter, sans-serif'; ctx.fillStyle = GOLD_PAL.gold; ctx.textAlign = 'center';
      ctx.fillText('4.0 km arm (+stretch)', ox + armLen * 0.52, oy + 54);
      ctx.save(); ctx.translate(ox - 50, oy - armLen * 0.5); ctx.rotate(-Math.PI / 2);
      ctx.fillStyle = GOLD_PAL.ember; ctx.fillText('4.0 km arm (-squeeze)', 0, 0); ctx.restore();

      const rx = 1145;
      const note = (y: number, k: string, v: string, col: string) => {
        ctx.textAlign = 'left';
        ctx.font = '400 23px Inter, sans-serif'; ctx.fillStyle = GOLD_PAL.muted; ctx.fillText(k, rx, y);
        ctx.font = '600 36px Inter, sans-serif'; ctx.fillStyle = col; ctx.fillText(v, rx, y + 44);
      };
      note(320, '1.3 billion light-years away', 'Two black holes collided.', GOLD_PAL.ivory);
      note(485, 'Measured arm stretch', '1 / 1,000 the width of a proton.', GOLD_PAL.gold);
      note(650, 'Gravity wave speed', 'Identical to the speed of light.', GOLD_PAL.ember);

      if (handleRef.current !== null) { continueRender(handleRef.current); handleRef.current = null; }
    };
    render();
    return () => { active = false; };
  }, [frame, width, height]);

  return <canvas ref={canvasRef} width={width} height={height} style={{ width, height, display: 'block' }} />;
};
