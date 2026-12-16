/**
 * KuiperBelt3D: a 3D Kuiper Belt ring made of thousands of instanced low-poly rocks, rendered with @remotion/three
 * on a transparent 1920x1080 layer. It is split into a back half and a front half so flat 2D SVG layers
 * (sun glow, sun, planets) can be sandwiched between them.
 *
 * Look and placement are matched to the reference frame ref_f4s.png (@TheSpaceRaceYT, Pluto video, 3:54):
 * the camera below was fitted to the belt edges measured in that frame.
 *
 * Deterministic (Flodit PDF section 14): every rock comes from remotion random() with fixed seeds,
 * no Math.random, no timers. The same props always render the same image.
 *
 * Usage: <KuiperBelt3D half="back" panX={pan} />  ...2D sun and planets...  <KuiperBelt3D half="front" panX={pan} />
 * panX shifts the whole belt horizontally in screen pixels (a lens shift, so it matches a 2D translate exactly).
 */
import React, { useEffect, useLayoutEffect, useMemo } from 'react';
import { AbsoluteFill, random } from 'remotion';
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
const R = 100; // outer ring radius in world units

// Camera fitted to the reference belt edges (see header). Angles in radians, f in pixels,
// sx/sy = principal point shift in pixels, k = inner radius / outer radius.
// Fit residual 8.4 px RMS over 230 edge points. On screen (panX 0) the outer edge spans x -644..1939, y 469..1041,
// the inner edge x -261..1589, y 512..912; the ring centre projects to (681, 666) and the back/front split
// (rocks farther or nearer than the ring centre) crosses the belt at about y 665 on both sides.
const CAM = { d: 3.1878, e: 0.2122, yaw: -0.0824, pitch: -0.1888, roll: -0.0017, f: 3887.8, k: 0.7338, sx: 34.45, sy: 32.06 };
// Point on screen where the 2D sun sits. Its light is placed where that pixel's ray meets the ring plane,
// then lifted SUN_LIFT above the plane so rock tops catch it.
const SUN_PX = { x: 583, y: 752 };
const SUN_LIFT = 0.18 * R;
// The back band reads as a dimmer, finer rim in the reference: its lights are scaled down and its rocks made smaller.
const BACK_DIM = 0.7;
const BACK_ROCK_SCALE = 0.8;
// Rounds 8 and 9 (2026-12-17; round 9 lifted the near band back toward lit grey): in the reference the near band is backlit by the sun, so its rocks read as dark
// silhouettes with the 2D glow showing through the gaps; the far right of the near band stays softly lit.
const FRONT_SHADE = 0.75; // rock albedo in the near band
const FRONT_ROCK_SCALE = 0.95; // round 14: 1.15 read as flat chunky flakes // round 12: bigger, sparser rocks with dark gaps (Gemini watched the pair)
const FRONT_KEY = 0.85; // key light share in the near band
const FRONT_AMBIENT = 0.6; // ambient share in the near band
const WARM_RADIUS_PX = 340; // round 13: the sun's gold reaches further along the near band // round 10: how far from the sun the near rocks are painted warm

export type KuiperBelt3DProps = {
  half: 'back' | 'front';
  panX?: number;
  /** total rocks in the whole ring (both halves) */
  count?: number;
  style?: React.CSSProperties;
};

const camPosition = () => new THREE.Vector3(0, R * CAM.d * Math.sin(CAM.e), R * CAM.d * Math.cos(CAM.e));
const camRotation = () => new THREE.Euler(CAM.pitch, CAM.yaw, CAM.roll, 'YXZ');

// World point that projects to the given screen pixel and lies at height y above the ring plane.
const pointOnScreenRay = (px: number, py: number, y: number) => {
  const q = new THREE.Quaternion().setFromEuler(camRotation());
  const dir = new THREE.Vector3((px - (W / 2 + CAM.sx)) / CAM.f, -(py - (H / 2 + CAM.sy)) / CAM.f, -1).applyQuaternion(q);
  const o = camPosition();
  const t = (y - o.y) / dir.y;
  return o.add(dir.multiplyScalar(t));
};

