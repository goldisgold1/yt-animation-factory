/**
 * PRIVATE MATCH TEST (Flodit PDF section 3 step 5, addendum A2, 3D row). Never publish, never use in an episode.
 * Rebuilds @TheSpaceRaceYT "Jupiter Is Not What You Think" (FXF-nD4U5zk) 0:03 to 0:11, 1:1: a thin crescent on the
 * upper right, the camera orbits toward the sun side so the lit part sweeps leftward over the banded face, a steady
 * push in, the Great Red Spot rounds the lower right limb at about 6.2 s, one hard sun, black space, no text.
 *
 * Every number below was measured from the reference frames (notes and tools: Videos/spacerace_study/mt_3d/NOTES.md):
 * - disc centre (966, 539) and radius 349.6 + 0.4974 px per frame (fixed-centre limb fit, all 192 frames);
 * - planet orientation fitted by lining the Cassini map up with reference frames at 4.0, 5.5, 7.0 and 7.96 s, then
 *   smooth cubics through those keys and through the measured light direction (phase and tilt every 0.5 s);
 * - the sun is fixed in the planet frame (it stayed within 2 degrees across the four keys), so the shot is a camera
 *   orbit around a still planet, easing in over the first 4 s;
 * - shading and grade fitted pixel by pixel against the aligned reference (see GRADE); light law
 *   2^b * mu0^a / (mu0 + nv)^b (Lommel-Seeliger-like), exposure keyed every 0.5 s so the lit median luma follows the
 *   reference's; limb feather and a 3 px glow measured on the reference limb; teal sun-side haze over everything.
 *
 * Texture: NASA/JPL/Space Science Institute, Cassini PIA07782 "Cassini's Best Maps of Jupiter (cylindrical map)",
 * public domain, https://science.nasa.gov/photojournal/cassinis-best-maps-of-jupiter-cylindrical-map/ (TIFF 3601x1801),
 * resized to 4096x2048, light unsharp mask, per-latitude colour gain fitted to the reference. The reference planet is
 * built on this same map. Deterministic: frame clock and seeded random only (PDF section 14).
 */
import React, { useEffect, useLayoutEffect, useMemo, useState } from 'react';
import { AbsoluteFill, cancelRender, continueRender, delayRender, random, staticFile, useCurrentFrame } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import type { ThreeElements } from '@react-three/fiber';
import * as THREE from 'three';

declare module 'react' {
  namespace JSX {
    interface IntrinsicElements extends ThreeElements {}
  }
}

const W = 1920;
const H = 1080;
const FPS = 24;
const FOV = 25; // vertical, degrees (best map-to-frame fit among 12, 25, 40, 55, 70)
const F_PX = H / 2 / Math.tan(THREE.MathUtils.degToRad(FOV / 2));
const CENTRE = { x: 966, y: 539 };
const radiusPx = (frame: number) => 349.6 + 0.4974 * frame;

// Orientation of the planet in camera space: R = Rx(tau) * Rz(-lean) * Ry(theta), cubics in x = t - 4 s.
const PATH = {
  tau: [-4.42879, 0.121126, -0.279487, 0.00629154],
  lean: [-5.65657, 3.25278, 0.157876, 0.0365627],
  theta: [95.8151, -9.45535, -0.331106, 0.0513489],
};
const SUN_LOCAL = new THREE.Vector3(0.467849, 0.262189, 0.844022).normalize();
const U_GRS = 0.368; // map longitude (0..1) of the Great Red Spot; theta is measured from it

const GRADE = {
  expo: 0.4772,
  satA: 0.5,
  conA: 2.2025,
  litA: 2.5, // round 3: Lommel-Seeliger-like law (round 2 was Lambert^2.3, litB 0)
  litB: 1.0,
  shoulder: 6.0,
  satD: 1.8736 * 1.15 * 1.08,
  wb: [0.8682 * 0.97, 1.0, 1.0904],
  sh: [0.2365, 0.0, -0.0362],
  hi: [0.062, 0.0, -0.0762],
  wrap: 0.1,
  tw: [-0.9, 0.0, 1.2308],
  night: [0.0, 0.8 / 255, 2.8 / 255], // reference night side about luma 0.9, sky about 1
};

