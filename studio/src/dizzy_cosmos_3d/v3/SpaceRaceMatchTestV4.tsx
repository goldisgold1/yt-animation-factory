import React, { useEffect, useMemo, useRef, useState } from 'react';
import { continueRender, delayRender, useCurrentFrame, useVideoConfig } from 'remotion';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import { clamp01, easeInOutCubic, easeOutCubic, generateStarfield, win } from './v3Core';
import { drawPhotorealPlanet, preloadMoatAssets } from './nasaPlanets';

// ============================================================================
// PDF SECTION 3 STRICT 1:1 MATCH TEST (INTERNAL PARITY BENCHMARK ONLY!)
// Rebuilds 8.0s (240 frames @ 30fps) of @TheSpaceRaceYT "Europa" (64.5s-72.5s):
//   - Shot 1 (0.0s-2.0s): Deep-Navy #000816 Starfield + Archival Crescent Plate
//                         + Photoreal 3D Rotating Earth w/ Pitch-Black Terminator
//   - Shot 2 (2.0s-8.0s): Hard Cut -> Deep-Navy Jovian Orbital System (Jupiter
//                         purple core, 4 dashed concentric orbits, Io/Europa/
//                         Ganymede/Callisto, horizontal-wipe 1979 white box,
//                         Voyager spacecraft curved flyby!)
// NEVER published or reused in DC-01. Used strictly to verify 1:1 craft match!
// ============================================================================

