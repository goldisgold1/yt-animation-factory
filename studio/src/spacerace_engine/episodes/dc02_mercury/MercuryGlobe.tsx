/**
 * DC-02 pilot: photoreal Mercury with an optional quarter slice pulled out to show the core (quality budget tiers A and B).
 *
 * Look: the approved 3D match test (MT3D_JupiterReveal.tsx, owner yes 2026-12-17): one hard sun, black space, a
 * Lommel-Seeliger-like light law 2^b * mu^a / (mu + nv)^b, a feathered sunlit limb with a 3 px glow, faint stars, and a
 * 0.5 px soft focus. Map: NASA/JHUAPL/Carnegie MESSENGER "Enhanced Color Mercury Map" PIA17386 (public domain),
 * desaturated in the shader so the planet reads grey-brown like MESSENGER's real camera frames (PIA11412); the
 * cutaway is an illustration and is labelled so on screen.
 *
 * Interior (research pack findings 6 and 7): the metallic core reaches about 85% of the radius; the rocky shell is
 * about 400 km; a solid inner core about half the core's radius (0.3 to 0.7 measured).
 *
 * The slice is the octant x > 0, y > 0, z > 0 of the planet's own frame (the classic textbook cutaway: three
 * quarter-disc faces meeting at the centre). Round 1 removed a vertical quarter instead; from the front its two half
 * discs read as an egg. The planet is clipped to remove the octant and a second copy clipped to keep only it is moved
 * away by `slice` (0 = in place, 1 = gone).
 * Deterministic: everything is a function of the props, which the caller derives from the frame clock.
 */
import React, { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { AbsoluteFill, cancelRender, continueRender, delayRender, random, staticFile } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import type { ThreeElements } from '@react-three/fiber';
import { useThree } from '@react-three/fiber';
import * as THREE from 'three';

declare module 'react' {
  namespace JSX {
    interface IntrinsicElements extends ThreeElements {}
  }
}

export const GW = 1920;
export const GH = 1080;
const FOV = 25;
const F_PX = GH / 2 / Math.tan(THREE.MathUtils.degToRad(FOV / 2));

export const R_CORE = 0.85;
export const R_INNER = 0.42;
export const R_SHELL_KM = 400;

export type GlobeView = {
  cx: number; // planet centre on screen, px
  cy: number;
  radiusPx: number; // planet radius on screen, px
  yaw: number; // degrees, planet turn about its axis (map longitude toward the camera)
  tilt: number; // degrees, planet axis leaning toward the camera (positive shows the north pole)
  roll: number; // degrees, in the picture plane
  sun: [number, number, number]; // direction toward the sun, camera space (x right, y up, z toward the viewer)
  expo: number; // 1 = normal exposure
  cut: boolean; // remove the octant slice
  slice: number; // 0..1, how far the removed slice has moved away (0 = still in place)
  sliceDir: [number, number, number]; // camera-space push added to the octant's own direction as the slice leaves
  relief: number; // crater relief from the map's brightness (0 = flat); shows most under a low, grazing sun
  halo?: number; // strength of the warm limb halation (default 1); DC-02 v3.3 lowers it on the hook's globes
  reliefSmooth?: number; // relief slope over this many steps on a blurred mip (default 1, as before); removes JPEG speckle
  reliefExact?: boolean; // relief taps blended in float in the shader (texelFetch), not by the GPU's low-precision filter
  sat?: number; // colour saturation (default GRADE.sat, Mercury's grey-tan); Earth needs about 0.9 (DC-02 hook pilot, 2026-12-18)
  haloColor?: [number, number, number]; // limb glow colour (default warm); a thin blue atmosphere for Earth (hook pilot round 2)
};

export const GLOBE_DEFAULTS: GlobeView = {
  cx: GW / 2,
  cy: GH / 2,
  radiusPx: 380,
  yaw: 0,
  tilt: 10,
  roll: 0,
  sun: [-0.8, 0.3, 0.55],
  expo: 1,
  cut: false,
  slice: 0,
  sliceDir: [0.6, 0.35, 0],
  relief: 6,
};

export const MERCURY_MAP = 'spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg';

const GRADE = {
  expo: 1.15,
  sat: 0.06, // round 2: 0.16 still showed the enhanced map's blues; MESSENGER's real frames are grey-tan
  warm: [1.06, 1.0, 0.91] as [number, number, number],
  con: 1.35,
  litA: 1.0,
  litB: 1.0,
  shoulder: 3.2,
  wrap: 0.1, // round 2: a softer terminator, as in MT3D (the judge read the hard shadow edge as a lopsided egg)
  night: [0.0, 0.8 / 255, 2.0 / 255] as [number, number, number],
  // Cinematic pass (owner, 2026-12-17: "cinematic nasa, dune feels", "christopher nolan type of color"): a soft toe
  // that sinks the shadows to black, and a split tone, cool steel in the shadows and warm amber in the light.
  toe: 0.035,
  splitSh: [-0.07, 0.0, 0.07] as [number, number, number],
  splitHi: [0.07, 0.025, -0.06] as [number, number, number],
};

export const planetQuat = (v: Pick<GlobeView, 'yaw' | 'tilt' | 'roll'>): THREE.Quaternion => {
  const d = Math.PI / 180;
  const qr = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), v.roll * d);
  const qx = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), v.tilt * d);
  const qy = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), v.yaw * d);
  return qr.multiply(qx).multiply(qy);
};

export const cameraDistance = (radiusPx: number) => Math.sqrt(1 + (F_PX / radiusPx) ** 2);

/** Screen position (px) of a point given in the planet's own frame (radius 1), for labels drawn over the 3D. */
export const projectLocal = (p: [number, number, number], v: GlobeView, offset?: THREE.Vector3): { x: number; y: number } => {
  const w = new THREE.Vector3(...p).applyQuaternion(planetQuat(v));
  if (offset) w.add(offset);
  const d = cameraDistance(v.radiusPx);
  const z = d - w.z;
  return { x: v.cx + (F_PX * w.x) / z, y: v.cy - (F_PX * w.y) / z };
};