// Low-poly rock: icosahedron or dodecahedron with seeded per-vertex jitter (shared corners move together).
const makeRockGeometry = (variant: number): THREE.BufferGeometry => {
  const g = variant % 2 === 0 ? new THREE.IcosahedronGeometry(1, 1) : new THREE.DodecahedronGeometry(1, 0);
  const pos = g.getAttribute('position') as THREE.BufferAttribute;
  const v = new THREE.Vector3();
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const key = `${variant}:${Math.round(v.x * 1000)},${Math.round(v.y * 1000)},${Math.round(v.z * 1000)}`;
    v.multiplyScalar(0.68 + 0.6 * random(`rockv-${key}`));
    pos.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals();
  return g;
};

const VARIANTS = 4;

type BeltBuild = { meshes: THREE.InstancedMesh[]; dispose: () => void };

const buildBelt = (half: 'back' | 'front', count: number): BeltBuild => {
  const camPos = camPosition();
  const fwd = new THREE.Vector3(0, 0, -1).applyEuler(camRotation());
  const centreDepth = new THREE.Vector3().sub(camPos).dot(fwd);

  const geos = Array.from({ length: VARIANTS }, (_, i) => makeRockGeometry(i));
  const mat = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: 0.32, metalness: 0, flatShading: true });

  const buckets: { m: THREE.Matrix4; c: THREE.Color }[][] = Array.from({ length: VARIANTS }, () => []);
  const warmBuckets: { m: THREE.Matrix4; c: THREE.Color }[][] = Array.from({ length: VARIANTS }, () => []);
  const warmMat = new THREE.MeshBasicMaterial({ color: '#ffffff' });
  const p = new THREE.Vector3();
  const quat = new THREE.Quaternion();
  const scl = new THREE.Vector3();
  const eul = new THREE.Euler();
  const inner = CAM.k * R;
  const projCam = new THREE.PerspectiveCamera(THREE.MathUtils.radToDeg(2 * Math.atan(H / 2 / CAM.f)), W / H, R * 0.5, R * 10);
  projCam.position.copy(camPos);
  projCam.rotation.copy(camRotation());
  projCam.setViewOffset(W, H, -CAM.sx, -CAM.sy, W, H);
  projCam.updateProjectionMatrix();
  projCam.updateMatrixWorld();

  for (let i = 0; i < count; i++) {
    const a = random(`belt-a-${i}`) * Math.PI * 2;
    const u = random(`belt-r-${i}`);
    const r = inner + (R - inner) * (u * 1.06 - 0.03);
    const y = (random(`belt-y-${i}`) - 0.5) * 0.012 * R;
    p.set(Math.cos(a) * r, y, Math.sin(a) * r);
    const depth = p.clone().sub(camPos).dot(fwd);
    const isBack = depth > centreDepth;
    if ((half === 'back') !== isBack) continue;

    // size in world units (front band is about 16.7 px per unit, back band about 9.7)
    const sz = (0.15 + 0.3 * Math.pow(random(`belt-s-${i}`), 2)) * (isBack ? BACK_ROCK_SCALE : FRONT_ROCK_SCALE);
    // lying flat and stretched along world X (about screen horizontal): the reference rocks read as horizontal streaks
    eul.set((random(`belt-rx-${i}`) - 0.5) * 0.8, (random(`belt-ry-${i}`) - 0.5) * 0.9, (random(`belt-rz-${i}`) - 0.5) * 0.5, 'YXZ');
    quat.setFromEuler(eul);
    scl.set(sz * (1.9 + 1.5 * random(`belt-e-${i}`)), sz * (0.4 + 0.25 * random(`belt-f-${i}`)), sz * (0.8 + 0.3 * random(`belt-g-${i}`)));
    const m = new THREE.Matrix4().compose(p.clone(), quat, scl.clone());
    const shade = 0.5 + 0.5 * random(`belt-c-${i}`);
    const albedo = isBack ? 1 : FRONT_SHADE;
    const c = new THREE.Color(0.5 * shade * albedo, 0.55 * shade * albedo, 0.64 * shade * albedo); // round 13: cooler slate
    if (!isBack) {
      // Round 10 method change (the near band kept coming back as the biggest difference): paint, don't light.
      // Near rocks are coloured by their on-screen distance to the 2D sun: warm and bright under it (the
      // reference's sunlit rocks), grey further away; the random shade keeps the dark streaks between them.
      const sp = p.clone().project(projCam);
      const sx = (sp.x * 0.5 + 0.5) * W, sy = (-sp.y * 0.5 + 0.5) * H;
      const d = Math.hypot(sx - SUN_PX.x, (sy - SUN_PX.y) * 1.6);
      const w = Math.exp(-Math.pow(d / WARM_RADIUS_PX, 2));
      if (random(`belt-warm-${i}`) < Math.min(1, w * 1.6)) { // round 11: fade the warm patch out rock by rock, no hard edge
        // unlit: the painted colour shows as is. Bright warm tops, with every third rock kept as a dark streak.
        const streak = random(`belt-streak-${i}`) < 0.45; // round 11: more dark streaks, brighter tops (more contrast)
        const base = streak ? new THREE.Color(0.07, 0.06, 0.05) : new THREE.Color(0.35, 0.33, 0.3).multiplyScalar(shade);
        const warm = streak ? new THREE.Color(0.1, 0.08, 0.04) : new THREE.Color(0.95, 0.8, 0.45).multiplyScalar(0.6 + 0.25 * shade); // rounds 12 to 15: gold under the sun only (round 14 spread it too far)
        warmBuckets[i % VARIANTS].push({ m, c: base.lerp(warm, Math.min(1, 0.35 + w * 0.9)) });
        continue;
      }
    }
    buckets[i % VARIANTS].push({ m, c });
  }

  const all = [...buckets.map((list, vi) => ({ list, vi, material: mat as THREE.Material })),
               ...warmBuckets.map((list, vi) => ({ list, vi, material: warmMat as THREE.Material }))];
  const meshes = all.map(({ list, vi, material }) => {
    const mesh = new THREE.InstancedMesh(geos[vi], material, Math.max(1, list.length));
    list.forEach(({ m, c }, j) => {
      mesh.setMatrixAt(j, m);
      mesh.setColorAt(j, c);
    });
    mesh.count = list.length;
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.frustumCulled = false;
    return mesh;
  });
  return {
    meshes,
    dispose: () => {
      geos.forEach((g) => g.dispose());
      mat.dispose();
      warmMat.dispose();
      meshes.forEach((m) => m.dispose());
    },
  };
};