// Exposure multiplier and twilight-tint strength over time (keys every EXPO_STEP s from 0 s). Round 3: fitted per frame
// so our lit median luma equals the reference's (it brightens hard to about 3.5 s, then eases down); log interpolation.
const EXPO_STEP = 0.5;
const EXPO_KEYS = [0.7, 0.75, 0.904, 1.02, 1.32, 1.559, 1.644, 1.813, 1.663, 1.474, 1.277, 1.064, 0.872, 0.728, 0.624, 0.539, 0.475];
const TW_KEYS = [0, 0, 0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.3]; // the early crescent is neutral in the reference
const keyAt = (keys: number[], t: number, log: boolean) => {
  const u = Math.min(Math.max(t / EXPO_STEP, 0), keys.length - 1);
  const i = Math.min(Math.floor(u), keys.length - 2);
  const f = u - i;
  return log ? Math.exp(Math.log(keys[i]) * (1 - f) + Math.log(keys[i + 1]) * f) : keys[i] * (1 - f) + keys[i + 1] * f;
};

const cubic = (c: number[], x: number) => c[0] + c[1] * x + c[2] * x * x + c[3] * x * x * x;
const D2R = Math.PI / 180;

const orientation = (t: number): THREE.Quaternion => {
  const x = t - 4;
  const qx = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), cubic(PATH.tau, x) * D2R);
  const qz = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), -cubic(PATH.lean, x) * D2R);
  const qy = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), cubic(PATH.theta, x) * D2R);
  return qx.multiply(qz).multiply(qy);
};

const cameraDistance = (frame: number) => Math.sqrt(1 + (F_PX / radiusPx(frame)) ** 2);

const vertexShader = /* glsl */ `
  varying vec3 vLocal;
  void main() {
    vLocal = position;
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  }
`;

const fragmentShader = /* glsl */ `
  uniform sampler2D uMap;
  uniform vec3 uSun;
  uniform vec3 uCam;
  uniform float uUC, uExpo, uSatA, uConA, uLitA, uLitB, uShoulder, uSatD, uWrap;
  uniform vec3 uWB, uSh, uHi, uTw, uNight;
  varying vec3 vLocal;
  const vec3 LW = vec3(0.2126, 0.7152, 0.0722);
  vec3 s2l(vec3 c) { return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
  vec3 l2s(vec3 c) { c = max(c, 0.0); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(0.0031308, c)); }
  void main() {
    vec3 n = normalize(vLocal);
    float lat = asin(clamp(n.y, -1.0, 1.0));
    float phi = atan(n.x, n.z);
    float u = uUC + phi / 6.28318530718;
    float v = 0.5 + lat / 3.14159265359;
    // seam-safe mip selection (two parameterisations of u, take the one without the wrap jump)
    vec2 uvA = vec2(fract(u), v);
    vec2 uvB = vec2(fract(u + 0.5) - 0.5, v);
    vec2 dxA = dFdx(uvA), dyA = dFdy(uvA), dxB = dFdx(uvB), dyB = dFdy(uvB);
    bool useB = (abs(dxB.x) + abs(dyB.x)) < (abs(dxA.x) + abs(dyA.x));
    vec3 tex = useB ? textureGrad(uMap, uvB, dxB, dyB).rgb : textureGrad(uMap, uvA, dxA, dyA).rgb;

    vec3 a = s2l(tex);
    float la = dot(a, LW);
    a = vec3(la) + (a - vec3(la)) * uSatA;
    a = max(a, vec3(1e-4));
    a = 0.38 * pow(a / 0.38, vec3(uConA));

    // light: 2^b * mu0^a / (mu0 + nv)^b. b = 0 is Lambert^a; a = b = 1 is Lommel-Seeliger (the planetary law,
    // flat bright crescents and a brighter sunlit limb, as in the reference)
    float mu = dot(n, uSun);
    float mw = max((mu + uWrap) / (1.0 + uWrap), 0.0);
    vec3 vdir = normalize(uCam - n);
    float nvRaw = dot(n, vdir);
    float nv = clamp(nvRaw, 0.12, 1.0);
    float lit = pow(2.0, uLitB) * pow(mw, uLitA) / pow(mw + nv, uLitB);
    vec3 twl = 1.0 + exp(-max(mu + uWrap, 0.0) / 0.12) * uTw;
    vec3 x = uExpo * a * lit * uWB * twl;
    x = (1.0 - exp(-uShoulder * x)) / (1.0 - exp(-uShoulder));
    vec3 d = l2s(x);
    float ld = dot(d, LW);
    d = vec3(ld) + (d - vec3(ld)) * uSatD;
    ld = clamp(ld, 0.0, 1.0);
    d = d * (1.0 + (1.0 - ld) * (1.0 - ld) * uSh + ld * ld * uHi);
    // limb feather: the reference's sunlit limb falls from full to about a quarter over the last 6 to 7 px (measured)
    d *= clamp((nvRaw - 0.01) / 0.165, 0.0, 1.0);
    d = max(clamp(d, 0.0, 1.0), uNight);
    float dither = (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 255.0;
    gl_FragColor = vec4(d + dither, 1.0);
  }
`;

