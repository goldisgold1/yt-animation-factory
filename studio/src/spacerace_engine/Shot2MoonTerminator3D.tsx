import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';
import { AbsoluteFill, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { SHOTS, SPACERACE_CONFIG, easeInOutCubic } from './tokens';

/**
 * Shot 2 (4.17s - 11.75s): True Photoreal 3D NASA SVS CGI Moon Kit #4720.
 * - Real 4K LRO Albedo + Real LOLA Laser-Altimetry Tangent Normal Map + 3D Crater Displacement
 * - Soft-feathered translucent expanding circular iris reveal (matches @TheSpaceRaceYT 0:05-0:06!)
 * - Centered sweeping orbital push-in curving across razor-sharp lunar south-pole crater terminator
 * - ZERO pasted UI overlays, ZERO left-edge cropping!
 */
export const Shot2MoonTerminator3D: React.FC = () => {
  const frame = useCurrentFrame();
  const frameRef = useRef(frame);
  frameRef.current = frame;

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const stateRef = useRef<{
    renderer: THREE.WebGLRenderer;
    scene: THREE.Scene;
    camera: THREE.PerspectiveCamera;
    moon: THREE.Mesh;
    sun: THREE.DirectionalLight;
    ready: boolean;
  } | null>(null);

  const renderAtFrame = (local: number) => {
    const st = stateRef.current;
    if (!st || !st.ready) return;

    const total = SHOTS.shot2End - SHOTS.shot2Start;
    const u = Math.max(0, Math.min(1, local / total));
    const smooth = easeInOutCubic(u);

    // Pure physics-accurate orbital camera arc around a FIXED sunlit Moon (ZERO mechanical sun shift!)
    const radius = interpolate(smooth, [0, 0.48, 1], [8.9, 6.8, 5.15]);
    const orbitAz = interpolate(smooth, [0, 1], [-0.14, 0.54]);
    const orbitEl = interpolate(smooth, [0, 1], [0.02, -0.26]);

    const camX = radius * Math.sin(orbitAz) * Math.cos(orbitEl);
    const camY = radius * Math.sin(orbitEl);
    const camZ = radius * Math.cos(orbitAz) * Math.cos(orbitEl);

    const lookX = interpolate(smooth, [0, 1], [0.0, 0.16]);
    const lookY = interpolate(smooth, [0, 1], [0.0, -0.52]);

    st.camera.position.set(camX, camY, camZ);
    st.camera.lookAt(lookX, lookY, 0.0);

    // Subtle real lunar rotation; Sun stays LOCKED in inertial space for natural terminator sweep!
    st.moon.rotation.y = -1.30 + u * 0.12;
    st.moon.rotation.x = 0.18;
    st.sun.position.set(-15.0, 3.0, 4.2);

    st.renderer.render(st.scene, st.camera);
  };

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const handle = delayRender('Loading NASA SVS #4720 4K LRO + LOLA Moon');

    const renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: false,
      preserveDrawingBuffer: true,
    });
    renderer.setSize(SPACERACE_CONFIG.width, SPACERACE_CONFIG.height, false);
    renderer.setPixelRatio(1);
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.18;
    renderer.outputColorSpace = THREE.SRGBColorSpace;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#000000');

    const camera = new THREE.PerspectiveCamera(
      34,
      SPACERACE_CONFIG.width / SPACERACE_CONFIG.height,
      0.1,
      200
    );
    camera.position.set(0, 0, 9.2);

    // Pure directional space sunlight (ambient = 0.0 for authentic pitch-black lunar terminator!)
    const sun = new THREE.DirectionalLight(0xfffef8, 4.4);
    sun.position.set(-13, 3.4, 7.5);
    scene.add(sun);

    const geo = new THREE.SphereGeometry(2.6, 180, 136);
    const mat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.96,
      metalness: 0.0,
      normalScale: new THREE.Vector2(1.15, 1.15),
      displacementScale: 0.036,
      displacementBias: -0.018,
    });
    const moon = new THREE.Mesh(geo, mat);
    scene.add(moon);

    stateRef.current = { renderer, scene, camera, moon, sun, ready: false };

    const loader = new THREE.TextureLoader();
    let loaded = 0;
    const doneOne = () => {
      loaded++;
      if (loaded >= 3) {
        mat.needsUpdate = true;
        if (stateRef.current) {
          stateRef.current.ready = true;
          renderAtFrame(frameRef.current);
        }
        continueRender(handle);
      }
    };

    loader.load(
      staticFile('spacerace_assets/textures/nasa_lroc_color_4k.jpg'),
      (tex) => {
        tex.colorSpace = THREE.SRGBColorSpace;
        tex.anisotropy = 8;
        mat.map = tex;
        doneOne();
      },
      undefined,
      doneOne
    );

    loader.load(
      staticFile('spacerace_assets/textures/nasa_lola_normal_2k.png'),
      (tex) => {
        tex.colorSpace = THREE.NoColorSpace;
        tex.anisotropy = 8;
        mat.normalMap = tex;
        doneOne();
      },
      undefined,
      doneOne
    );

    loader.load(
      staticFile('spacerace_assets/textures/nasa_lola_height_2k.png'),
      (tex) => {
        tex.colorSpace = THREE.NoColorSpace;
        mat.displacementMap = tex;
        doneOne();
      },
      undefined,
      doneOne
    );

    return () => {
      geo.dispose();
      mat.dispose();
      renderer.dispose();
      stateRef.current = null;
    };
  }, []);

  useEffect(() => {
    renderAtFrame(frame);
  }, [frame]);

  const absFrame = frame + SHOTS.shot2Start;

  // Soft translucent radial iris reveal (NO hard black stamp over speaker!)
  const irisT = interpolate(absFrame, [SHOTS.irisStart, SHOTS.irisEnd], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const irisEase = easeInOutCubic(irisT);
  const irisRadius = irisEase * 120;
  const irisOpacity = interpolate(irisT, [0, 0.35, 1], [0, 0.92, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Drop cleanly THROUGH pure darkness (frames 262..274 -> 2 dark shadow frames before Crater emerges!)
  const outOpacity = interpolate(absFrame, [262, 274], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const maskCss =
    irisT < 0.99
      ? `radial-gradient(circle at 50% 50%, rgba(0,0,0,1) ${Math.max(0, irisRadius - 14)}%, rgba(0,0,0,0) ${irisRadius}%)`
      : undefined;

  return (
    <AbsoluteFill
      style={{
        opacity: irisOpacity * outOpacity,
        WebkitMaskImage: maskCss,
        maskImage: maskCss,
        backgroundColor: '#000000',
      }}
    >
      <canvas
        ref={canvasRef}
        width={SPACERACE_CONFIG.width}
        height={SPACERACE_CONFIG.height}
        style={{ width: '100%', height: '100%', display: 'block' }}
      />
    </AbsoluteFill>
  );
};
