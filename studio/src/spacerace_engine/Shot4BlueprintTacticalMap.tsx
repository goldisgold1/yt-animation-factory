import React, { useEffect, useRef } from 'react';
import * as THREE from 'three';
import { AbsoluteFill, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from 'remotion';
import '@fontsource/archivo-black';
import '@fontsource/space-grotesk/700.css';
import { SHOTS, SPACERACE_CONFIG, SPACERACE_PALETTE, easeOutCubic } from './tokens';

// Deterministic starfield for deep-navy tactical backdrop (matches moonhole_06_0120s_4k.png)
const STARS = Array.from({ length: 110 }).map((_, i) => {
  const s1 = Math.sin(i * 127.1 + 19.3) * 43758.5453;
  const s2 = Math.sin(i * 269.5 + 47.1) * 28419.1234;
  const s3 = Math.sin(i * 419.2 + 11.7) * 19283.7711;
  return {
    x: (s1 - Math.floor(s1)) * 1920,
    y: (s2 - Math.floor(s2)) * 1080,
    r: 0.7 + (s3 - Math.floor(s3)) * 1.4,
    op: 0.25 + (s3 - Math.floor(s3)) * 0.55,
  };
});

/**
 * Shot 4 (20.33s - 24.46s): Flat Matte Deep-Navy Tactical Moon Map Overlay.
 * Modeled directly from Moon Hole 02:00 ("SEA OF TRANQUILITY" + A11 red/white pin)
 * + Moon Hole 14:30 (subtle blueprint grid) + Europa 01:09 ("1979" sharp white horizontal-wipe stamp).
 * ZERO Carter glowing neon wireframes, ZERO HUD boxes, ZERO duplicate labels!
 */
export const Shot4BlueprintTacticalMap: React.FC = () => {
  const local = useCurrentFrame();
  const localRef = useRef(local);
  localRef.current = local;

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const stateRef = useRef<{
    renderer: THREE.WebGLRenderer;
    scene: THREE.Scene;
    camera: THREE.PerspectiveCamera;
    moon: THREE.Mesh;
    ready: boolean;
  } | null>(null);

  const renderAtLocal = (f: number) => {
    const st = stateRef.current;
    if (!st || !st.ready) return;
    const u = Math.max(0, Math.min(1, f / (SHOTS.shot4End - SHOTS.shot4Start)));
    st.moon.rotation.y = -1.45 + u * 0.14;
    st.camera.position.z = 7.6 - u * 0.22;
    st.renderer.render(st.scene, st.camera);
  };

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const handle = delayRender('Loading NASA Moon for Tactical Map');

    const renderer = new THREE.WebGLRenderer({
      canvas,
      antialias: true,
      alpha: true,
      preserveDrawingBuffer: true,
    });
    renderer.setSize(SPACERACE_CONFIG.width, SPACERACE_CONFIG.height, false);
    renderer.setPixelRatio(1);
    renderer.outputColorSpace = THREE.SRGBColorSpace;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(
      34,
      SPACERACE_CONFIG.width / SPACERACE_CONFIG.height,
      0.1,
      100
    );
    camera.position.set(0, 0, 7.6);

    // Dramatic 3D documentary directional lighting on the Moon globe (matching Shot 2 realism!)
    const key = new THREE.DirectionalLight(0xfffef8, 3.6);
    key.position.set(-10.5, 3.8, 5.2);
    scene.add(key);
    const rim = new THREE.DirectionalLight(0x5280cc, 0.72);
    rim.position.set(10, -2, -4);
    scene.add(rim);
    const fill = new THREE.AmbientLight(0x9ab2d8, 0.09);
    scene.add(fill);

    const geo = new THREE.SphereGeometry(2.02, 128, 96);
    const mat = new THREE.MeshStandardMaterial({
      color: 0xffffff,
      roughness: 0.95,
      metalness: 0.0,
      normalScale: new THREE.Vector2(1.4, 1.4),
    });
    const moon = new THREE.Mesh(geo, mat);
    moon.rotation.y = -1.45;
    moon.rotation.x = 0.22;
    scene.add(moon);

    stateRef.current = { renderer, scene, camera, moon, ready: false };

    const loader = new THREE.TextureLoader();
    let loaded = 0;
    const doneOne = () => {
      loaded++;
      if (loaded >= 2) {
        mat.needsUpdate = true;
        if (stateRef.current) {
          stateRef.current.ready = true;
          renderAtLocal(localRef.current);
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

    return () => {
      geo.dispose();
      mat.dispose();
      renderer.dispose();
      stateRef.current = null;
    };
  }, []);

  useEffect(() => {
    renderAtLocal(local);
  }, [local]);

  // Smooth editorial animations synced to audio UI ticks (f12 = 20.83s, f46 = 22.25s)
  const regionOpacity = easeOutCubic(interpolate(local, [4, 18], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const lineProg = easeOutCubic(interpolate(local, [10, 24], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const labelOpacity = easeOutCubic(interpolate(local, [15, 25], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));
  const stampWipe = easeOutCubic(interpolate(local, [44, 58], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }));

  // Target pin sits cleanly over lunar South Pole rim (x=964, y=826); leader extends cleanly left to x=516
  const pinX = 964;
  const pinY = 816;
  const lineEndX = 446;
  const curLineX = pinX - (pinX - lineEndX) * lineProg;

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at 50% 48%, ${SPACERACE_PALETTE.blueprintNavy} 0%, ${SPACERACE_PALETTE.blueprintNavyEdge} 100%)`,
        overflow: 'hidden',
      }}
    >
      {/* Subtle 1px blueprint architectural square grid (Moon Hole 14:30 signature texture) */}
      <AbsoluteFill
        style={{
          backgroundImage: `linear-gradient(to right, ${SPACERACE_PALETTE.blueprintGrid} 1px, transparent 1px), linear-gradient(to bottom, ${SPACERACE_PALETTE.blueprintGrid} 1px, transparent 1px)`,
          backgroundSize: '84px 84px',
          opacity: 0.65,
        }}
      />

      {/* Crisp sparse space starfield */}
      <svg width={1920} height={1080} style={{ position: 'absolute', inset: 0 }}>
        {STARS.map((s, idx) => (
          <circle key={idx} cx={s.x} cy={s.y} r={s.r} fill="#FFFFFF" opacity={s.op} />
        ))}
      </svg>

      {/* Photoreal 3D NASA Moon centered cleanly */}
      <canvas
        ref={canvasRef}
        width={SPACERACE_CONFIG.width}
        height={SPACERACE_CONFIG.height}
        style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }}
      />

      {/* Editorial Crimson Basin Highlight + Red/White Target Pin + Yellow Leader Line (Moon Hole 02:00 exact craft!) */}
      <svg width={1920} height={1080} viewBox="0 0 1920 1080" style={{ position: 'absolute', inset: 0 }}>
        <defs>
          <filter id="softRegion" x="-30%" y="-30%" width="160%" height="160%">
            <feGaussianBlur stdDeviation="10" />
          </filter>
        </defs>

        {/* Organic irregular lunar-maria crimson highlight polygon (exact Sea of Tranquility style, NOT a smooth oval!) */}
        <path
          d="M 862 802 L 882 778 L 908 772 L 928 756 L 964 764 L 992 752 L 1022 768 L 1046 786 L 1068 814 L 1054 842 L 1032 854 L 1018 874 L 982 882 L 952 872 L 924 884 L 892 868 L 874 846 L 856 828 Z"
          fill={SPACERACE_PALETTE.crimsonHighlight}
          opacity={regionOpacity * 0.72}
          filter="url(#softRegion)"
        />

        {/* Crisp thin horizontal yellow leader line */}
        {lineProg > 0.01 && (
          <line
            x1={pinX}
            y1={pinY}
            x2={curLineX}
            y2={pinY}
            stroke={SPACERACE_PALETTE.editorialYellow}
            strokeWidth={2.5}
          />
        )}

        {/* Red pin with clean crisp white border (exact A11 marker style) */}
        <g opacity={regionOpacity}>
          <circle
            cx={pinX}
            cy={pinY}
            r={16}
            fill={SPACERACE_PALETTE.pinRed}
            stroke="#FFFFFF"
            strokeWidth={3.5}
          />
        </g>
      </svg>

      {/* Bold Condensed Uppercase Yellow Callout — strictly left of Moon rim with zero overlap */}
      <div
        style={{
          position: 'absolute',
          left: 34,
          top: 792,
          width: 396,
          textAlign: 'right',
          opacity: labelOpacity,
          transform: `translateY(${(1 - labelOpacity) * 8}px)`,
          whiteSpace: 'nowrap',
        }}
      >
        <span
          style={{
            display: 'inline-block',
            fontFamily: '"Archivo Black", "Impact", sans-serif',
            fontSize: 42,
            lineHeight: 1.0,
            letterSpacing: '-0.02em',
            color: SPACERACE_PALETTE.editorialYellow,
            transform: 'scaleX(0.74)',
            transformOrigin: 'right center',
            textTransform: 'uppercase',
          }}
        >
          SHACKLETON CRATER
        </span>
      </div>

      {/* Crisp 38px site code cleanly anchored below crimson highlight for instant 360px legibility */}
      <div
        style={{
          position: 'absolute',
          left: pinX - 110,
          top: pinY + 34,
          width: 220,
          textAlign: 'center',
          opacity: regionOpacity,
          fontFamily: '"Space Grotesk", sans-serif',
          fontWeight: 700,
          fontSize: 38,
          letterSpacing: '0.04em',
          color: '#FFFFFF',
          textShadow: '0 3px 10px rgba(0,0,0,1), 0 0 18px rgba(0,0,0,0.95)',
        }}
      >
        89.9° S
      </div>

      {/* Crisp Sharp-Corner White Year Stamp wiping horizontally (exact Europa "1979" signature wipe!) */}
      <div
        style={{
          position: 'absolute',
          right: 136,
          bottom: 112,
          overflow: 'hidden',
          clipPath: `inset(0 ${(1 - stampWipe) * 100}% 0 0)`,
        }}
      >
        <div
          style={{
            backgroundColor: SPACERACE_PALETTE.stampBg,
            padding: '10px 26px 8px 26px',
            boxShadow: '0 8px 24px rgba(0,0,0,0.55)',
          }}
        >
          <span
            style={{
              display: 'inline-block',
              fontFamily: '"Archivo Black", "Impact", sans-serif',
              fontSize: 66,
              lineHeight: 0.96,
              letterSpacing: '-0.03em',
              color: SPACERACE_PALETTE.stampInk,
              transform: 'scaleX(0.82)',
              transformOrigin: 'center',
            }}
          >
            2026
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};