const vertexShader = /* glsl */ `
  #include <clipping_planes_pars_vertex>
  varying vec3 vLocal;
  void main() {
    vLocal = position;
    vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * mvPosition;
    #include <clipping_planes_vertex>
  }
`;

// GRAV_TINT (defined only when a shot asks for a gravity map, so every other shot compiles the same program as
// before): an illustrative gravity map, smooth value noise on the sphere coloured low blue to high red, painted on
// from north to south (or west to east) as uGravReveal goes 0 to 1, with a faint bright line at the painting front.
// It is not measured data; shots that use it are tagged "Illustration".
const fragmentShader = /* glsl */ `
  #include <clipping_planes_pars_fragment>
  uniform sampler2D uMap;
  uniform vec3 uSun;
  uniform vec3 uCam;
  uniform float uExpo, uSat, uCon, uLitA, uLitB, uShoulder, uWrap, uRelief, uToe, uReliefPx, uExact;
  uniform vec2 uTexel;
  uniform vec3 uWarm, uNight, uSplitSh, uSplitHi;
  varying vec3 vLocal;
  const vec3 LW = vec3(0.2126, 0.7152, 0.0722);
  vec3 s2l(vec3 c) { return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
  vec3 l2s(vec3 c) { c = max(c, 0.0); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }
  #ifdef GRAV_TINT
  uniform float uGravAmt, uGravReveal, uGravDetail, uGravSweep, uGravLon0, uGravSeed;
  float gHash(vec3 p) {
    p = fract(p * 0.3183099 + vec3(0.11, 0.17, 0.13) * uGravSeed);
    p *= 17.0;
    return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
  }
  float gNoise(vec3 x) {
    vec3 i = floor(x);
    vec3 f = fract(x);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(mix(gHash(i), gHash(i + vec3(1.0, 0.0, 0.0)), f.x), mix(gHash(i + vec3(0.0, 1.0, 0.0)), gHash(i + vec3(1.0, 1.0, 0.0)), f.x), f.y),
               mix(mix(gHash(i + vec3(0.0, 0.0, 1.0)), gHash(i + vec3(1.0, 0.0, 1.0)), f.x), mix(gHash(i + vec3(0.0, 1.0, 1.0)), gHash(i + vec3(1.0, 1.0, 1.0)), f.x), f.y), f.z);
  }
  float gField(vec3 n) {
    float fr = 1.5 * uGravDetail;
    float am = 0.5;
    float pers = min(0.42 + 0.08 * uGravDetail, 0.66);
    float s = 0.0;
    float w = 0.0;
    for (int k = 0; k < 5; k++) {
      s += am * (gNoise(n * fr + float(k) * 7.31) * 2.0 - 1.0);
      w += am;
      fr *= 2.03;
      am *= pers;
    }
    return s / w;
  }
  // diverging: strong lows deep blue, strong highs red, near zero a pale neutral that is mostly left see-through
  vec3 gRamp(float v) {
    vec3 c0 = vec3(0.10, 0.24, 0.95);
    vec3 c1 = vec3(0.22, 0.66, 1.0);
    vec3 c2 = vec3(0.86, 0.88, 0.86);
    vec3 c3 = vec3(1.0, 0.78, 0.24);
    vec3 c4 = vec3(1.0, 0.30, 0.14);
    float x = clamp(v * 0.5 + 0.5, 0.0, 1.0) * 4.0;
    return x < 1.0 ? mix(c0, c1, x) : x < 2.0 ? mix(c1, c2, x - 1.0) : x < 3.0 ? mix(c2, c3, x - 2.0) : mix(c3, c4, x - 3.0);
  }
  #endif
  // GPU speckle test (2026-12-19): hardware bilinear filtering keeps only a few bits of sub-texel position, so the
  // relief's height differences (taps under a pixel apart, times uRelief) turn its rounding steps into speckle on
  // GPU renders while software (swangle) filters in float. hExact blends the four texels itself, in float.
  float hTexel(ivec2 q, int lod, ivec2 sz) {
    q.x = (q.x % sz.x + sz.x) % sz.x;
    q.y = clamp(q.y, 0, sz.y - 1);
    return dot(s2l(texelFetch(uMap, q, lod).rgb), LW);
  }
  float hExact(vec2 uv, float footTexels) {
    ivec2 sz0 = textureSize(uMap, 0);
    int lod = int(clamp(floor(log2(max(footTexels, 1.0))), 0.0, 12.0));
    ivec2 sz = textureSize(uMap, lod);
    vec2 p = uv * vec2(sz) - 0.5;
    vec2 fl = floor(p);
    vec2 f = p - fl;
    ivec2 i0 = ivec2(fl);
    float a = hTexel(i0, lod, sz), b = hTexel(i0 + ivec2(1, 0), lod, sz);
    float c = hTexel(i0 + ivec2(0, 1), lod, sz), d = hTexel(i0 + ivec2(1, 1), lod, sz);
    return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
  }
  void main() {
    #include <clipping_planes_fragment>
    vec3 n = normalize(vLocal);
    float lat = asin(clamp(n.y, -1.0, 1.0));
    float phi = atan(n.x, n.z);
    float u = 0.5 + phi / 6.28318530718;
    float v = 0.5 + lat / 3.14159265359;
    vec2 uvA = vec2(fract(u), v);
    vec2 uvB = vec2(fract(u + 0.5) - 0.5, v);
    vec2 dxA = dFdx(uvA), dyA = dFdy(uvA), dxB = dFdx(uvB), dyB = dFdy(uvB);
    bool useB = (abs(dxB.x) + abs(dyB.x)) < (abs(dxA.x) + abs(dyA.x));
    vec2 uvC = useB ? uvB : uvA;
    vec2 gx = useB ? dxB : dxA;
    vec2 gy = useB ? dyB : dyA;
    vec3 tex = textureGrad(uMap, uvC, gx, gy).rgb;
    // Relief: the map's brightness read as height (craters, rims and ridges), its slope tilts the normal. Real relief
    // is what a grazing sun needs to throw shadows; the step is at least one screen pixel so it never shimmers.
    // uReliefPx > 1 (reliefSmooth): measure the slope over that many steps on a blurred mip of the map. At 1 step a
    // magnified map's JPEG blocks became bumps: speckle on close globes (DC-02 v5 check, 2026-12-18).
    vec2 st = max(uTexel * uReliefPx, vec2(length(gx) + length(gy)) * 0.5);
    vec2 hgx = gx, hgy = gy;
    if (uReliefPx > 1.0) {
      vec2 px = uTexel / 1.5 * uReliefPx;
      hgx = vec2(max(length(gx), px.x), 0.0);
      hgy = vec2(0.0, max(length(gy), px.y));
    }
    float hE, hW, hN, hS;
    if (uExact > 0.5) {
      float foot = max(length(hgx), length(hgy)) * float(textureSize(uMap, 0).x);
      hE = hExact(uvC + vec2(st.x, 0.0), foot);
      hW = hExact(uvC - vec2(st.x, 0.0), foot);
      hN = hExact(uvC + vec2(0.0, st.y), foot);
      hS = hExact(uvC - vec2(0.0, st.y), foot);
    } else {
      hE = dot(s2l(textureGrad(uMap, uvC + vec2(st.x, 0.0), hgx, hgy).rgb), LW);
      hW = dot(s2l(textureGrad(uMap, uvC - vec2(st.x, 0.0), hgx, hgy).rgb), LW);
      hN = dot(s2l(textureGrad(uMap, uvC + vec2(0.0, st.y), hgx, hgy).rgb), LW);
      hS = dot(s2l(textureGrad(uMap, uvC - vec2(0.0, st.y), hgx, hgy).rgb), LW);
    }
    vec3 east = vec3(n.z, 0.0, -n.x);
    east = length(east) > 1e-4 ? normalize(east) : vec3(1.0, 0.0, 0.0);
    vec3 north = normalize(cross(n, east));
    vec3 nb = normalize(n - uRelief * ((hE - hW) * east + (hN - hS) * north));
    vec3 a = s2l(tex);
    float la = dot(a, LW);
    a = vec3(la) + (a - vec3(la)) * uSat;
    a = max(a, vec3(1e-4));
    a = 0.18 * pow(a / 0.18, vec3(uCon)) * uWarm;
    float muBase = max((dot(n, uSun) + uWrap) / (1.0 + uWrap), 0.0);
    float muRel = max((dot(nb, uSun) + uWrap) / (1.0 + uWrap), 0.0);
    // relief only shades where the sphere is lit, so the night side stays clean black
    float mu = mix(muBase, muRel, smoothstep(0.0, 0.08, muBase));
    vec3 vdir = normalize(uCam - n);
    float nvRaw = dot(n, vdir);
    float nv = clamp(nvRaw, 0.12, 1.0);
    float lit = pow(2.0, uLitB) * pow(mu, uLitA) / pow(mu + nv, uLitB);
    vec3 x = uExpo * a * lit;
    x = (1.0 - exp(-uShoulder * x)) / (1.0 - exp(-uShoulder));
    x = x * x / (x + uToe); // soft toe: the shadows sink to black, the light keeps its detail
    vec3 d = l2s(x);
    float ldd = clamp(dot(d, LW), 0.0, 1.0);
    d = d * (1.0 + (1.0 - ldd) * (1.0 - ldd) * uSplitSh + ldd * ldd * uSplitHi);
    d *= clamp((nvRaw - 0.01) / 0.165, 0.0, 1.0);
    d = max(clamp(d, 0.0, 1.0), uNight);
    #ifdef GRAV_TINT
    {
      float gv = clamp(gField(n) * 2.4, -1.0, 1.0);
      float sw = uGravSweep < 0.5 ? 0.5 - lat / 3.14159265359 : fract((phi - uGravLon0) / 6.28318530718);
      float edge = uGravReveal * 1.08;
      float painted = 1.0 - smoothstep(edge - 0.06, edge, sw);
      float front = (1.0 - smoothstep(0.0, 0.012, abs(sw - edge + 0.03))) * step(0.001, uGravReveal) * step(uGravReveal, 0.999);
      float limb = clamp((nvRaw - 0.01) / 0.165, 0.0, 1.0);
      float ld = dot(d, LW);
      vec3 tinted = gRamp(gv) * (0.06 + 1.1 * ld) * limb;
      float strong = 0.22 + 0.78 * smoothstep(0.1, 0.75, abs(gv));
      d = mix(d, tinted, uGravAmt * strong * painted);
      d += front * uGravAmt * vec3(0.55, 0.55, 0.5) * limb;
      d = clamp(d, 0.0, 1.0);
    }
    #endif
    float dither = (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0;
    gl_FragColor = vec4(d + dither, 1.0);
  }
`;

