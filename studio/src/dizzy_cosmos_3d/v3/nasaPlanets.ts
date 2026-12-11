import { staticFile } from 'remotion';

// ============================================================================
// LAYER 1 REUSABLE MOAT ENGINE: PHOTOREAL 3D NASA PLANETS & ARCHIVAL ASSETS
// Uses 100% Free NASA Public Domain / CC-BY-4.0 2K equirectangular texture maps
// with true deterministic 3D ray-sphere normal shading, day/night terminator,
// Rayleigh atmospheric Fresnel rim, and subtle ocean specular sheen!
// Built ONCE -> reusable across 100 episodes (Earth, Moon, Sun, Jupiter, Europa).
// ============================================================================

export type PlanetKey = 'earth' | 'earthClouds' | 'moon' | 'sun' | 'jupiter' | 'europa';

export interface LoadedTextureData {
  width: number;
  height: number;
  data: Uint8ClampedArray;
}

export interface MoatAssetPack {
  textures: Partial<Record<PlanetKey, LoadedTextureData>>;
  apolloStill: HTMLImageElement | null;
}

const PLANET_FILES: Record<PlanetKey, string> = {
  earth: 'assets/dc01_moat/earth_nasa.jpg',
  earthClouds: 'assets/dc01_moat/earth_clouds_overlay_nasa.jpg',
  moon: 'assets/dc01_moat/moon_nasa_alt.jpg',
  sun: 'assets/dc01_moat/sun_nasa.jpg',
  jupiter: 'assets/dc01_moat/jupiter_nasa.jpg',
  europa: 'assets/dc01_moat/europa_nasa.jpg',
};

const APOLLO_STILL_FILE = 'assets/dc01_moat/apollo15_frame_nasa.jpg';

let cachedPackPromise: Promise<MoatAssetPack> | null = null;
let cachedPackSync: MoatAssetPack | null = null;

function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new Image();
    img.crossOrigin = 'anonymous';
    img.onload = () => resolve(img);
    img.onerror = (err) => reject(err);
    img.src = src;
  });
}

function extractTexturePixels(img: HTMLImageElement, maxW = 1024): LoadedTextureData {
  const scale = Math.min(1, maxW / img.width);
  const w = Math.max(64, Math.round(img.width * scale));
  const h = Math.max(32, Math.round(img.height * scale));
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const g = c.getContext('2d');
  if (!g) {
    return { width: w, height: h, data: new Uint8ClampedArray(w * h * 4) };
  }
  g.drawImage(img, 0, 0, w, h);
  const id = g.getImageData(0, 0, w, h);
  return { width: w, height: h, data: id.data };
}

export function getMoatAssetsSync(): MoatAssetPack | null {
  return cachedPackSync;
}

export function preloadMoatAssets(keys: PlanetKey[] = ['earth', 'moon', 'sun']): Promise<MoatAssetPack> {
  if (cachedPackPromise) return cachedPackPromise;
  const fullKeys = Array.from(
    new Set<PlanetKey>(keys.includes('earth') ? [...keys, 'earthClouds'] : keys)
  );
  cachedPackPromise = (async () => {
    const pack: MoatAssetPack = { textures: {}, apolloStill: null };
    await Promise.all([
      ...fullKeys.map(async (k) => {
        try {
          const img = await loadImage(staticFile(PLANET_FILES[k]));
          pack.textures[k] = extractTexturePixels(img, k === 'earth' || k === 'earthClouds' ? 1280 : 1024);
        } catch {
          // Graceful fallback if texture unavailable
        }
      }),
      (async () => {
        try {
          pack.apolloStill = await loadImage(staticFile(APOLLO_STILL_FILE));
        } catch {
          pack.apolloStill = null;
        }
      })(),
    ]);
    cachedPackSync = pack;
    return pack;
  })();
  return cachedPackPromise;
}

// Reusable scratch offscreen canvas per size bucket to avoid GC churn across frames
let scratchCanvas: HTMLCanvasElement | null = null;

function getScratchCanvas(size: number): HTMLCanvasElement {
  if (!scratchCanvas) {
    scratchCanvas = document.createElement('canvas');
  }
  if (scratchCanvas.width !== size || scratchCanvas.height !== size) {
    scratchCanvas.width = size;
    scratchCanvas.height = size;
  }
  return scratchCanvas;
}