const CameraRig: React.FC<{ camera: THREE.PerspectiveCamera; panX: number }> = ({ camera, panX }) => {
  // Runs before @remotion/three advances the frame, so the lens shift is always current.
  useLayoutEffect(() => {
    camera.setViewOffset(W, H, -(CAM.sx + panX), -CAM.sy, W, H);
    camera.updateProjectionMatrix();
  }, [camera, panX]);
  return null;
};

export const KuiperBelt3D: React.FC<KuiperBelt3DProps> = ({ half, panX = 0, count = 24000, style }) => {
  const camera = useMemo(() => {
    const cam = new THREE.PerspectiveCamera(THREE.MathUtils.radToDeg(2 * Math.atan(H / 2 / CAM.f)), W / H, R * 0.5, R * 10);
    cam.position.copy(camPosition());
    cam.rotation.copy(camRotation());
    cam.setViewOffset(W, H, -(CAM.sx + panX), -CAM.sy, W, H);
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
    (cam as THREE.PerspectiveCamera & { manual?: boolean }).manual = true;
    return cam;
    // panX is applied by CameraRig after the first frame
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  const belt = useMemo(() => buildBelt(half, count), [half, count]);
  const dim = half === 'back' ? BACK_DIM : 1;
  useEffect(() => () => belt.dispose(), [belt]);
  const sun = useMemo(() => pointOnScreenRay(SUN_PX.x, SUN_PX.y, 0).add(new THREE.Vector3(0, SUN_LIFT, 0)), []);
  // key light from above and slightly behind the belt, so rock tops and far faces are lit
  const key = useMemo(() => new THREE.Vector3(0.25, 1, -0.45).normalize().multiplyScalar(R * 3), []);

  return (
    <AbsoluteFill style={{ pointerEvents: 'none', ...style }}>
      <ThreeCanvas width={W} height={H} camera={camera} flat gl={{ alpha: true, antialias: true }} style={{ background: 'transparent' }}>
        <CameraRig camera={camera} panX={panX} />
        <ambientLight intensity={0.12 * dim * (half === 'front' ? FRONT_AMBIENT : 1)} color="#c9d0e0" />
        <directionalLight position={key} intensity={0.34 * dim * (half === 'front' ? FRONT_KEY : 1)} color="#e6ebff" />
        <pointLight position={sun} intensity={20 * dim} distance={R * 0.95} decay={0} color="#fff3dc" />
        {belt.meshes.map((m, i) => (
          <primitive key={`${half}-${i}`} object={m} />
        ))}
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
