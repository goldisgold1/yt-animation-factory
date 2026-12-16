/**
 * DC-02 Mercury hero rig (quality budget tier A): the planet with one hard sun and, optionally, a wedge cut out
 * to show the inside. Used for Gate A thumbnails now and the core-reveal payoff shot later.
 *
 * Facts (niches/dizzy-cosmos/projects/DC-02-mercury-interior/00-RESEARCH-PACK-DC-02.md, findings 6 and 7):
 * the metallic core reaches about 85% of Mercury's radius (radius, never volume); the rocky shell above it is
 * about 400 km thick; a solid inner core of 0.3 to 0.7 of the outer core's radius. Proportions below follow that.
 *
 * Map: NASA/JHUAPL/Carnegie MESSENGER "Enhanced Color Mercury Map" (PIA17386), public domain, 4096x2048,
 * https://images.nasa.gov/details/PIA17386 . It is ENHANCED colour (exaggerated to show composition); label it
 * so on screen when used in an episode (viewers ask for honest false-colour labels).
 * Deterministic: frame clock and seeded random only (PDF section 14).
 */
import React, { useEffect, useMemo, useState } from 'react';
import { AbsoluteFill, cancelRender, continueRender, delayRender, random, staticFile, useCurrentFrame } from 'remotion';
import { ThreeCanvas } from '@remotion/three';
import type { ThreeElements } from '@react-three/fiber';
import * as THREE from 'three';
import '@fontsource/barlow-condensed/800.css';

declare module 'react' {
  namespace JSX {
    interface IntrinsicElements extends ThreeElements {}
  }
}

export type MercuryHeroProps = {
  width: number;
  height: number;
  cut: boolean; // remove a wedge to show the layers
  yaw: number; // planet turn, degrees
  tilt: number; // planet tilt toward the camera, degrees
  sunFrom: [number, number, number]; // light direction (towards the light)
  planetX: number; // planet centre, share of width
  planetScale: number; // planet radius, share of height
  glare: number; // 0 to 1, warm sun glare on the light side
  text: string; // 2 to 4 words, empty for none
  textSide: 'left' | 'right';
};

export const DC02_HERO_DEFAULTS: MercuryHeroProps = {
  width: 1280,
  height: 720,
  cut: true,
  yaw: -35,
  tilt: 12,
  sunFrom: [-1, 0.55, 0.9],
  planetX: 0.64,
  planetScale: 0.44,
  glare: 0.5,
  text: 'MOSTLY METAL',
  textSide: 'left',
};

const R_CORE = 0.85; // outer core edge, share of the planet radius
const R_INNER = 0.42; // solid inner core, about 0.5 of the outer core (0.3 to 0.7 measured)
const R_CRUST = 0.975; // thin crust line inside the rocky shell

const useTexture = (src: string) => {
  const [handle] = useState(() => delayRender(`texture ${src}`));
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  useEffect(() => {
    new THREE.TextureLoader().load(
      staticFile(src),
      (t) => {
        t.colorSpace = THREE.SRGBColorSpace;
        t.anisotropy = 8;
        setTex(t);
        continueRender(handle);
      },
      undefined,
      (e) => cancelRender(e),
    );
  }, [handle, src]);
  return tex;
};