export interface PhotorealPlanetOpts {
  planet: PlanetKey;
  cx: number;
  cy: number;
  radius: number;
  lonDeg: number;
  latTiltDeg?: number;
  alpha?: number;
  lightDir?: [number, number, number];
  atmosphereRgb?: [number, number, number];
  atmosphereStrength?: number;
  selfLit?: boolean;
}

/**
 * Deterministic photoreal 3D ray-traced sphere renderer from NASA 2K equirectangular maps.
 * Produces real directional terminator shadows, Rayleigh atmosphere Fresnel limb glow,
 * subtle ocean specular glint, and crisp anti-aliased edge on #000000 or #020F22 space!
 */
export function drawPhotorealPlanet(
  ctx: CanvasRenderingContext2D,
  opts: PhotorealPlanetOpts
): boolean {
  const pack = cachedPackSync;
  const tex = pack?.textures[opts.planet];
  if (!tex || opts.radius < 4 || (opts.alpha ?? 1) <= 0.01) return false;

  const { cx, cy, radius, lonDeg } = opts;
  const alpha = opts.alpha ?? 1.0;
  const latTilt = ((opts.latTiltDeg ?? 16) * Math.PI) / 180;
  const lonRad = (lonDeg * Math.PI) / 180;
  const selfLit = Boolean(opts.selfLit || opts.planet === 'sun');

  const rawL = opts.lightDir ?? [-0.76, -0.18, 0.62];
  const lLen = Math.hypot(rawL[0], rawL[1], rawL[2]) || 1;
  const lx = rawL[0] / lLen;
  const ly = rawL[1] / lLen;
  const lz = rawL[2] / lLen;

  const atmoRgb =
    opts.atmosphereRgb ??
    (opts.planet === 'earth'
      ? [78, 194, 255]
      : opts.planet === 'sun'
        ? [255, 186, 72]
        : [190, 210, 230]);
  const atmoStrength =
    opts.atmosphereStrength ?? (opts.planet === 'earth' ? 0.78 : opts.planet === 'sun' ? 1.0 : 0.14);

  const cosTilt = Math.cos(latTilt);
  const sinTilt = Math.sin(latTilt);

  const pad = 2;
  const rInt = Math.ceil(radius);
  const size = (rInt + pad) * 2;
  const sc = getScratchCanvas(size);
  const sctx = sc.getContext('2d');
  if (!sctx) return false;

  const imgData = sctx.createImageData(size, size);
  const dst = imgData.data;
  const src = tex.data;
  const tw = tex.width;
  const th = tex.height;
  const cloudsTex = opts.planet === 'earth' ? pack?.textures.earthClouds : undefined;
  const cSrc = cloudsTex?.data;
  const cw = cloudsTex?.width ?? 0;
  const ch = cloudsTex?.height ?? 0;
  const center = rInt + pad;
  const invR = 1 / radius;
  const twoPi = Math.PI * 2;
  const invTwoPi = 1 / twoPi;
  const invPi = 1 / Math.PI;

  // Half-vector for ultra-subtle ocean diffuse sheen (zero plastic marble blob!)
  const hx = lx;
  const hy = ly;
  const hz = lz + 1.0;
  const hLen = Math.hypot(hx, hy, hz) || 1;
  const hnx = hx / hLen;
  const hny = hy / hLen;
  const hnz = hz / hLen;

  for (let py = 0; py < size; py++) {
    const dy = (py + 0.5 - center) * invR;
    const dy2 = dy * dy;
    if (dy2 > 1.04) continue;
    for (let px = 0; px < size; px++) {
      const dx = (px + 0.5 - center) * invR;
      const r2 = dx * dx + dy2;
      if (r2 >= 1.03) continue;

      // Crisp 1.4px anti-aliased sphere edge
      const dist = Math.sqrt(r2);
      const edgePx = (1.0 - dist) * radius;
      const edgeA = edgePx >= 1.2 ? 1.0 : edgePx <= -0.4 ? 0.0 : (edgePx + 0.4) / 1.6;
      if (edgeA <= 0.004) continue;

      const clampedR2 = r2 > 0.9999 ? 0.9999 : r2;
      const nx = dx;
      const ny = dy;
      const nz = Math.sqrt(1.0 - clampedR2);

      // Apply axial tilt around X axis
      const ty = ny * cosTilt - nz * sinTilt;
      const tz = ny * sinTilt + nz * cosTilt;
      const tx = nx;

      // Equirectangular spherical coordinates
      const lat = Math.asin(Math.max(-1, Math.min(1, -ty)));
      const lon = Math.atan2(tx, tz) + lonRad;

      let u = lon * invTwoPi + 0.5;
      u = u - Math.floor(u);
      const v = 0.5 - lat * invPi;

      // Fast bilinear sampling for crisp 4K-smooth planetary detail
      const fx = u * (tw - 1);
      const fy = Math.max(0, Math.min(th - 1.001, v * (th - 1)));
      const x0 = fx | 0;
      const y0 = fy | 0;
      const x1 = x0 + 1 < tw ? x0 + 1 : 0;
      const y1 = y0 + 1 < th ? y0 + 1 : th - 1;
      const wx = fx - x0;
      const wy = fy - y0;
      const i00 = (y0 * tw + x0) * 4;
      const i10 = (y0 * tw + x1) * 4;
      const i01 = (y1 * tw + x0) * 4;
      const i11 = (y1 * tw + x1) * 4;

      const w00 = (1 - wx) * (1 - wy);
      const w10 = wx * (1 - wy);
      const w01 = (1 - wx) * wy;
      const w11 = wx * wy;

      let r = src[i00] * w00 + src[i10] * w10 + src[i01] * w01 + src[i11] * w11;
      let g = src[i00 + 1] * w00 + src[i10 + 1] * w10 + src[i01 + 1] * w01 + src[i11 + 1] * w11;
      let b = src[i00 + 2] * w00 + src[i10 + 2] * w10 + src[i01 + 2] * w01 + src[i11 + 2] * w11;

      if (selfLit) {
        // Real solar limb darkening (bright white-gold center, rich fiery orange edge!)
        const limb = Math.pow(nz, 0.42);
        r = Math.min(255, r * (0.72 + 0.48 * limb) + 32 * limb);
        g = Math.min(255, g * (0.52 + 0.65 * limb) + 18 * limb);
        b = Math.min(255, b * (0.35 + 0.72 * limb));
      } else {
        let cloudAlpha = 0;
        // 1080p-calibrated NASA photographic Earth color + REAL 2K NASA satellite clouds!
        if (opts.planet === 'earth') {
          const isOcean = b > r * 1.15 && b > g * 1.15 && r < 45;
          if (isOcean) {
            // Photographic NASA slate-teal ocean (NOT neon cobalt!)
            r = r * 0.72 + 16;
            g = g * 1.18 + 66;
            b = Math.min(220, b * 1.15 + 90);
          } else {
            // Desaturate land ~20% toward documentary olive/sage/ochre (no neon lime!)
            const luma = 0.299 * r + 0.587 * g + 0.114 * b;
            r = Math.min(235, luma * 0.24 + r * 0.78 + 8);
            g = Math.min(235, luma * 0.24 + g * 0.74 + 6);
            b = Math.min(235, luma * 0.28 + b * 0.72 + 4);
          }

          // Sample REAL 2K NASA Visible Earth swirling satellite cloud map!
          if (cSrc && cw > 0 && ch > 0) {
            let cu = u + 0.04;
            cu = cu - Math.floor(cu);
            const cfx = cu * (cw - 1);
            const cfy = Math.max(0, Math.min(ch - 1.001, v * (ch - 1)));
            const cx0 = cfx | 0;
            const cy0 = cfy | 0;
            const cx1 = cx0 + 1 < cw ? cx0 + 1 : 0;
            const cy1 = cy0 + 1 < ch ? cy0 + 1 : ch - 1;
            const cwx = cfx - cx0;
            const cwy = cfy - cy0;
            const ci00 = (cy0 * cw + cx0) * 4;
            const ci10 = (cy0 * cw + cx1) * 4;
            const ci01 = (cy1 * cw + cx0) * 4;
            const ci11 = (cy1 * cw + cx1) * 4;
            const cVal =
              cSrc[ci00] * (1 - cwx) * (1 - cwy) +
              cSrc[ci10] * cwx * (1 - cwy) +
              cSrc[ci01] * (1 - cwx) * cwy +
              cSrc[ci11] * cwx * cwy;

            // Crisp NASA Visible Earth swirling satellite cloud systems + subtle ground shadow
            const cNorm = Math.max(0, Math.min(1, (cVal - 20) / 205));
            cloudAlpha = Math.pow(cNorm, 1.04) * 0.90;
            if (cloudAlpha > 0.01) {
              const shadowDim = 1.0 - cloudAlpha * 0.14;
              r = r * shadowDim * (1 - cloudAlpha) + 234 * cloudAlpha;
              g = g * shadowDim * (1 - cloudAlpha) + 240 * cloudAlpha;
              b = b * shadowDim * (1 - cloudAlpha) + 246 * cloudAlpha;
            }
          }
        }

        // True Space-Race photographic directional sunlight + visible subtle earthshine on night hemisphere!
        const ndl = nx * lx + ny * ly + nz * lz;
        const lit = Math.max(0, ndl);
        // Subtle 7.8% twilight earthshine so right-limb silhouette remains visible in both Color and B&W!
        const diffuse = 0.078 + Math.pow(lit, 0.78) * 1.01;

        // Ultra-subtle diffuse ocean sheen (zero fake plastic white orb!)
        let spec = 0;
        if (opts.planet === 'earth' && b > r * 1.2 && lit > 0.15 && cloudAlpha < 0.35) {
          const ndh = Math.max(0, nx * hnx + ny * hny + nz * hnz);
          spec = Math.pow(ndh, 14) * 12 * lit * (1 - cloudAlpha);
        }

        // Razor-crisp internal Fresnel Rayleigh atmosphere limb strictly on sunlit hemisphere!
        const sunRimGate = Math.max(0, Math.min(1, (ndl + 0.14) * 2.1));
        const fresnel = Math.pow(1.0 - nz, 4.4) * (opts.planet === 'earth' ? 0.56 : atmoStrength) * sunRimGate;

        r = Math.min(255, r * diffuse + spec + atmoRgb[0] * fresnel);
        g = Math.min(255, g * diffuse + spec + atmoRgb[1] * fresnel);
        b = Math.min(255, b * diffuse + spec + atmoRgb[2] * fresnel);
      }

      const oi = (py * size + px) * 4;
      dst[oi] = r;
      dst[oi + 1] = g;
      dst[oi + 2] = b;
      dst[oi + 3] = Math.round(edgeA * 255);
    }
  }

  sctx.putImageData(imgData, 0, 0);

  ctx.save();
  ctx.globalAlpha = alpha;

  // Outer solar corona ONLY for self-lit Sun (zero fuzzy white glow halo on rocky/Earth planets!)
  if (selfLit && atmoStrength > 0.2) {
    const haloCx = cx;
    const haloCy = cy;
    const outerR = radius * 1.52;
    const halo = ctx.createRadialGradient(haloCx, haloCy, radius * 0.84, haloCx, haloCy, outerR);
    halo.addColorStop(0, `rgba(${atmoRgb[0]}, ${atmoRgb[1]}, ${atmoRgb[2]}, 0.62)`);
    halo.addColorStop(0.5, `rgba(${atmoRgb[0]}, ${atmoRgb[1]}, ${atmoRgb[2]}, 0.22)`);
    halo.addColorStop(1, 'rgba(0, 0, 0, 0)');
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc(haloCx, haloCy, outerR, 0, Math.PI * 2);
    ctx.fill();
  }

  ctx.drawImage(sc, cx - center, cy - center);

  // Ultra-crisp 1.5px sunlit atmospheric scattering rim on Earth (NO blurry wide aura!)
  if (opts.planet === 'earth') {
    const sunAng = Math.atan2(ly, lx);
    ctx.strokeStyle = 'rgba(145, 214, 248, 0.34)';
    ctx.lineWidth = Math.max(1.2, radius * 0.008);
    ctx.beginPath();
    ctx.arc(cx, cy, radius + 0.3, sunAng - 1.05, sunAng + 1.05);
    ctx.stroke();
  }
  ctx.restore();
  return true;
}