// Cinematic pass: a wider, warmer glow on the sunlit limb, like halation on film (was scale 0.0029, gain 0.26).
const HALO = { reach: 0.05, scale: 0.0065, gain: 0.34, color: [1.0, 0.9, 0.78] };
const haloFragment = /* glsl */ `
  uniform vec3 uSun;
  uniform vec3 uCam;
  uniform float uScale, uGain;
  uniform vec3 uColor;
  varying vec3 vLocal;
  void main() {
    vec3 dir = normalize(vLocal - uCam);
    float tc = -dot(uCam, dir);
    vec3 c = uCam + tc * dir;
    float r = length(c);
    if (r < 1.0) discard;
    float sunlit = smoothstep(-0.05, 0.5, dot(normalize(c), uSun));
    float g = uGain * sunlit * exp(-(r - 1.0) / uScale);
    gl_FragColor = vec4(uColor * g, 1.0);
  }
`;
const haloVertex = /* glsl */ `
  varying vec3 vLocal;
  void main() {
    vLocal = position;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

// Interior extras on the cut faces, drawn as a second quarter disc over each face (only when a shot asks for them,
// so a plain cutaway draws exactly as before): a solid inner core (pale hot metal in crystal facets with a crisp
// rim, unlike the streaked liquid around it) and a thin bright band at the top of the core (pale blue-white facets,
// the possible diamond layer). Each has its own opacity and glow. Output is premultiplied: the solid parts cover the
// face, the glows only add light, and the blending leaves alpha alone (lesson 13).
export type InteriorFx = {
  inner?: { frac: number; show: number; glow: number }; // frac: radius as a fraction of the core's radius
  band?: { width: number; show: number; glow: number }; // width: fraction of the planet's radius
};

/** Illustrative gravity map painted on the surface (see GRAV_TINT). */
export type GravityTint = { amount: number; reveal: number; detail: number; sweep: 'down' | 'east'; lon0: number; seed: number };

const interiorVertex = /* glsl */ `
  varying vec2 vP;
  void main() {
    vP = position.xy;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;
const interiorFragment = /* glsl */ `
  uniform float uCore, uInnerR, uInnerShow, uInnerGlow, uBandW, uBandShow, uBandGlow, uShade, uK;
  varying vec2 vP;
  vec2 h22(vec2 p) {
    p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
    return fract(sin(p) * 43758.5453);
  }
  float h21(vec2 p) { return fract(sin(dot(p, vec2(41.7, 289.3))) * 15731.743); }
  // crystal cells: distance to the nearest cell centre, the gap to the second nearest (0 on a seam), a value per cell
  vec3 cells(vec2 x) {
    vec2 n = floor(x);
    vec2 f = fract(x);
    float d1 = 8.0;
    float d2 = 8.0;
    vec2 id = n;
    for (int j = -1; j <= 1; j++) {
      for (int i = -1; i <= 1; i++) {
        vec2 g = vec2(float(i), float(j));
        vec2 r = g + h22(n + g) - f;
        float d = dot(r, r);
        if (d < d1) { d2 = d1; d1 = d; id = n + g; } else if (d < d2) { d2 = d; }
      }
    }
    return vec3(sqrt(d1), sqrt(d2) - sqrt(d1), h21(id));
  }
  void main() {
    float r = length(vP);
    float aa = max(fwidth(r), 1e-5);
    vec3 col = vec3(0.0);
    float a = 0.0;
    vec3 add = vec3(0.0);
    if (uInnerShow > 0.0 || uInnerGlow > 0.0) {
      float ri = uInnerR;
      float inside = 1.0 - smoothstep(ri - aa, ri + aa, r);
      // hot solid iron: a smooth pale gradient with faint crystal grain (light edges, not dark seams, so it reads as
      // metal and not as paving), a thin dark outline and a bright rim line that set it apart from the liquid
      vec3 c = cells(vP * (6.0 / ri));
      float q = clamp(r / ri, 0.0, 1.0);
      vec3 base = q < 0.6 ? mix(vec3(1.0, 0.99, 0.95), vec3(1.0, 0.92, 0.74), q / 0.6)
                          : mix(vec3(1.0, 0.92, 0.74), vec3(0.92, 0.72, 0.46), (q - 0.6) / 0.4);
      float grainEdge = 1.0 - smoothstep(0.0, 0.035, c.y);
      vec3 ic = base * (0.93 + 0.12 * c.z) + vec3(0.07, 0.06, 0.04) * grainEdge;
      float outline = 1.0 - smoothstep(0.0, 1.5 * aa + 0.004, abs(r - ri + 0.0025));
      float rim = 1.0 - smoothstep(0.0, 1.5 * aa + 0.004, abs(r - ri + 0.011));
      ic = mix(ic, vec3(0.42, 0.24, 0.10), outline * 0.7);
      ic = mix(ic, vec3(1.0, 0.96, 0.86), rim * 0.7);
      ic = mix(ic, vec3(1.0, 0.97, 0.9), 0.45 * min(uInnerGlow, 1.5)); // glowing lifts it toward warm white, never past it
      float ai = inside * uInnerShow;
      col = ic * ai;
      a = ai;
      add += vec3(1.0, 0.8, 0.48) * exp(-max(r - ri, 0.0) / 0.05) * (1.0 - inside) * 0.9 * uInnerGlow;
    }
    if (uBandShow > 0.0 || uBandGlow > 0.0) {
      float r1 = uCore;
      float r0 = uCore - uBandW;
      float inb = smoothstep(r0 - aa, r0 + aa, r) * (1.0 - smoothstep(r1 - aa, r1 + aa, r));
      float ang = atan(vP.y, vP.x);
      vec3 c = cells(vec2(ang * uCore, r) / (uBandW * 0.85));
      float seam = smoothstep(0.0, 0.035, c.y);
      float facet = 0.45 + 0.55 * c.z * c.z;
      vec3 bc = mix(vec3(0.60, 0.78, 0.97), vec3(0.98, 1.0, 1.0), facet) * (0.86 + 0.14 * seam);
      bc = mix(bc, vec3(0.97, 0.99, 1.0), 0.3 * min(uBandGlow, 1.5)); // brighter, but the facets still show
      float ab = inb * uBandShow;
      col = col * (1.0 - ab) + bc * ab;
      a = a + ab * (1.0 - a);
      float dist = max(max(r0 - r, r - r1), 0.0);
      add += vec3(0.72, 0.88, 1.0) * exp(-dist / (0.008 + uBandW * 0.55)) * (1.0 - inb) * 0.7 * uBandGlow;
    }
    gl_FragColor = vec4(col * uShade + add * uK, a);
  }
`;

// Holds the frame until the planet has really been drawn once. Calling continueRender as soon as the map loads let
// the screenshot win the race against the first WebGL draw: the first frame a fresh render tab took of a globe shot
// could come out black (found on DC-Episode frame 640, 2026-12-17). A full render starts several fresh tabs, so that
// meant black flash frames. The Scene releases this handle two animation frames after it has mounted with the map.
export const useFirstDraw = (label: string) => {
  const [handle] = useState(() => delayRender(`globe first draw ${label}`));
  const released = useRef(false);
  const release = useCallback(() => {
    if (released.current) return;
    released.current = true;
    continueRender(handle);
  }, [handle]);
  return release;
};

const useMap = (src: string): THREE.Texture | null => {
  const [handle] = useState(() => delayRender(`globe map ${src}`));
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  useEffect(() => {
    new THREE.TextureLoader().load(
      staticFile(src),
      (t) => {
        t.colorSpace = THREE.NoColorSpace;
        t.wrapS = THREE.RepeatWrapping;
        t.wrapT = THREE.ClampToEdgeWrapping;
        t.minFilter = THREE.LinearMipmapLinearFilter;
        t.magFilter = THREE.LinearFilter;
        t.anisotropy = 8;
        t.generateMipmaps = true;
        t.needsUpdate = true;
        setTex(t);
        continueRender(handle);
      },
      undefined,
      (err) => cancelRender(err),
    );
  }, [handle, src]);
  return tex;
};

// Painted cross-section: dark rocky shell with a thin crust line, a molten outer core with flow streaks, and a
// brighter solid inner core. Seeded random only. Shared with the 2D comparisons (pilot round 2: the judge called the
// flat 2D circles cheap next to the 3D), so every cross-section in an episode is painted the same way.
export type SectionLook = { core: number; inner: number; mantle: [string, string, string]; size?: number };
export const MERCURY_SECTION: SectionLook = { core: R_CORE, inner: R_INNER, mantle: ['#2b2420', '#40362f', '#5a4f46'] };
// Earth: core to about 3,520 of 6,371 km (55%), solid inner core 1,221 km (19%) (research pack finding 11).
export const EARTH_SECTION: SectionLook = { core: 0.553, inner: 1221 / 6371, mantle: ['#5a2a1c', '#6e3a26', '#7d5a44'] };

export const makeSectionCanvas = (look: SectionLook): HTMLCanvasElement => {
  const s = look.size ?? 2048;
  const c = document.createElement('canvas');
  c.width = s;
  c.height = s;
  const g = c.getContext('2d')!;
  const o = s / 2;
  const r = s / 2;
  const RC = look.core;
  const RI = look.inner;
  const shell = g.createRadialGradient(o, o, r * RC, o, o, r);
  shell.addColorStop(0, look.mantle[0]);
  shell.addColorStop(0.7, look.mantle[1]);
  shell.addColorStop(1, look.mantle[2]);
  g.fillStyle = shell;
  g.beginPath(); g.arc(o, o, r, 0, Math.PI * 2); g.fill();
  for (let i = 0; i < 900; i++) {
    const a = random(`sh-a-${i}`) * Math.PI * 2;
    const rr = r * (RC + (1 - RC) * random(`sh-r-${i}`));
    g.fillStyle = `rgba(${150 + 60 * random(`sh-c-${i}`)}, ${130 + 50 * random(`sh-c-${i}`)}, ${110 + 40 * random(`sh-c-${i}`)}, ${0.04 + 0.08 * random(`sh-o-${i}`)})`;
    g.beginPath(); g.arc(o + rr * Math.cos(a), o + rr * Math.sin(a), 2 + 7 * random(`sh-w-${i}`), 0, Math.PI * 2); g.fill();
  }
  g.strokeStyle = '#8a7d70';
  g.lineWidth = s * 0.006;
  g.beginPath(); g.arc(o, o, r * 0.992, 0, Math.PI * 2); g.stroke();
  const core = g.createRadialGradient(o, o, r * RI * 0.7, o, o, r * RC);
  core.addColorStop(0, '#ffcf6a');
  core.addColorStop(0.4, '#f5901f');
  core.addColorStop(0.8, '#c4520f');
  core.addColorStop(1, '#7a2a08');
  g.fillStyle = core;
  g.beginPath(); g.arc(o, o, r * RC, 0, Math.PI * 2); g.fill();
  if (RC < 0.05) return c; // a mantle-only disc (the young planet in the impact card): no core to paint
  for (let i = 0; i < 260; i++) {
    const a = random(`sw-a-${i}`) * Math.PI * 2;
    const rr = r * (RI + (RC - RI - 0.01) * random(`sw-r-${i}`));
    g.strokeStyle = `rgba(255, ${190 + Math.floor(50 * random(`sw-c-${i}`))}, 110, ${0.03 + 0.05 * random(`sw-o-${i}`)})`;
    g.lineWidth = (4 + 14 * random(`sw-w-${i}`)) * (s / 2048);
    g.beginPath(); g.arc(o, o, rr, a, a + 0.15 + 0.35 * random(`sw-l-${i}`)); g.stroke();
  }
  const edge = g.createRadialGradient(o, o, r * (RC - 0.03), o, o, r * RC);
  edge.addColorStop(0, 'rgba(255,200,120,0)');
  edge.addColorStop(1, 'rgba(255,170,80,0.55)');
  g.fillStyle = edge;
  g.beginPath(); g.arc(o, o, r * RC, 0, Math.PI * 2); g.fill();
  const inner = g.createRadialGradient(o, o, 0, o, o, r * RI);
  inner.addColorStop(0, '#fffaf0');
  inner.addColorStop(0.65, '#ffe3a0');
  inner.addColorStop(1, '#ffb44c');
  g.fillStyle = inner;
  g.beginPath(); g.arc(o, o, r * RI, 0, Math.PI * 2); g.fill();
  return c;
};

const makeSection = (look: SectionLook): THREE.CanvasTexture => {
  const c = makeSectionCanvas(look);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
};

// Quarter discs of radius 1 on the octant's three faces. The circle's own quarter is x >= 0, y >= 0 in its plane.
const QUARTER_ROT: Record<'x0' | 'y0' | 'z0', [number, number, number]> = {
  z0: [0, 0, 0], // plane z = 0, spans x > 0, y > 0
  x0: [0, -Math.PI / 2, 0], // plane x = 0, spans z > 0, y > 0
  y0: [Math.PI / 2, 0, 0], // plane y = 0, spans x > 0, z > 0
};
// Scaled just inside the sphere: at radius 1 the disc's smooth edge pokes out past the tessellated sphere as a thin line.
const QuarterDisc: React.FC<{ face: 'x0' | 'y0' | 'z0'; mat: THREE.Material }> = ({ face, mat }) => (
  <mesh material={mat} rotation={QUARTER_ROT[face]} scale={[0.996, 0.996, 0.996]}>
    <circleGeometry args={[1, 128, 0, Math.PI / 2]} />
  </mesh>
);
const OverlayDisc: React.FC<{ face: 'x0' | 'y0' | 'z0'; mat: THREE.Material }> = ({ face, mat }) => (
  <mesh material={mat} rotation={QUARTER_ROT[face]} scale={[0.996, 0.996, 0.996]} renderOrder={1}>
    <circleGeometry args={[1, 128, 0, Math.PI / 2]} />
  </mesh>
);

type FaceMats = { x0: THREE.ShaderMaterial; y0: THREE.ShaderMaterial; z0: THREE.ShaderMaterial };
// One material per face (each face has its own sun shading), sharing every other uniform.
const makeInteriorMats = (): FaceMats => {
  const shared = {
    uCore: { value: R_CORE },
    uInnerR: { value: 0.4 },
    uInnerShow: { value: 0 },
    uInnerGlow: { value: 0 },
    uBandW: { value: 0.025 },
    uBandShow: { value: 0 },
    uBandGlow: { value: 0 },
    uK: { value: 1 },
  };
  const one = () =>
    new THREE.ShaderMaterial({
      vertexShader: interiorVertex,
      fragmentShader: interiorFragment,
      side: THREE.DoubleSide,
      transparent: true,
      depthWrite: false,
      // drawn on the face's own plane: pull it forward in depth so it always wins against the face under it
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -4,
      blending: THREE.CustomBlending,
      blendEquation: THREE.AddEquation,
      blendSrc: THREE.OneFactor,
      blendDst: THREE.OneMinusSrcAlphaFactor,
      blendSrcAlpha: THREE.ZeroFactor,
      blendDstAlpha: THREE.OneFactor,
      uniforms: { ...shared, uShade: { value: 1 } },
    });
  return { x0: one(), y0: one(), z0: one() };
};

const InteriorDiscs: React.FC<{ mats: FaceMats }> = ({ mats }) => (
  <>
    <OverlayDisc face="x0" mat={mats.x0} />
    <OverlayDisc face="y0" mat={mats.y0} />
    <OverlayDisc face="z0" mat={mats.z0} />
  </>
);

/** Camera-space direction the removed octant leaves along. */
export const sliceDirection = (v: GlobeView): THREE.Vector3 =>
  new THREE.Vector3(1, 1, 1).normalize().applyQuaternion(planetQuat(v)).add(new THREE.Vector3(...v.sliceDir)).normalize();

type SceneProps = {
  v: GlobeView;
  map: THREE.Texture;
  camera: THREE.PerspectiveCamera;
  look: SectionLook;
  interior?: InteriorFx;
  tint?: GravityTint;
};

const Scene: React.FC<SceneProps> = ({ v, map, camera, look, interior, tint }) => {
  const lookKey = JSON.stringify(look);
  const section = useMemo(() => makeSection(look), [lookKey]); // eslint-disable-line react-hooks/exhaustive-deps
  const geo = useMemo(() => new THREE.SphereGeometry(1, 320, 200), []);
  const removePlanes = useMemo(() => [new THREE.Plane(), new THREE.Plane(), new THREE.Plane()], []);
  const keepPlanes = useMemo(() => [new THREE.Plane(), new THREE.Plane(), new THREE.Plane()], []);
  const tintOn = !!tint;
  const tintUniforms = () => ({
    uGravAmt: { value: 0 },
    uGravReveal: { value: 0 },
    uGravDetail: { value: 1 },
    uGravSweep: { value: 0 },
    uGravLon0: { value: 0 },
    uGravSeed: { value: 1 },
  });
  const makeMat = (planes: THREE.Plane[], intersection: boolean) =>
    new THREE.ShaderMaterial({
      vertexShader,
      fragmentShader,
      clipping: true,
      clippingPlanes: planes,
      clipIntersection: intersection,
      side: THREE.FrontSide,
      ...(tintOn ? { defines: { GRAV_TINT: '' } } : {}),
      uniforms: {
        ...(tintOn ? tintUniforms() : {}),
        uMap: { value: map },
        uSun: { value: new THREE.Vector3(0, 0, 1) },
        uCam: { value: new THREE.Vector3(0, 0, 5) },
        uExpo: { value: GRADE.expo },
        uSat: { value: GRADE.sat },
        uCon: { value: GRADE.con },
        uLitA: { value: GRADE.litA },
        uLitB: { value: GRADE.litB },
        uShoulder: { value: GRADE.shoulder },
        uWrap: { value: GRADE.wrap },
        uWarm: { value: new THREE.Vector3(...GRADE.warm) },
        uNight: { value: new THREE.Vector3(...GRADE.night) },
        uRelief: { value: GLOBE_DEFAULTS.relief },
        uReliefPx: { value: 1 },
        uExact: { value: 0 },
        uToe: { value: GRADE.toe },
        uTexel: { value: new THREE.Vector2(1.5 / 4096, 1.5 / 2048) },
        uSplitSh: { value: new THREE.Vector3(...GRADE.splitSh) },
        uSplitHi: { value: new THREE.Vector3(...GRADE.splitHi) },
      },
    });
  const fullMat = useMemo(() => makeMat([], false), [map, tintOn]); // eslint-disable-line react-hooks/exhaustive-deps
  const cutMat = useMemo(() => makeMat(removePlanes, true), [map, removePlanes, tintOn]); // eslint-disable-line react-hooks/exhaustive-deps
  const pieceMat = useMemo(() => makeMat(keepPlanes, false), [map, keepPlanes, tintOn]); // eslint-disable-line react-hooks/exhaustive-deps
  const interiorOn = !!(interior && (interior.inner || interior.band));
  const interiorMats = useMemo(() => (interiorOn ? makeInteriorMats() : null), [interiorOn]);
  const faceMats = useMemo(
    () => ({
      x0: new THREE.MeshBasicMaterial({ map: section, side: THREE.DoubleSide }),
      y0: new THREE.MeshBasicMaterial({ map: section, side: THREE.DoubleSide }),
      z0: new THREE.MeshBasicMaterial({ map: section, side: THREE.DoubleSide }),
    }),
    [section],
  );
  const haloGeo = useMemo(() => new THREE.SphereGeometry(1 + HALO.reach, 160, 100), []);
  const haloMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: haloVertex,
        fragmentShader: haloFragment,
        transparent: true,
        depthWrite: false,
        // Adds light only. Additive blending also added alpha, so the glow sphere wrote "opaque" over the sky: a black
        // ring around the planet (a few px from afar, a third of the sky on a close horizon shot). Alpha now stays
        // as it is; on the transparent canvas the added colour still glows over the sky behind.
        blending: THREE.CustomBlending,
        blendEquation: THREE.AddEquation,
        blendSrc: THREE.OneFactor,
        blendDst: THREE.OneFactor,
        blendSrcAlpha: THREE.ZeroFactor,
        blendDstAlpha: THREE.OneFactor,
        uniforms: {
          uSun: { value: new THREE.Vector3(0, 0, 1) },
          uCam: { value: new THREE.Vector3(0, 0, 5) },
          uScale: { value: HALO.scale },
          uGain: { value: HALO.gain },
          uColor: { value: new THREE.Vector3(...HALO.color) },
        },
      }),
    [],
  );
  const planet = useMemo(() => new THREE.Group(), []);
  const piece = useMemo(() => new THREE.Group(), []);
  useEffect(
    () => () => {
      [geo, haloGeo].forEach((g) => g.dispose());
      [fullMat, cutMat, pieceMat, faceMats.x0, faceMats.y0, faceMats.z0, haloMat].forEach((m) => m.dispose());
      section.dispose();
    },
    [geo, haloGeo, fullMat, cutMat, pieceMat, faceMats, haloMat, section],
  );
  useEffect(
    () => () => {
      if (interiorMats) [interiorMats.x0, interiorMats.y0, interiorMats.z0].forEach((m) => m.dispose());
    },
    [interiorMats],
  );

  const sliceOffset = sliceDirection(v).multiplyScalar(3.4 * v.slice * v.slice);
  useLayoutEffect(() => {
    const q = planetQuat(v);
    const d = cameraDistance(v.radiusPx);
    camera.position.set(0, 0, d);
    camera.updateMatrixWorld();
    planet.quaternion.copy(q);
    planet.position.set(0, 0, 0);
    planet.updateMatrixWorld(true);
    piece.quaternion.copy(q);
    piece.position.copy(sliceOffset);
    piece.updateMatrixWorld(true);
    const sunW = new THREE.Vector3(...v.sun).normalize();
    const inv = q.clone().invert();
    const sunL = sunW.clone().applyQuaternion(inv);
    const camL = new THREE.Vector3(0, 0, d).applyQuaternion(inv);
    const camLPiece = new THREE.Vector3(0, 0, d).sub(sliceOffset).applyQuaternion(inv);
    for (const [m, cam] of [[fullMat, camL], [cutMat, camL], [pieceMat, camLPiece]] as const) {
      (m.uniforms.uSun.value as THREE.Vector3).copy(sunL);
      (m.uniforms.uCam.value as THREE.Vector3).copy(cam);
      m.uniforms.uExpo.value = GRADE.expo * v.expo;
      m.uniforms.uRelief.value = v.relief ?? GLOBE_DEFAULTS.relief;
      m.uniforms.uReliefPx.value = Math.max(1, v.reliefSmooth ?? 1);
      m.uniforms.uExact.value = v.reliefExact ? 1 : 0;
      m.uniforms.uSat.value = v.sat ?? GRADE.sat;
    }
    (haloMat.uniforms.uSun.value as THREE.Vector3).copy(sunL);
    (haloMat.uniforms.uCam.value as THREE.Vector3).copy(camL);
    haloMat.uniforms.uGain.value = HALO.gain * Math.min(1, v.expo) * (v.halo ?? 1);
    (haloMat.uniforms.uColor.value as THREE.Vector3).set(...(v.haloColor ?? (HALO.color as [number, number, number])));
    // remove: clipped where x > 0 AND y > 0 AND z > 0 (planet frame); keep: clipped where x < 0 OR y < 0 OR z < 0
    const axes = [new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 0, 1)].map((a) => a.applyQuaternion(q));
    axes.forEach((a, i) => {
      removePlanes[i].set(a.clone().negate(), 0);
      // keep planes move with the piece: n . (p - offset) = 0  ->  constant = -n . offset
      keepPlanes[i].set(a.clone(), -a.dot(sliceOffset));
    });
    // cut faces: lit a little by the sun so they sit in the same light as the surface. Each face looks into the gap,
    // along its own axis (the x = 0 face looks toward +x, and so on).
    // 2026-12-18 hook pilot: 0.7..1.0 read as one flat painted plane (Gate 4: "flat cutaway lighting"); a wider range
    // gives each of the three faces its own light, so the notch reads as a solid corner.
    // round 2: a face turned away from the Sun falls into shadow (a lit face on the night side read as a floating shelf)
    const shade = (n: THREE.Vector3) => 0.3 + 0.7 * Math.max(0, n.dot(sunW));
    const k = Math.min(1, v.expo);
    faceMats.x0.color.setScalar(shade(axes[0]) * k);
    faceMats.y0.color.setScalar(shade(axes[1]) * k);
    faceMats.z0.color.setScalar(shade(axes[2]) * k);
    if (interiorMats) {
      const u = interiorMats.x0.uniforms; // shared by the three
      const inner = interior?.inner;
      const band = interior?.band;
      u.uCore.value = look.core;
      u.uInnerR.value = (inner?.frac ?? 0.5) * look.core;
      u.uInnerShow.value = inner ? Math.max(0, inner.show) : 0;
      u.uInnerGlow.value = inner ? Math.max(0, inner.glow) : 0;
      u.uBandW.value = band?.width ?? 0.025;
      u.uBandShow.value = band ? Math.max(0, band.show) : 0;
      u.uBandGlow.value = band ? Math.max(0, band.glow) : 0;
      u.uK.value = k;
      interiorMats.x0.uniforms.uShade.value = shade(axes[0]) * k;
      interiorMats.y0.uniforms.uShade.value = shade(axes[1]) * k;
      interiorMats.z0.uniforms.uShade.value = shade(axes[2]) * k;
    }
    if (tint) {
      for (const m of [fullMat, cutMat, pieceMat]) {
        m.uniforms.uGravAmt.value = Math.max(0, tint.amount);
        m.uniforms.uGravReveal.value = Math.min(1, Math.max(0, tint.reveal));
        m.uniforms.uGravDetail.value = tint.detail;
        m.uniforms.uGravSweep.value = tint.sweep === 'east' ? 1 : 0;
        m.uniforms.uGravLon0.value = (tint.lon0 * Math.PI) / 180;
        m.uniforms.uGravSeed.value = tint.seed;
      }
    }
  });

  // Until the slice has actually moved, draw the whole sphere: the clipped planet and the kept piece meet on the cut
  // planes, and fragments on the planes show the faces through as a thin seam (pilot round 1, 0:23 and 0:42).
  const cutting = v.cut && v.slice > 0.002;
  return (
    <>
      <primitive object={planet}>
        {cutting ? (
          <>
            <mesh geometry={geo} material={cutMat} />
            <QuarterDisc face="x0" mat={faceMats.x0} />
            <QuarterDisc face="y0" mat={faceMats.y0} />
            <QuarterDisc face="z0" mat={faceMats.z0} />
            {interiorMats ? <InteriorDiscs mats={interiorMats} /> : null}
          </>
        ) : (
          <mesh geometry={geo} material={fullMat} />
        )}
        <mesh geometry={haloGeo} material={haloMat} renderOrder={2} />
      </primitive>
      <primitive object={piece}>
        {/* round 2: the piece carries its own three faces, so it leaves as a solid wedge, not a paper-thin lid */}
        {cutting && v.slice < 0.999 ? (
          <>
            <mesh geometry={geo} material={pieceMat} />
            <QuarterDisc face="x0" mat={faceMats.x0} />
            <QuarterDisc face="y0" mat={faceMats.y0} />
            <QuarterDisc face="z0" mat={faceMats.z0} />
            {interiorMats ? <InteriorDiscs mats={interiorMats} /> : null}
          </>
        ) : null}
      </primitive>
    </>
  );
};