export const SpaceRaceMatchTestV4: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const handle = delayRender('Preloading NASA planet maps for SpaceRaceMatchTestV4');
    Promise.all([
      document.fonts.load('400 26px "Inter"'),
      document.fonts.load('600 42px "Inter"'),
      document.fonts.load('700 120px "Inter"'),
      document.fonts.ready,
      preloadMoatAssets(['earth', 'earthClouds', 'moon', 'jupiter', 'europa']),
    ])
      .catch(() => undefined)
      .finally(() => {
        setReady(true);
        continueRender(handle);
      });
  }, []);

  const stars = useMemo(() => generateStarfield(160, 44911), []);

  useEffect(() => {
    if (!ready) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const t = frame / fps;

    // Deep Midnight Space Navy (#000816 -> #03132B subtle radial lift)
    const bg = ctx.createRadialGradient(960, 540, 80, 960, 540, 1180);
    bg.addColorStop(0, '#04142E');
    bg.addColorStop(0.6, '#010B1D');
    bg.addColorStop(1, '#000611');
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, width, height);

    if (t < 2.0) {
      // ================== SHOT 1 (0.0s - 2.0s): ARCHIVAL PLATE + 3D EARTH ==================
      for (let i = 0; i < stars.length; i++) {
        const s = stars[i];
        const sx = (((s.x + t * s.vx * 0.22) % 1920) + 1920) % 1920;
        const sy = (((s.y + t * s.vy * 0.15) % 1080) + 1080) % 1080;
        ctx.fillStyle = `rgba(225, 238, 255, ${(s.a * 1.15).toFixed(3)})`;
        ctx.beginPath();
        ctx.arc(sx, sy, s.r * 1.05, 0, Math.PI * 2);
        ctx.fill();
      }

      // Left Archival Observational Plate (crisp 6px off-white border, x=272..924, y=146..996)
      const px = 272;
      const py = 146;
      const pw = 652;
      const ph = 850;
      ctx.save();
      ctx.fillStyle = '#020204';
      ctx.fillRect(px, py, pw, ph);

      // Rebuilt vintage Pioneer 10 crisp cream-amber crescent Jupiter plate (near-black unlit disc, zero dark-side halo!)
      const orbCx = px + pw * 0.45;
      const orbCy = py + ph * 0.36;
      const orbR = 136;
      ctx.save();
      ctx.filter = 'blur(3.2px)';
      drawPhotorealPlanet(ctx, {
        planet: 'jupiter',
        cx: orbCx,
        cy: orbCy,
        radius: orbR,
        lonDeg: 25 + t * 3.5,
        latTiltDeg: 4,
        lightDir: [0.92, 0.04, 0.28],
        atmosphereRgb: [255, 186, 118],
        atmosphereStrength: 0.12,
      });
      // Punchy bright cream-amber sunlit highlight strictly on the right crescent
      const crescentGlow = ctx.createRadialGradient(orbCx + 68, orbCy - 4, 8, orbCx + 52, orbCy, orbR * 0.92);
      crescentGlow.addColorStop(0, 'rgba(255, 224, 178, 0.56)');
      crescentGlow.addColorStop(0.55, 'rgba(224, 116, 62, 0.24)');
      crescentGlow.addColorStop(1, 'rgba(0, 0, 0, 0)');
      ctx.globalCompositeOperation = 'screen';
      ctx.fillStyle = crescentGlow;
      ctx.beginPath();
      ctx.arc(orbCx, orbCy, orbR, 0, Math.PI * 2);
      ctx.fill();
      // Deep black mask over left unlit hemisphere so zero glow bleeds onto dark side
      ctx.globalCompositeOperation = 'source-over';
      const darkMask = ctx.createLinearGradient(orbCx - orbR, orbCy, orbCx + orbR * 0.18, orbCy);
      darkMask.addColorStop(0, 'rgba(2, 2, 4, 0.98)');
      darkMask.addColorStop(0.68, 'rgba(2, 2, 4, 0.94)');
      darkMask.addColorStop(1, 'rgba(2, 2, 4, 0)');
      ctx.fillStyle = darkMask;
      ctx.fillRect(px + 8, py + 8, pw * 0.54, ph * 0.65);
      ctx.restore();

      // Crisp off-white archival frame border
      ctx.strokeStyle = 'rgba(235, 240, 246, 0.94)';
      ctx.lineWidth = 6.0;
      ctx.strokeRect(px, py, pw, ph);

      // Authentic vintage monospace archival stamp lines at bottom of photo (soft film opacity)
      ctx.save();
      ctx.filter = 'blur(0.4px)';
      ctx.fillStyle = 'rgba(226, 214, 206, 0.76)';
      ctx.font = '500 18px "Consolas", monospace';
      ctx.textAlign = 'left';
      ctx.fillText('NASA    ARC    PIONEER 10   UNIV ARIZ', px + 132, py + ph - 158);
      ctx.fillText('RANGE:  354250   KM   HALF MOON', px + 132, py + ph - 134);
      ctx.fillText('DATA RECEIVED:  3 DEC  19:36  MIDTIME', px + 132, py + ph - 110);
      ctx.fillText('J.2 (A4)  COLOR              A73-9278', px + 132, py + ph - 86);
      ctx.restore();
      ctx.restore();

      // Right: PHOTOREAL 3D ROTATING EARTH (exact original framing radius=236, South America centered, crisp NASA clouds!)
      drawPhotorealPlanet(ctx, {
        planet: 'earth',
        cx: 1358,
        cy: 540,
        radius: 236,
        lonDeg: -60 + t * 10.5,
        latTiltDeg: -10,
        lightDir: [-0.74, -0.16, 0.65],
        atmosphereRgb: [82, 198, 255],
        atmosphereStrength: 0.72,
      });
    } else {
      // ================== SHOT 2 (2.0s - 8.0s): DEEP-NAVY JOVIAN ORBITS + 1979 STAMP + VOYAGER ==================
      const st = t - 2.0; // 0.0 -> 6.0s
      const cx = 960;
      const cy = 540;

      // Four crisp dashed concentric orbits matching calm documentary moon angular rates!
      const orbits = [
        { name: 'IO', r: 152, a0: -Math.PI * 0.56, spd: -0.042, lblOffY: 38 },
        { name: 'EUROPA', r: 224, a0: -Math.PI * 0.53, spd: -0.030, lblOffY: -36 },
        { name: 'GANYMEDE', r: 336, a0: Math.PI * 0.90, spd: -0.022, lblOffY: 42 },
        { name: 'CALLISTO', r: 512, a0: Math.PI * 0.04, spd: 0.028, lblOffY: -36 },
      ];

      ctx.save();
      for (const orb of orbits) {
        ctx.strokeStyle = 'rgba(214, 228, 246, 0.64)';
        ctx.lineWidth = 1.45;
        ctx.setLineDash([5, 6]);
        ctx.beginPath();
        ctx.arc(cx, cy, orb.r, 0, Math.PI * 2);
        ctx.stroke();
      }
      ctx.setLineDash([]);

      // Rich muted documentary purple Jupiter core (#6E32DF) + tracked warm cream label below
      ctx.fillStyle = '#6E32DF';
      ctx.beginPath();
      ctx.arc(cx, cy, 49, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#E6E67C';
      ctx.font = '500 32px "Inter", sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('J U P I T E R', cx, cy + 78);

      // Orbiting solid white Galilean moons + clean editorial labels
      for (const orb of orbits) {
        const ang = orb.a0 + st * orb.spd;
        const mx = cx + Math.cos(ang) * orb.r;
        const my = cy + Math.sin(ang) * orb.r;

        ctx.fillStyle = '#EEF2F8';
        ctx.beginPath();
        ctx.arc(mx, my, 15.5, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = '#E6E67C';
        ctx.font = '500 25px "Inter", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText(orb.name, mx, my + orb.lblOffY);
      }

      // Voyager spacecraft curving smoothly in from bottom-right (starts st = 2.0s -> 6.0s!)
      const voyProg = easeInOutCubic(win(st, 1.9, 4.1));
      if (voyProg > 0.005) {
        const vx = 1860 - voyProg * 525;
        const vy = 855 - Math.pow(voyProg, 1.15) * 475;

        // Short delicate trajectory wake behind Voyager (zero long line cutting corner)
        ctx.strokeStyle = 'rgba(205, 222, 246, 0.26)';
        ctx.lineWidth = 1.1;
        ctx.beginPath();
        const uStart = Math.max(0, voyProg - 0.16);
        for (let k = 0; k <= 12; k++) {
          const u = uStart + (k / 12) * (voyProg - uStart);
          const tx = 1860 - u * 525;
          const ty = 855 - Math.pow(u, 1.15) * 475;
          if (k === 0) ctx.moveTo(tx, ty);
          else ctx.lineTo(tx, ty);
        }
        ctx.stroke();

        // Crisp double targeting reticle around miniature Voyager dish
        ctx.strokeStyle = 'rgba(218, 228, 245, 0.56)';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.arc(vx, vy, 54, 0, Math.PI * 2);
        ctx.stroke();
        ctx.strokeStyle = 'rgba(218, 228, 245, 0.28)';
        ctx.beginPath();
        ctx.arc(vx, vy, 34, 0, Math.PI * 2);
        ctx.stroke();

        // Crisp stylized miniature Voyager dish + RTG boom
        ctx.save();
        ctx.translate(vx, vy);
        ctx.rotate(-0.45);
        ctx.fillStyle = '#EBF2FA';
        ctx.beginPath();
        ctx.ellipse(-4, -2, 16, 9, -0.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#FFD466';
        ctx.lineWidth = 2.0;
        ctx.beginPath();
        ctx.moveTo(4, 2);
        ctx.lineTo(24, 14);
        ctx.moveTo(2, -4);
        ctx.lineTo(18, -18);
        ctx.stroke();
        ctx.restore();

        ctx.fillStyle = '#EEF2F8';
        ctx.font = '500 26px "Inter", sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('V O Y A G E R', vx, vy + 78);
      }

      // Giant bold editorial white "1979" stamp wiping left-to-right (st = 2.38s -> 2.90s = mid-wipe at t=4.5s matching original!)
      const wipe = easeOutCubic(win(st, 2.38, 0.52));
      if (wipe > 0.01) {
        const bx = 796;
        const by = 874;
        const bw = 328;
        const bh = 168;
        ctx.save();
        ctx.beginPath();
        ctx.rect(bx, by, bw * clamp01(wipe), bh);
        ctx.clip();

        ctx.fillStyle = '#D9DCE0';
        ctx.fillRect(bx, by, bw, bh);
        ctx.fillStyle = '#020F22';
        ctx.font = '700 124px "Inter", sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('1979', bx + bw * 0.5, by + bh * 0.54);
        ctx.restore();
      }
      ctx.restore();
    }
  }, [frame, fps, height, ready, stars, width]);

  return (
    <div style={{ width, height, backgroundColor: '#000816', position: 'relative' }}>
      <canvas ref={canvasRef} width={width} height={height} style={{ display: 'block' }} />
    </div>
  );
};
