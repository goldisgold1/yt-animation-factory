import React, { useMemo } from 'react';
import { AbsoluteFill, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import type { ThreeElements } from '@react-three/fiber';
import { ThreeCanvas } from '@remotion/three';
import * as THREE from 'three';

declare module 'react' {
  namespace JSX {
    interface IntrinsicElements extends ThreeElements {}
  }
}

function useGanymedeTexture(): THREE.Texture {
  return useMemo(() => {
    const loader = new THREE.TextureLoader();
    const tex = loader.load(staticFile('spacerace_assets/dc01_ganymede/ganymede_usgs_4k.jpg'));
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = 8;
    return tex;
  }, []);
}

const StarfieldPoints: React.FC = () => {
  const geo = useMemo(() => {
    const pts = new Float32Array(600 * 3);
    let seed = 42019;
    const rand = () => {
      seed = (seed * 1664525 + 1013904223) >>> 0;
      return seed / 4294967296;
    };
    for (let i = 0; i < 600; i++) {
      const th = rand() * Math.PI * 2;
      const ph = Math.acos(2 * rand() - 1);
      const r = 45 + rand() * 30;
      pts[i * 3] = r * Math.sin(ph) * Math.cos(th);
      pts[i * 3 + 1] = r * Math.sin(ph) * Math.sin(th);
      pts[i * 3 + 2] = r * Math.cos(ph);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pts, 3));
    return g;
  }, []);

  return (
    <points geometry={geo}>
      <pointsMaterial color="#DDE8FF" size={0.14} transparent opacity={0.55} sizeAttenuation />
    </points>
  );
};

const DipoleFieldLines: React.FC<{ pulse: number; radius?: number }> = ({ pulse, radius = 2.0 }) => {
  const tubes = useMemo(() => {
    const list: THREE.TubeGeometry[] = [];
    const shells = [3.6, 5.2];
    const azimuthCount = 10;
    for (const L of shells) {
      for (let a = 0; a < azimuthCount; a++) {
        const phi = (a / azimuthCount) * Math.PI * 2;
        const pts: THREE.Vector3[] = [];
        for (let i = 0; i <= 48; i++) {
          const lat = -Math.PI * 0.43 + (i / 48) * Math.PI * 0.86;
          const r = L * Math.cos(lat) * Math.cos(lat);
          if (r < radius * 0.94) continue;
          pts.push(new THREE.Vector3(
            r * Math.cos(lat) * Math.cos(phi),
            r * Math.sin(lat),
            r * Math.cos(lat) * Math.sin(phi),
          ));
        }
        if (pts.length > 4) {
          const curve = new THREE.CatmullRomCurve3(pts);
          list.push(new THREE.TubeGeometry(curve, 48, 0.014, 6, false));
        }
      }
    }
    return list;
  }, [radius]);

  return (
    <group>
      {tubes.map((geo, idx) => (
        <mesh key={idx} geometry={geo}>
          <meshBasicMaterial color="#18E0FF" transparent opacity={0.22 + 0.14 * pulse} />
        </mesh>
      ))}
    </group>
  );
};

const AuroraRing: React.FC<{ y: number; r: number; color: string; opacity: number }> = ({ y, r, color, opacity }) => {
  const geo = useMemo(() => new THREE.TorusGeometry(r, 0.055, 16, 96), [r]);
  return (
    <mesh position={[0, y, 0]} rotation={[Math.PI / 2, 0, 0]} geometry={geo}>
      <meshBasicMaterial color={color} transparent opacity={opacity} />
    </mesh>
  );
};

/** 1. Rotating 4K USGS Ganymede Orbital Terminator Push-In (12s = 288f) */
export const DC01_3D_GanymedeTerminator12s: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const tex = useGanymedeTexture();

  const camZ = interpolate(p, [0, 1], [6.4, 4.95]);
  const camX = interpolate(p, [0, 1], [-0.45, 0.35]);
  const rotY = interpolate(p, [0, 1], [-0.65, 0.15]);

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000' }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [camX, 0.18, camZ], fov: 36 }}>
        <color attach="background" args={['#000000']} />
        <StarfieldPoints />
        <ambientLight intensity={0.03} />
        <directionalLight position={[12, 3.5, 5.5]} intensity={3.1} color="#FFF7EC" />
        <directionalLight position={[-10, -2, -4]} intensity={0.14} color="#5888C8" />
        <mesh rotation={[0.08, rotY, 0.04]}>
          <sphereGeometry args={[2.0, 96, 96]} />
          <meshStandardMaterial map={tex} bumpMap={tex} bumpScale={0.035} roughness={0.88} metalness={0.02} />
        </mesh>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