const HALO = { reach: 0.03, scale: 0.0029, gain: 0.31, color: [1.0, 0.95, 0.9] }; // tail of 3 px outside the limb, measured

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
    if (r < 1.0) discard; // the ray hits the planet: no glow over the disc
    float sunlit = smoothstep(-0.05, 0.5, dot(normalize(c), uSun));
    float g = uGain * sunlit * exp(-(r - 1.0) / uScale);
    gl_FragColor = vec4(uColor * g, 1.0);
  }
`;

const useJupiterTexture = (): THREE.Texture | null => {
  const [handle] = useState(() => delayRender('Jupiter map'));
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  useEffect(() => {
    new THREE.TextureLoader().load(
      staticFile('spacerace_assets/textures/jupiter_cassini_pia07782_4096_graded.jpg'),
      (t) => {
        t.colorSpace = THREE.NoColorSpace; // decoded by hand in the shader, as in the fitting model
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
  }, [handle]);
  return tex;
};

const Planet: React.FC<{ tex: THREE.Texture; camera: THREE.PerspectiveCamera }> = ({ tex, camera }) => {
  const frame = useCurrentFrame();
  const geometry = useMemo(() => new THREE.SphereGeometry(1, 320, 200), []);
  const material = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader,
        fragmentShader,
        uniforms: {
          uMap: { value: tex },
          uSun: { value: SUN_LOCAL.clone() },
          uCam: { value: new THREE.Vector3(0, 0, 5) },
          uUC: { value: U_GRS },
          uExpo: { value: GRADE.expo },
          uSatA: { value: GRADE.satA },
          uConA: { value: GRADE.conA },
          uLitA: { value: GRADE.litA },
          uLitB: { value: GRADE.litB },
          uShoulder: { value: GRADE.shoulder },
          uSatD: { value: GRADE.satD },
          uWrap: { value: GRADE.wrap },
          uWB: { value: new THREE.Vector3(...GRADE.wb) },
          uSh: { value: new THREE.Vector3(...GRADE.sh) },
          uHi: { value: new THREE.Vector3(...GRADE.hi) },
          uTw: { value: new THREE.Vector3(...GRADE.tw) },
          uNight: { value: new THREE.Vector3(...GRADE.night) },
        },
      }),
    [tex],
  );
  const mesh = useMemo(() => new THREE.Mesh(geometry, material), [geometry, material]);
  // Thin feathered glow just outside the sunlit limb (the reference limb is soft over a few pixels with a slight
  // spill; Gemini round 2 note 4). Drawn on a slightly larger sphere, additive, from the ray's closest approach.
  const haloGeo = useMemo(() => new THREE.SphereGeometry(1 + HALO.reach, 160, 100), []);
  const haloMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader,
        fragmentShader: haloFragment,
        transparent: true,
        depthWrite: false,
        blending: THREE.AdditiveBlending,
        uniforms: {
          uSun: { value: SUN_LOCAL.clone() },
          uCam: { value: new THREE.Vector3(0, 0, 5) },
          uScale: { value: HALO.scale },
          uGain: { value: HALO.gain },
          uColor: { value: new THREE.Vector3(...HALO.color) },
        },
      }),
    [],
  );
  const halo = useMemo(() => {
    const h = new THREE.Mesh(haloGeo, haloMat);
    h.renderOrder = 2;
    return h;
  }, [haloGeo, haloMat]);
  useEffect(
    () => () => {
      geometry.dispose();
      material.dispose();
      haloGeo.dispose();
      haloMat.dispose();
    },
    [geometry, material, haloGeo, haloMat],
  );

  // Runs before @remotion/three draws the frame.
  useLayoutEffect(() => {
    const t = frame / FPS;
    const q = orientation(t);
    const d = cameraDistance(frame);
    camera.position.set(0, 0, d);
    camera.updateMatrixWorld();
    mesh.quaternion.copy(q);
    mesh.updateMatrixWorld();
    (material.uniforms.uCam.value as THREE.Vector3).set(0, 0, d).applyQuaternion(q.clone().invert());
    material.uniforms.uExpo.value = GRADE.expo * keyAt(EXPO_KEYS, t, true);
    (material.uniforms.uTw.value as THREE.Vector3).set(...(GRADE.tw.map((v) => v * keyAt(TW_KEYS, t, false)) as [number, number, number]));
    halo.quaternion.copy(q);
    halo.updateMatrixWorld();
    (haloMat.uniforms.uCam.value as THREE.Vector3).copy(material.uniforms.uCam.value as THREE.Vector3);
  }, [frame, camera, mesh, material, halo, haloMat]);

  return (
    <>
      <primitive object={mesh} />
      <primitive object={halo} />
    </>
  );
};

// Faint stars: a flat layer, moved the way the reference's stars move (measured on its stars): they drift right at
// about 6.4 px per frame at the start and 8 px per frame from 4 s, a little upward early and downward late, and spread
// slightly with the push in. Round 3: no roll (round 2 rolled them and sent them along steep diagonal arcs).
const STAR_COUNT = 18;
const STARS = Array.from({ length: STAR_COUNT }, (_, i) => ({
  x: -1800 + random(`mt3d-star-x-${i}`) * 3750,
  y: -60 + random(`mt3d-star-y-${i}`) * 1200,
  v: 16 + random(`mt3d-star-v-${i}`) * 32,
  r: 0.9 + random(`mt3d-star-r-${i}`) * 0.8,
}));

const Stars: React.FC<{ t: number }> = ({ t }) => {
  const tx = t <= 4 ? FPS * (6.4 * t + 0.2 * t * t) : FPS * (6.4 * 4 + 0.2 * 16) + FPS * 8 * (t - 4);
  const ty = -22 * t + 2 * t * t;
  const sc = radiusPx(t * FPS) / radiusPx(0);
  const cr = 1;
  const sr = 0;
  return (
    <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
      {STARS.map((s, i) => {
        const px = s.x - CENTRE.x;
        const py = s.y - CENTRE.y;
        const x = CENTRE.x + sc * (px * cr - py * sr) + tx;
        const y = CENTRE.y + sc * (px * sr + py * cr) + ty;
        if (x < -10 || x > W + 10 || y < -10 || y > H + 10) return null;
        const c = Math.round(s.v);
        return <circle key={i} cx={x} cy={y} r={s.r} fill={`rgb(${c},${c},${Math.round(c * 1.08)})`} />;
      })}
    </svg>
  );
};

// Soft focus on the 3D layer: the reference's limb and fine cloud detail are a little softer than a raw render.
const SOFT_FOCUS_PX = 0.5;

// Very faint teal haze toward the sun's side of the frame (reference: about rgb(0,4,8) on the sun side, 0 opposite).
const SunHaze: React.FC<{ t: number }> = ({ t }) => {
  const s = SUN_LOCAL.clone().applyQuaternion(orientation(t));
  const beta = Math.atan2(s.y, s.x);
  const cx = CENTRE.x + 1350 * Math.cos(beta);
  const cy = CENTRE.y - 1350 * Math.sin(beta);
  return (
    <AbsoluteFill
      style={{
        mixBlendMode: 'screen',
        background: `radial-gradient(circle 1500px at ${cx}px ${cy}px, rgb(0,7,13) 0%, rgb(0,5,10) 30%, rgb(0,3,7) 62%, rgb(0,1,4) 100%)`,
      }}
    />
  );
};

export const MT3D_JupiterReveal: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const tex = useJupiterTexture();
  const camera = useMemo(() => {
    const cam = new THREE.PerspectiveCamera(FOV, W / H, 0.05, 100);
    cam.position.set(0, 0, cameraDistance(0));
    // principal point at the measured disc centre (966, 539) instead of (960, 540)
    cam.setViewOffset(W, H, W / 2 - CENTRE.x, H / 2 - CENTRE.y, W, H);
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
    (cam as THREE.PerspectiveCamera & { manual?: boolean }).manual = true;
    return cam;
  }, []);

  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <Stars t={t} />
      <AbsoluteFill style={{ filter: `blur(${SOFT_FOCUS_PX}px)` }}>
        <ThreeCanvas width={W} height={H} camera={camera} flat gl={{ alpha: true, antialias: true }} style={{ background: 'transparent' }}>
          {tex ? <Planet tex={tex} camera={camera} /> : null}
        </ThreeCanvas>
      </AbsoluteFill>
      <SunHaze t={t} />
    </AbsoluteFill>
  );
};