const STARS = Array.from({ length: 60 }, (_, i) => ({
  x: random(`mg-sx-${i}`) * GW,
  y: random(`mg-sy-${i}`) * GH,
  v: 14 + random(`mg-sv-${i}`) * 34,
  r: 0.8 + random(`mg-sr-${i}`) * 0.9,
}));

export const GlobeStars: React.FC<{ dx?: number; dy?: number; fade?: number }> = ({ dx = 0, dy = 0, fade = 1 }) => (
  <svg width={GW} height={GH} style={{ position: 'absolute', inset: 0 }}>
    {STARS.map((s, i) => {
      const x = ((s.x + dx) % GW + GW) % GW;
      const y = ((s.y + dy) % GH + GH) % GH;
      const c = Math.round(s.v * fade);
      return <circle key={i} cx={x} cy={y} r={s.r} fill={`rgb(${c},${c},${Math.round(c * 1.08)})`} />;
    })}
  </svg>
);

/** Warm glare entering from the sun's side of the frame (Mercury is the planet closest to the Sun). */
export const SunGlare: React.FC<{ sun: [number, number, number]; strength: number }> = ({ sun, strength }) => {
  const ang = Math.atan2(sun[1], sun[0]);
  const x = GW / 2 + Math.cos(ang) * GW * 0.62;
  const y = GH / 2 - Math.sin(ang) * GH * 0.62;
  return (
    <AbsoluteFill
      style={{
        mixBlendMode: 'screen',
        background: `radial-gradient(circle 1100px at ${x}px ${y}px, rgba(255,214,160,${0.32 * strength}) 0%, rgba(255,160,80,${0.12 * strength}) 30%, rgba(60,30,10,${0.04 * strength}) 60%, rgba(0,0,0,0) 100%)`,
      }}
    />
  );
};