/** 2. 3D Ganymede Embedded Magnetosphere & Dipole Field Lines (14s = 336f) */
export const DC01_3D_GanymedeMagnetosphere14s: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const tex = useGanymedeTexture();

  const camZ = interpolate(p, [0, 1], [8.8, 7.1]);
  const camY = interpolate(p, [0, 1], [1.35, 0.55]);
  const rotY = interpolate(p, [0, 1], [-0.3, 0.55]);
  const pulse = 0.5 + 0.5 * Math.sin(p * Math.PI * 5);
  const fieldFade = interpolate(p, [0.06, 0.24], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000' }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [-0.6, camY, camZ], fov: 38 }}>
        <color attach="background" args={['#000000']} />
        <StarfieldPoints />
        <ambientLight intensity={0.04} />
        <directionalLight position={[11, 4, 6]} intensity={2.9} color="#FFF8EE" />
        <group rotation={[0.12, rotY, -0.06]}>
          <mesh>
            <sphereGeometry args={[1.85, 96, 96]} />
            <meshStandardMaterial map={tex} bumpMap={tex} bumpScale={0.03} roughness={0.86} metalness={0.03} />
          </mesh>
          {fieldFade > 0.01 && (
            <group scale={1}>
              <DipoleFieldLines pulse={pulse * fieldFade} radius={1.85} />
              <AuroraRing y={1.48} r={1.12} color="#18E0FF" opacity={0.62 * fieldFade} />
              <AuroraRing y={-1.48} r={1.12} color="#18E0FF" opacity={0.62 * fieldFade} />
            </group>
          )}
        </group>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

/** 3. Close Polar Limb Glide Over Glowing UV Auroral Belts (12s = 288f) */
export const DC01_3D_GanymedeAuroraClose12s: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const tex = useGanymedeTexture();

  const rockDeg = 2.0 * Math.sin(p * Math.PI * 4);
  const rockRad = (rockDeg * Math.PI) / 180;
  const camX = interpolate(p, [0, 1], [-1.3, 0.2]);
  const camY = interpolate(p, [0, 1], [1.95, 1.55]);
  const camZ = interpolate(p, [0, 1], [5.2, 4.35]);
  const shimmer = 0.6 + 0.32 * Math.sin(p * Math.PI * 8);

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000' }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [camX, camY, camZ], fov: 36 }}>
        <color attach="background" args={['#000000']} />
        <StarfieldPoints />
        <ambientLight intensity={0.03} />
        <directionalLight position={[12, 1.5, 2.5]} intensity={3.0} color="#FFF7EC" />
        <group position={[0.45, -0.55, 0]} rotation={[0.18, p * 0.35, rockRad]}>
          <mesh>
            <sphereGeometry args={[2.15, 96, 96]} />
            <meshStandardMaterial map={tex} bumpMap={tex} bumpScale={0.04} roughness={0.86} metalness={0.02} />
          </mesh>
          <AuroraRing y={1.68} r={1.34} color="#34E8FF" opacity={0.78 * shimmer} />
          <AuroraRing y={1.74} r={1.24} color="#7A5CFF" opacity={0.48 * shimmer} />
          <AuroraRing y={-1.68} r={1.34} color="#34E8FF" opacity={0.55 * shimmer} />
        </group>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};

/** 4. ESA JUICE 2034 Permanent 500km Polar Orbit Arc Over Ganymede (12s = 288f) */
export const DC01_3D_JuiceGanymedeOrbit12s: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const p = frame / Math.max(1, durationInFrames - 1);
  const tex = useGanymedeTexture();

  const orbitGeo = useMemo(() => new THREE.TorusGeometry(2.65, 0.018, 12, 128), []);
  const angle = -Math.PI * 0.4 + p * Math.PI * 1.45;
  const probeX = 2.65 * Math.cos(angle);
  const probeY = 2.65 * Math.sin(angle);
  const camZ = interpolate(p, [0, 1], [7.2, 6.2]);

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000' }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [0.5, 0.65, camZ], fov: 36 }}>
        <color attach="background" args={['#000000']} />
        <StarfieldPoints />
        <ambientLight intensity={0.03} />
        <directionalLight position={[12, 3, 5]} intensity={3.1} color="#FFF8EE" />
        <mesh rotation={[0.05, p * 0.45, 0]}>
          <sphereGeometry args={[2.0, 96, 96]} />
          <meshStandardMaterial map={tex} bumpMap={tex} bumpScale={0.035} roughness={0.87} metalness={0.02} />
        </mesh>
        <group rotation={[0.18, 0.42, 0.1]}>
          <mesh geometry={orbitGeo}>
            <meshBasicMaterial color="#FFB800" transparent opacity={0.82} />
          </mesh>
          <mesh position={[probeX, probeY, 0]}>
            <sphereGeometry args={[0.085, 24, 24]} />
            <meshBasicMaterial color="#18E0FF" />
          </mesh>
        </group>
      </ThreeCanvas>
    </AbsoluteFill>
  );
};