// A painted cross-section disc: molten outer core, brighter solid inner core, dark rocky shell, thin crust line.
const makeSectionTexture = (): THREE.CanvasTexture => {
  const s = 1024;
  const c = document.createElement('canvas');
  c.width = s;
  c.height = s;
  const g = c.getContext('2d')!;
  const cx = s / 2;
  const r = s / 2;
  g.fillStyle = '#3a3029'; // rocky shell
  g.beginPath(); g.arc(cx, cx, r, 0, Math.PI * 2); g.fill();
  g.fillStyle = '#6b6158'; // crust
  g.beginPath(); g.arc(cx, cx, r, 0, Math.PI * 2); g.arc(cx, cx, r * R_CRUST, 0, Math.PI * 2, true); g.fill();
  const core = g.createRadialGradient(cx, cx, r * R_INNER * 0.6, cx, cx, r * R_CORE);
  core.addColorStop(0, '#ffd27a');
  core.addColorStop(0.45, '#f08a24');
  core.addColorStop(0.85, '#a8420f');
  core.addColorStop(1, '#5a1f08');
  g.fillStyle = core;
  g.beginPath(); g.arc(cx, cx, r * R_CORE, 0, Math.PI * 2); g.fill();
  const inner = g.createRadialGradient(cx, cx, 0, cx, cx, r * R_INNER);
  inner.addColorStop(0, '#fff6dc');
  inner.addColorStop(0.7, '#ffd890');
  inner.addColorStop(1, '#f0a040');
  g.fillStyle = inner;
  g.beginPath(); g.arc(cx, cx, r * R_INNER, 0, Math.PI * 2); g.fill();
  // seeded swirls of molten metal in the outer core
  for (let i = 0; i < 260; i++) {
    const a = random(`swirl-a-${i}`) * Math.PI * 2;
    const rr = r * (R_INNER + (R_CORE - R_INNER) * random(`swirl-r-${i}`));
    g.strokeStyle = `rgba(255, ${170 + Math.floor(70 * random(`swirl-c-${i}`))}, 90, ${0.05 + 0.12 * random(`swirl-o-${i}`)})`;
    g.lineWidth = 2 + 6 * random(`swirl-w-${i}`);
    g.beginPath();
    g.arc(cx, cx, rr, a, a + 0.3 + 0.6 * random(`swirl-l-${i}`));
    g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
};

const Planet: React.FC<{ p: MercuryHeroProps; map: THREE.Texture }> = ({ p, map }) => {
  const section = useMemo(() => makeSectionTexture(), []);
  // Wedge = the region x > 0 and z > 0 in the planet's own frame, removed where BOTH planes clip.
  const planes = useMemo(() => [new THREE.Plane(new THREE.Vector3(-1, 0, 0), 0), new THREE.Plane(new THREE.Vector3(0, 0, -1), 0)], []);
  const shell = useMemo(
    () =>
      new THREE.MeshStandardMaterial({
        map,
        roughness: 0.95,
        metalness: 0,
        clippingPlanes: p.cut ? planes : [],
        clipIntersection: true,
        side: THREE.DoubleSide,
      }),
    [map, p.cut, planes],
  );
  const faceMat = useMemo(() => new THREE.MeshBasicMaterial({ map: section, side: THREE.DoubleSide }), [section]);
  const rot = new THREE.Euler(THREE.MathUtils.degToRad(p.tilt), THREE.MathUtils.degToRad(p.yaw), 0, 'XYZ');
  return (
    <group rotation={rot}>
      <mesh material={shell}>
        <sphereGeometry args={[1, 256, 128]} />
      </mesh>
      {p.cut && (
        <>
          {/* face on the plane x = 0, covering z > 0 */}
          <mesh material={faceMat} rotation={[0, -Math.PI / 2, 0]}>
            <circleGeometry args={[1, 128, -Math.PI / 2, Math.PI]} />
          </mesh>
          {/* face on the plane z = 0, covering x > 0 */}
          <mesh material={faceMat}>
            <circleGeometry args={[1, 128, -Math.PI / 2, Math.PI]} />
          </mesh>
        </>
      )}
    </group>
  );
};

const Stars: React.FC<{ w: number; h: number }> = ({ w, h }) => (
  <svg width={w} height={h} style={{ position: 'absolute', inset: 0 }}>
    {Array.from({ length: 140 }, (_, i) => (
      <circle key={i} cx={random(`sx-${i}`) * w} cy={random(`sy-${i}`) * h} r={0.4 + 1.1 * random(`sr-${i}`) ** 3}
        fill="#ffffff" opacity={0.15 + 0.55 * random(`so-${i}`) ** 2} />
    ))}
  </svg>
);

export const DC02_MercuryHero: React.FC<Partial<MercuryHeroProps>> = (props) => {
  const p = { ...DC02_HERO_DEFAULTS, ...props };
  useCurrentFrame();
  const map = useTexture('spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg');
  const { width: W, height: H } = p;
  const camera = useMemo(() => {
    const cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
    const dist = 1 / Math.tan(THREE.MathUtils.degToRad(15)) / (p.planetScale * 2);
    cam.position.set(0, 0, dist);
    cam.lookAt(0, 0, 0);
    // shift the planet sideways on screen without changing perspective
    cam.setViewOffset(W, H, -(p.planetX - 0.5) * W, 0, W, H);
    cam.updateProjectionMatrix();
    return cam;
  }, [W, H, p.planetScale, p.planetX]);
  const sun = new THREE.Vector3(...p.sunFrom).normalize().multiplyScalar(10);
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <Stars w={W} h={H} />
      {/* warm glare on the sun side */}
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at ${p.sunFrom[0] < 0 ? '0%' : '100%'} 20%, rgba(255,214,150,${0.55 * p.glare}) 0%, rgba(255,150,60,${0.18 * p.glare}) 28%, rgba(0,0,0,0) 60%)` }} />
      {map && (
        <ThreeCanvas width={W} height={H} camera={camera} gl={{ antialias: true, alpha: true }} style={{ background: 'transparent' }}
          onCreated={({ gl }) => { gl.localClippingEnabled = true; }}>
          <ambientLight intensity={0.05} />
          <directionalLight position={sun} intensity={3.2} color="#fff4e6" />
          <directionalLight position={[2, -1, -3]} intensity={0.25} color="#8fb4ff" />
          <Planet p={p} map={map} />
        </ThreeCanvas>
      )}
      {p.text && (
        <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
          <defs>
            <filter id="tshadow" x="-10%" y="-30%" width="120%" height="160%">
              <feDropShadow dx="0" dy="4" stdDeviation="6" floodColor="#000" floodOpacity="0.9" />
            </filter>
          </defs>
          {p.text.split('\n').map((line, i, all) => (
            <text key={i} x={p.textSide === 'left' ? 56 : W - 56} y={200 + i * 150} textAnchor={p.textSide === 'left' ? 'start' : 'end'}
              fontFamily="Barlow Condensed" fontWeight={800} fontSize={Math.max(...all.map((l) => l.length)) > 7 ? 138 : 168} fill="#FFF4DE" letterSpacing={2}
              stroke="#000" strokeWidth={3} style={{ paintOrder: 'stroke' }} filter="url(#tshadow)">{line}</text>
          ))}
        </svg>
      )}
    </AbsoluteFill>
  );
};
