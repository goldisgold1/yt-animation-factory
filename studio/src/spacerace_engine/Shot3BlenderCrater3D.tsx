import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { AbsoluteFill, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { SHOTS, SPACERACE_CONFIG, easeInOutCubic } from './tokens';

const CRATER_VERT = `
  varying vec3 vWorldPos;
  varying vec3 vWorldNormal;
  void main() {
    vec4 wp = modelMatrix * vec4(position, 1.0);
    vWorldPos = wp.xyz;
    vWorldNormal = normalize(mat3(modelMatrix) * normal);
    gl_Position = projectionMatrix * viewMatrix * wp;
  }
`;

// Upgraded 4K-calibrated Blender Shackleton Crater GLSL shader:
// - Deep pit Ambient Occlusion so crater floor plunges into dark abyss
// - Crisp high-frequency rocky regolith micro-bump catching razor-sharp low-angle sunlight ONLY on ridges (ZERO fog smudge!)
// - Hardware fwidth() uniform 1.35px anti-aliased indigo -> ocean-teal -> emerald -> olive contour rings
const CRATER_FRAG = `
  uniform vec3 uCamPos;
  uniform float uSweepPhase;
  varying vec3 vWorldPos;
  varying vec3 vWorldNormal;

  float hash(vec2 p) {
    return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
  }

  float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(
      mix(hash(i + vec2(0.0, 0.0)), hash(i + vec2(1.0, 0.0)), u.x),
      mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
      u.y
    );
  }

  float fbm(vec2 p) {
    float v = 0.0;
    float a = 0.5;
    for (int i = 0; i < 5; i++) {
      v += a * noise(p);
      p *= 2.17;
      a *= 0.48;
    }
    return v;
  }

  vec3 elevationPalette(float t) {
    vec3 indigo  = vec3(0.24, 0.30, 0.62);
    vec3 teal    = vec3(0.16, 0.52, 0.58);
    vec3 emerald = vec3(0.24, 0.66, 0.42);
    vec3 olive   = vec3(0.52, 0.68, 0.30);
    if (t < 0.36) return mix(indigo, teal, smoothstep(0.04, 0.36, t));
    if (t < 0.72) return mix(teal, emerald, smoothstep(0.36, 0.72, t));
    return mix(emerald, olive, smoothstep(0.72, 0.98, t));
  }

  void main() {
    // Organic lunar DEM elevation perturbation breaks up mathematical symmetry inside the crater funnel!
    vec2 uv = vWorldPos.xz;
    float demWarp = 0.26 * (fbm(uv * 0.42 + vec2(1.7, -2.3)) - 0.5)
                  + 0.12 * (fbm(uv * 1.35 - vec2(3.1, 0.8)) - 0.5)
                  + 0.04 * (fbm(uv * 3.8 + vec2(0.4, 4.2)) - 0.5);
    float elev = vWorldPos.y + demWarp;
    float normH = clamp((elev + 3.45) / 5.45, 0.0, 1.0);

    // High-frequency fractured lunar rock micro-bump across undulating highlands
    float eps = 0.035;
    float n0 = fbm(uv * 3.6) + 0.65 * fbm(uv * 15.0);
    float nx = fbm((uv + vec2(eps, 0.0)) * 3.6) + 0.65 * fbm((uv + vec2(eps, 0.0)) * 15.0);
    float nz = fbm((uv + vec2(0.0, eps)) * 3.6) + 0.65 * fbm((uv + vec2(0.0, eps)) * 15.0);
    vec3 n = normalize(vWorldNormal + vec3((n0 - nx) * 1.45, 0.0, (n0 - nz) * 1.45));

    // Deep crater pit Ambient Occlusion so bottom of pit drops smoothly into shadow mystery
    float pitAO = smoothstep(-3.7, -0.35, vWorldPos.y);
    vec3 baseCol = vec3(0.012, 0.014, 0.018) * (0.30 + 0.70 * pitAO);

    // Low-angle raking solar directional graze revealing real shaded lunar DEM ridges across the landscape!
    vec3 L = normalize(vec3(0.74, 0.17, -0.65));
    vec3 V = normalize(uCamPos - vWorldPos);
    vec3 H = normalize(L + V);

    float ndl = max(dot(n, L), 0.0);
    // Broad subtle lunar DEM terrain relief + stronger crisp specular glint on elevated upper-right crater rim
    float rimBoost = 0.32 + 0.68 * smoothstep(-0.2, 0.9, vWorldPos.y) * smoothstep(-2.0, 9.0, vWorldPos.x);
    float rockySpec = pow(max(dot(n, H), 0.0), 38.0) * 0.42 * rimBoost;
    float rockyDiff = pow(ndl, 1.55) * 0.16 * rimBoost;
    vec3 regolithLight = vec3(0.92, 0.95, 1.0) * (rockyDiff + rockySpec) * pitAO;

    // Hardware fwidth() razor-thin irregular lunar DEM contour bands
    float val = elev * 5.0;
    float fw = max(fwidth(val), 0.0005);
    float gridDist = abs(fract(val - 0.5) - 0.5) / fw;
    float line = 1.0 - smoothstep(0.62, 1.55, gridDist);

    float pitLineDim = 0.42 + 0.58 * smoothstep(-3.6, -1.0, vWorldPos.y);
    float pulse = 0.88 + 0.16 * sin(elev * 1.5 - uSweepPhase);
    float camDist = length(uCamPos.xz - vWorldPos.xz);
    float distFade = smoothstep(52.0, 12.0, camDist);

    vec3 contourCol = elevationPalette(normH) * 0.86 * pulse * distFade * pitLineDim;
    vec3 finalCol = baseCol + regolithLight + contourCol * line;
    finalCol = pow(max(finalCol, 0.0), vec3(0.95));
    gl_FragColor = vec4(finalCol, 1.0);
  }
`;

/**
 * Shot 3 (11.08s - 20.38s): Real Blender 5.2 Shackleton Crater .glb with dramatic continuous
 * sweeping 3D aerial drone flyover & pitch dive right toward the deep crater pit!
 */
export const Shot3BlenderCrater3D: React.FC = () => {
  const frame = useCurrentFrame();
  const frameRef = useRef(frame);
  frameRef.current = frame;

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const stateRef = useRef<{
    renderer: THREE.WebGLRenderer;
    scene: THREE.Scene;
    camera: THREE.PerspectiveCamera;
    uniforms: { uCamPos: { value: THREE.Vector3 }; uSweepPhase: { value: number } };
    ready: boolean;
  } | null>(null);

  const renderAtFrame = (local: number) => {
    const st = stateRef.current;
    if (!st || !st.ready) return;

    const total = SHOTS.shot3End - SHOTS.shot3Start;
    const u = Math.max(0, Math.min(1, local / total));
    const smooth = easeInOutCubic(u);

    // Bold sweeping 3D aerial glide forward + lateral arc + smooth downward pitch into the Shackleton pit!
    const camX = interpolate(smooth, [0, 1], [-5.2, -0.4]);
    const camY = interpolate(smooth, [0, 1], [12.0, 6.2]);
    const camZ = interpolate(smooth, [0, 1], [17.8, 6.8]);

    const lookX = interpolate(smooth, [0, 1], [1.6, 4.4]);
    const lookY = interpolate(smooth, [0, 1], [-0.2, -1.35]);
    const lookZ = interpolate(smooth, [0, 1], [-4.6, -7.4]);

    st.camera.position.set(camX, camY, camZ);
    st.camera.lookAt(lookX, lookY, lookZ);
    st.uniforms.uCamPos.value.copy(st.camera.position);
    st.uniforms.uSweepPhase.value = u * 5.2;

    st.renderer.render(st.scene, st.camera);
  };

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const handle = delayRender('Loading Blender 5.2 Shackleton Crater GLB');

    const renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: false,
      preserveDrawingBuffer: true,
    });
    renderer.setSize(SPACERACE_CONFIG.width, SPACERACE_CONFIG.height, false);
    renderer.setPixelRatio(1);
    renderer.outputColorSpace = THREE.SRGBColorSpace;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#000000');

    const camera = new THREE.PerspectiveCamera(
      34,
      SPACERACE_CONFIG.width / SPACERACE_CONFIG.height,
      0.1,
      200
    );
    camera.position.set(-5.2, 12.0, 17.8);
    camera.lookAt(1.6, -0.2, -4.6);

    const uniforms = {
      uCamPos: { value: new THREE.Vector3(-5.2, 12.0, 17.8) },
      uSweepPhase: { value: 0 },
    };

    const contourMat = new THREE.ShaderMaterial({
      vertexShader: CRATER_VERT,
      fragmentShader: CRATER_FRAG,
      uniforms,
      side: THREE.FrontSide,
    });

    stateRef.current = { renderer, scene, camera, uniforms, ready: false };

    const loader = new GLTFLoader();
    loader.load(
      staticFile('spacerace_assets/3d_models/shackleton_crater_blender52_v3.glb'),
      (gltf) => {
        gltf.scene.traverse((child) => {
          if ((child as THREE.Mesh).isMesh) {
            const m = child as THREE.Mesh;
            m.material = contourMat;
            m.geometry.computeVertexNormals();
          }
        });
        scene.add(gltf.scene);
        if (stateRef.current) {
          stateRef.current.ready = true;
          renderAtFrame(frameRef.current);
        }
        continueRender(handle);
      },
      undefined,
      () => {
        if (stateRef.current) {
          stateRef.current.ready = true;
          renderAtFrame(frameRef.current);
        }
        continueRender(handle);
      }
    );

    return () => {
      contourMat.dispose();
      renderer.dispose();
      stateRef.current = null;
    };
  }, []);

  useEffect(() => {
    renderAtFrame(frame);
  }, [frame]);

  const absFrame = frame + SHOTS.shot3Start;
  // Emerge cleanly out of pure lunar darkness (frames 276..290)
  const inOpacity = interpolate(absFrame, [276, 290], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill style={{ opacity: inOpacity, backgroundColor: '#000000' }}>
      <canvas
        ref={canvasRef}
        width={SPACERACE_CONFIG.width}
        height={SPACERACE_CONFIG.height}
        style={{ width: '100%', height: '100%', display: 'block' }}
      />
    </AbsoluteFill>
  );
};
