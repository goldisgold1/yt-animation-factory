/**
 * scale: bodies side by side, to scale by radius (the pilot's "core vs Moon" shot). The largest body is drawn
 * `largestPx` px in radius; the rest scale by radiusKm. A body is a turning 3D ball: "molten" (painted molten
 * metal with a warm halo) or "textured" (a map texture, e.g. the LRO Moon), lit by one hard sun.
 */
import React, { useEffect, useMemo, useState } from 'react';
import { AbsoluteFill, cancelRender, continueRender, delayRender, random, staticFile } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import * as THREE from 'three';
import { FirstDrawSignal, GH, GW, GlobeStars, useFirstDraw } from '../episodes/dc02_mercury/MercuryGlobe';
import { evalStars } from './GlobeShot';
import type { ShotCtx } from './time';
import type { ScaleShot as ScaleShotSpec } from './types';
import { Decor, Ground2D, Label, Overlay, labelT } from './ui';

/** Loads textures under studio/public, holding the render until all are ready. */
export const useTextures = (srcs: string[]): Record<string, THREE.Texture> => {
  const key = srcs.join('|');
  const [handle] = useState(() => delayRender(`textures ${key}`));
  const [texs, setTexs] = useState<Record<string, THREE.Texture>>({});
  useEffect(() => {
    if (!srcs.length) {
      continueRender(handle);
      return;
    }
    Promise.all(
      srcs.map(
        (src) =>
          new Promise<[string, THREE.Texture]>((res, rej) => {
            new THREE.TextureLoader().load(staticFile(src), (x) => {
              x.colorSpace = THREE.SRGBColorSpace;
              x.anisotropy = 8;
              res([src, x]);
            }, undefined, rej);
          }),
      ),
    )
      .then((all) => {
        setTexs(Object.fromEntries(all));
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [handle, key]); // eslint-disable-line react-hooks/exhaustive-deps
  return texs;
};

// Molten metal: seeded blobs, each also drawn one map-width left and right so the texture wraps without a seam.
// The blobs go on their own padded layer, sharp, and that layer is blurred ONCE onto the base. Blurring each of the
// 4,200 fills (a canvas filter set before drawing) froze Chrome's page for minutes when its 2D canvas ran on the CPU:
// the Colab renders of DC-02 rounds 3 and 4 hung on the first frame of the core-and-Moon shot (frames 1179 to 1185).
// The padding holds the wrapped copies, so the single blur still wraps without a seam.
export const makeMolten = (): THREE.CanvasTexture => {
  const w = 1024;
  const h = 512;
  const pad = 32;
  const layer = document.createElement('canvas');
  layer.width = w + 2 * pad;
  layer.height = h;
  const b = layer.getContext('2d')!;
  for (let i = 0; i < 1400; i++) {
    const x = random(`mo-x-${i}`) * w;
    const y = random(`mo-y-${i}`) * h;
    const r = 4 + 22 * random(`mo-r-${i}`) ** 2;
    const k = random(`mo-k-${i}`);
    b.fillStyle = k < 0.45 ? `rgba(255, ${195 + 45 * k}, 120, 0.28)` : k < 0.8 ? 'rgba(185, 75, 15, 0.24)' : 'rgba(255, 238, 200, 0.26)';
    for (const dx of [-w, 0, w]) {
      b.beginPath(); b.ellipse(x + dx + pad, y, r * 2.6, r, 0, 0, Math.PI * 2); b.fill();
    }
  }
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const g = c.getContext('2d')!;
  g.fillStyle = '#ec8a2a';
  g.fillRect(0, 0, w, h);
  g.filter = 'blur(6px)';
  g.drawImage(layer, -pad, 0);
  g.filter = 'none';
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  return t;
};

// Picture v3.1 (2026-12-18): the v3 check called the molten balls "untextured Perlin-noise placeholders". The detailed
// texture is convection cells: bright cell centres, dark cooled seams between them, larger cooler regions on top (a
// Voronoi pattern, the way a lava lake or the Sun's granulation looks). Built once per shot in plain pixels with a
// bucket grid (about 7 seeds tested per pixel), then blurred once. Seams wrap at the left and right edges. Small cells
// (1,600 on the map): large ones read as a lamp shade on a sphere.
export const makeMoltenDetail = (): THREE.CanvasTexture => {
  const w = 2048;
  const h = 1024;
  const n = 1600;
  const gx = 64;
  const gy = 32;
  const sx = [] as number[];
  const sy = [] as number[];
  const sb = [] as number[];
  const buckets: number[][] = Array.from({ length: gx * gy }, () => []);
  for (let i = 0; i < n; i++) {
    const x = random(`mv-x-${i}`) * w;
    const y = random(`mv-y-${i}`) * h;
    sx.push(x);
    sy.push(y);
    sb.push(random(`mv-b-${i}`));
    buckets[Math.min(gy - 1, Math.floor((y / h) * gy)) * gx + Math.min(gx - 1, Math.floor((x / w) * gx))].push(i);
  }
  // low-frequency field: cooler and hotter regions
  const lw = 33;
  const lh = 17;
  const low = Array.from({ length: lw * lh }, (_, k) => random(`mv-l-${k}`));
  for (let r = 0; r < lh; r++) low[r * lw + lw - 1] = low[r * lw]; // wraps left to right, no seam at u = 0
  const lowAt = (x: number, y: number) => {
    const fx = (((x % w) + w) % w / w) * (lw - 1);
    const fy = (y / h) * (lh - 1);
    const x0 = Math.floor(fx);
    const y0 = Math.floor(fy);
    const tx = fx - x0;
    const ty = fy - y0;
    const ex = tx * tx * (3 - 2 * tx);
    const ey = ty * ty * (3 - 2 * ty);
    const x1 = Math.min(lw - 1, x0 + 1);
    const y1 = Math.min(lh - 1, y0 + 1);
    const a = low[y0 * lw + x0] * (1 - ex) + low[y0 * lw + x1] * ex;
    const b = low[y1 * lw + x0] * (1 - ex) + low[y1 * lw + x1] * ex;
    return a * (1 - ey) + b * ey;
  };
  const stops = [[105, 32, 8], [170, 55, 12], [228, 110, 28], [252, 178, 72], [255, 232, 170]];
  const pos = [0, 0.28, 0.55, 0.8, 1];
  const ramp = (t: number, c: number) => {
    let k = 0;
    while (k < pos.length - 2 && t > pos[k + 1]) k++;
    const f = Math.min(1, Math.max(0, (t - pos[k]) / (pos[k + 1] - pos[k])));
    return stops[k][c] + (stops[k + 1][c] - stops[k][c]) * f;
  };
  const raw = document.createElement('canvas');
  raw.width = w;
  raw.height = h;
  const rc = raw.getContext('2d')!;
  const img = rc.createImageData(w, h);
  const cw = w / gx;
  const ch = h / gy;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      // a gentle domain warp makes the seams wander like a fluid instead of straight cell walls (periodic in x)
      const wx = x + 26 * Math.sin((y / h) * 37 + Math.sin((x / w) * Math.PI * 2 * 3) * 1.7);
      const wy = y + 22 * Math.sin((x / w) * Math.PI * 2 * 5 + (y / h) * 11);
      const bx = Math.floor((((wx % w) + w) % w) / cw);
      let d1 = 1e9;
      let d2 = 1e9;
      let best = 0;
      for (let oy = -1; oy <= 1; oy++) {
        const yy = Math.min(gy - 1, Math.max(0, Math.floor(wy / ch))) + oy;
        if (yy < 0 || yy >= gy) continue;
        for (let ox = -1; ox <= 1; ox++) {
          const xx = (bx + ox + gx) % gx;
          for (const i of buckets[yy * gx + xx]) {
            let dx = Math.abs((((wx % w) + w) % w) - sx[i]);
            if (dx > w / 2) dx = w - dx;
            const dy = wy - sy[i];
            const d = Math.sqrt(dx * dx + dy * dy);
            if (d < d1) {
              d2 = d1;
              d1 = d;
              best = i;
            } else if (d < d2) {
              d2 = d;
            }
          }
        }
      }
      let e = Math.min(1, Math.max(0, (d2 - d1) / 9));
      e = e * e * (3 - 2 * e);
      const centre = Math.min(1, Math.max(0, 1 - d1 / ((d1 + d2) / 2 + 1e-6)));
      const t = Math.min(1, e * (0.55 + 0.3 * centre + 0.15 * sb[best]) * (0.65 + 0.5 * lowAt(x, y)));
      const o = (y * w + x) * 4;
      img.data[o] = ramp(t, 0);
      img.data[o + 1] = ramp(t, 1);
      img.data[o + 2] = ramp(t, 2);
      img.data[o + 3] = 255;
    }
  }
  rc.putImageData(img, 0, 0);
  // blur once on a copy padded with the wrapped edges, so the blur does not open a seam at u = 0
  const pad = 16;
  const padded = document.createElement('canvas');
  padded.width = w + 2 * pad;
  padded.height = h;
  const pg = padded.getContext('2d')!;
  pg.filter = 'blur(2px)';
  for (const dx of [-w, 0, w]) pg.drawImage(raw, dx + pad, 0);
  pg.filter = 'none';
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const g = c.getContext('2d')!;
  g.drawImage(padded, -pad, 0);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  t.anisotropy = 4;
  return t;
};

export type Body = { kind: 'molten' | 'textured'; texture?: string; x: number; y: number; r: number; tiltX: number; spinMul: number };

export const Bodies: React.FC<{ bodies: Body[]; spin: number; uid: string; detail?: boolean }> = ({ bodies, spin, uid, detail }) => {
  const wanted = bodies.filter((b) => b.kind === 'textured' && b.texture).map((b) => b.texture as string);
  const texs = useTextures(wanted);
  // Same first-draw hold as the globe: the canvas only draws on frame changes while rendering, so draw again once the
  // textures are in and only then release the frame (else a first frame can lose the Moon).
  const releaseFirstDraw = useFirstDraw(`scale ${uid}`);
  const allLoaded = wanted.every((w) => texs[w]);
  const molten = useMemo(() => (detail ? makeMoltenDetail() : makeMolten()), [detail]);
  const cam = useMemo(() => {
    const c = new THREE.OrthographicCamera(-GW / 2, GW / 2, GH / 2, -GH / 2, 0.1, 5000);
    c.position.set(0, 0, 2000);
    return c;
  }, []);
  const halo = `${uid}-halo`;
  return (
    <AbsoluteFill>
      <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <radialGradient id={halo} cx="50%" cy="50%" r="50%">
            <stop offset="62%" stopColor="#ff9a3c" stopOpacity={0.32} />
            <stop offset="100%" stopColor="#ff9a3c" stopOpacity={0} />
          </radialGradient>
        </defs>
        {bodies.map((b, i) => (b.kind === 'molten' ? <circle key={i} cx={b.x} cy={b.y} r={b.r * 1.55} fill={`url(#${halo})`} /> : null))}
      </svg>
      <ThreeCanvas width={GW} height={GH} camera={cam} flat gl={{ alpha: true, antialias: true }} style={{ background: 'transparent' }}>
        <ambientLight intensity={0.03} />
        <directionalLight position={[-1400, 500, 900]} intensity={2.6} color="#fff6ea" />
        {bodies.map((b, i) => {
          if (b.kind === 'molten') {
            return (
              <mesh key={i} position={[b.x - GW / 2, GH / 2 - b.y, 0]} rotation={[b.tiltX, spin * b.spinMul, 0]} scale={[b.r, b.r, b.r]}>
                <sphereGeometry args={[1, 128, 96]} />
                <meshStandardMaterial map={molten} emissiveMap={molten} emissive="#ffffff" emissiveIntensity={0.75} roughness={0.55} metalness={0.2} />
              </mesh>
            );
          }
          const tex = b.texture ? texs[b.texture] : undefined;
          return tex ? (
            <mesh key={i} position={[b.x - GW / 2, GH / 2 - b.y, 0]} rotation={[b.tiltX, spin * b.spinMul, 0]} scale={[b.r, b.r, b.r]}>
              <sphereGeometry args={[1, 128, 96]} />
              <meshStandardMaterial map={tex} roughness={1} metalness={0} />
            </mesh>
          ) : null;
        })}
        {allLoaded ? <FirstDrawSignal onDrawn={releaseFirstDraw} /> : null}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

export const ScaleShot: React.FC<{ spec: ScaleShotSpec; ctx: ShotCtx }> = ({ spec, ctx }) => {
  const stars = evalStars(ctx, spec.stars);
  const maxKm = Math.max(...spec.bodies.map((b) => b.radiusKm));
  const bodies: Body[] = spec.bodies.map((b) => ({
    kind: b.kind,
    texture: b.texture,
    x: ctx.N(b.x, GW / 2),
    y: b.y ?? spec.cy,
    r: spec.largestPx * (b.radiusKm / maxKm),
    tiltX: b.tiltX ?? 0.1,
    spinMul: b.spinMul ?? 1,
  }));
  const spin = ctx.N(spec.spin, 0);
  return (
    <AbsoluteFill>
      {spec.ground !== false ? <Ground2D /> : null}
      <GlobeStars dx={stars.dx} dy={stars.dy} fade={stars.fade} />
      <Bodies bodies={bodies} spin={spin} uid={ctx.uid} detail={spec.moltenDetail} />
      <Overlay>
        {spec.bodies.map((b, i) =>
          (b.labels ?? []).map((l, j) => (
            <Label key={`${i}-${j}`} x={bodies[i].x + (l.dx ?? 0)} y={spec.cy + spec.largestPx + (l.dy ?? 0)} text={l.text}
              t={labelT(ctx, l)} size={l.size} anchor={l.anchor ?? 'middle'} box={l.box} />
          )),
        )}
      </Overlay>
      <Decor ctx={ctx} spec={spec} />
    </AbsoluteFill>
  );
};