// mapSrc and section are optional (the shot library uses them for other planets); the defaults are the pilot's.
// Mounted inside the canvas with the Scene. While rendering, @remotion/three runs R3F with frameloop "never" and
// draws only when the frame number changes (ManualFrameRenderer), which happens once, at mount, before the map has
// loaded; nothing draws again once the Scene appears, so the planet was missing from that frame (round 4 stills:
// 4 of 18). So: draw now that the Scene is mounted, draw once more on the next animation frame, then release.
export const FirstDrawSignal: React.FC<{ onDrawn: () => void }> = ({ onDrawn }) => {
  const { advance } = useThree();
  useEffect(() => {
    advance(performance.now());
    const a = requestAnimationFrame(() => {
      advance(performance.now());
      onDrawn();
    });
    return () => cancelAnimationFrame(a);
  }, [advance, onDrawn]);
  return null;
};

// interior and tint are optional extras (shot library: innerCore, diamondBand, gravity); left out, nothing changes.
export const MercuryGlobe: React.FC<{ v: GlobeView; mapSrc?: string; section?: SectionLook; interior?: InteriorFx; tint?: GravityTint }> = ({
  v, mapSrc = MERCURY_MAP, section = MERCURY_SECTION, interior, tint,
}) => {
  const map = useMap(mapSrc);
  const releaseFirstDraw = useFirstDraw(mapSrc);
  const camera = useMemo(() => {
    const cam = new THREE.PerspectiveCamera(FOV, GW / GH, 0.02, 100);
    (cam as THREE.PerspectiveCamera & { manual?: boolean }).manual = true;
    return cam;
  }, []);
  camera.setViewOffset(GW, GH, GW / 2 - v.cx, GH / 2 - v.cy, GW, GH);
  camera.updateProjectionMatrix();
  return (
    <AbsoluteFill style={{ filter: 'blur(0.5px)' }}>
      <ThreeCanvas
        width={GW}
        height={GH}
        camera={camera}
        flat
        // precision highp: on the Colab L4 (angle-egl) the globe shader ran at reduced precision, so the relief's one-texel
        // steps (about 0.0004 in UV) fell under the float spacing and the surface rendered as speckle (DC-02 v3.2 to v5)
        gl={{ alpha: true, antialias: true, localClippingEnabled: true, precision: 'highp' } as unknown as THREE.WebGLRendererParameters}
        onCreated={({ gl }) => {
          gl.localClippingEnabled = true;
        }}
        style={{ background: 'transparent' }}
      >
        {map ? (
          <>
            <Scene v={v} map={map} camera={camera} look={section} interior={interior} tint={tint} />
            <FirstDrawSignal onDrawn={releaseFirstDraw} />
          </>
        ) : null}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
