import React, { useMemo } from 'react';
import * as THREE from 'three';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';
import { EARTH_LAND_RINGS } from './earthLandCoords';

export type CinemaTheme = 'gold' | 'editorial' | 'violet';

interface ThreeThemeCfg {
  bgCss: string;
  gridFlat: [number, number, number];
  gridWell: [number, number, number];
  ringColor: string;
  orbitColor: string;
  atmoRgb: [number, number, number];
  satAccent: string;
  satPanelGrid: string;
  satPanelBg: string;
  satPanelEmissive: string;
}

const THREE_THEMES: Record<CinemaTheme, ThreeThemeCfg> = {
  gold: {
    bgCss: '#000000',
    gridFlat: [0.34, 0.32, 0.30],
    gridWell: [0.96, 0.72, 0.30],
    ringColor: '#F2B84B',
    orbitColor: '#E8DFD1',
    atmoRgb: [0.95, 0.78, 0.46],
    satAccent: '#F2B84B',
    satPanelGrid: '#E2D8C8',
    satPanelBg: '#121110',
    satPanelEmissive: '#3D2B12',
  },
  editorial: {
    bgCss: '#030303',
    gridFlat: [0.38, 0.36, 0.32],
    gridWell: [0.90, 0.45, 0.32],
    ringColor: '#E59A3C',
    orbitColor: '#5EC2A6',
    atmoRgb: [0.92, 0.84, 0.68],
    satAccent: '#E59A3C',
    satPanelGrid: '#5EC2A6',
    satPanelBg: '#111412',
    satPanelEmissive: '#143028',
  },
  violet: {
    bgCss: '#000000',
    gridFlat: [0.36, 0.34, 0.42],
    gridWell: [0.76, 0.56, 0.98],
    ringColor: '#F0CE7E',
    orbitColor: '#C4B5FD',
    atmoRgb: [0.78, 0.66, 0.98],
    satAccent: '#F0CE7E',
    satPanelGrid: '#C4B5FD',
    satPanelBg: '#110E1A',
    satPanelEmissive: '#2B1B4A',
  },
};

// Real major metropolitan coordinates [lon, lat, weight] for subtle warm night-side lights
const REAL_CITY_HUBS: Array<[number, number, number]> = [
  [-74.0, 40.7, 1.0], [-87.6, 41.8, 0.85], [-118.2, 34.0, 0.95], [-122.4, 37.8, 0.8],
  [-95.4, 29.8, 0.75], [-80.2, 25.8, 0.7], [-99.1, 19.4, 0.85], [-46.6, -23.5, 0.9],
  [-58.4, -34.6, 0.75], [-0.1, 51.5, 1.0], [2.3, 48.9, 0.95], [13.4, 52.5, 0.85],
  [9.2, 45.5, 0.85], [-3.7, 40.4, 0.8], [37.6, 55.8, 0.85], [29.0, 41.0, 0.8],
  [31.2, 30.0, 0.95], [3.4, 6.5, 0.7], [28.0, -26.2, 0.7], [55.3, 25.2, 0.85],
  [72.9, 19.1, 0.95], [77.2, 28.6, 1.0], [103.8, 1.3, 0.8], [106.7, 10.8, 0.75],
  [114.2, 22.3, 0.95], [121.5, 31.2, 1.0], [116.4, 39.9, 0.95], [127.0, 37.6, 0.95],
  [139.7, 35.7, 1.0], [135.5, 34.7, 0.85], [151.2, -33.9, 0.75], [144.9, -37.8, 0.7],
];

function buildRealEarthTextures(): { dayMap: THREE.CanvasTexture; nightMap: THREE.CanvasTexture } {
  const w = 2048;
  const h = 1024;
  const lonToX = (lon: number) => ((lon + 180) / 360) * w;
  const latToY = (lat: number) => ((90 - lat) / 180) * h;

  const dayCanvas = document.createElement('canvas');
  dayCanvas.width = w;
  dayCanvas.height = h;
  const dctx = dayCanvas.getContext('2d')!;

  // Deep obsidian ocean
  dctx.fillStyle = '#07080A';
  dctx.fillRect(0, 0, w, h);

  // Subtle 15-degree latitude/longitude meridian hairlines
  dctx.strokeStyle = 'rgba(232, 223, 209, 0.08)';
  dctx.lineWidth = 1.2;
  for (let lon = -165; lon <= 180; lon += 15) {
    const x = lonToX(lon);
    dctx.beginPath(); dctx.moveTo(x, 0); dctx.lineTo(x, h); dctx.stroke();
  }
  for (let lat = -75; lat <= 75; lat += 15) {
    const y = latToY(lat);
    dctx.beginPath(); dctx.moveTo(0, y); dctx.lineTo(w, y); dctx.stroke();
  }

  // Real Natural Earth 110m continents: muted warm charcoal-basalt fill + razor-crisp hairline solar-gold coast
  dctx.fillStyle = '#1D1915';
  dctx.strokeStyle = 'rgba(242, 184, 75, 0.62)';
  dctx.lineWidth = 2.0;
  dctx.lineJoin = 'round';
  for (const ring of EARTH_LAND_RINGS) {
    if (ring.length < 3) continue;
    dctx.beginPath();
    for (let i = 0; i < ring.length; i++) {
      const x = lonToX(ring[i][0]);
      const y = latToY(ring[i][1]);
      if (i === 0) dctx.moveTo(x, y);
      else dctx.lineTo(x, y);
    }
    dctx.closePath();
    dctx.fill();
    dctx.stroke();
  }

  // Night city lights map anchored on real metropolitan coordinates
  const nightCanvas = document.createElement('canvas');
  nightCanvas.width = w;
  nightCanvas.height = h;
  const nctx = nightCanvas.getContext('2d')!;
  nctx.fillStyle = '#000000';
  nctx.fillRect(0, 0, w, h);

  for (const [lon, lat, wt] of REAL_CITY_HUBS) {
    const cx = lonToX(lon);
    const cy = latToY(lat);
    const r = 14 + wt * 14;
    const g = nctx.createRadialGradient(cx, cy, 0, cx, cy, r);
    g.addColorStop(0, `rgba(255, 226, 150, ${(0.85 * wt).toFixed(2)})`);
    g.addColorStop(0.35, `rgba(242, 184, 75, ${(0.42 * wt).toFixed(2)})`);
    g.addColorStop(1, 'rgba(0, 0, 0, 0)');
    nctx.fillStyle = g;
    nctx.beginPath(); nctx.arc(cx, cy, r, 0, Math.PI * 2); nctx.fill();
  }

  const dayMap = new THREE.CanvasTexture(dayCanvas);
  dayMap.colorSpace = THREE.SRGBColorSpace;
  dayMap.anisotropy = 8;
  dayMap.needsUpdate = true;

  const nightMap = new THREE.CanvasTexture(nightCanvas);
  nightMap.colorSpace = THREE.SRGBColorSpace;
  nightMap.anisotropy = 8;
  nightMap.needsUpdate = true;

  return { dayMap, nightMap };
}

const SpaceStars3D: React.FC<{ count?: number; seed?: number }> = ({ count = 420, seed = 1337 }) => {
  const { positions, colors } = useMemo(() => {
    let a = seed >>> 0;
    const rng = () => {
      a |= 0;
      a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
    const pos = new Float32Array(count * 3);
    const col = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      const r = 20 + rng() * 32;
      const theta = rng() * Math.PI * 2;
      const phi = Math.acos(2 * rng() - 1);
      pos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      pos[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
      pos[i * 3 + 2] = r * Math.cos(phi) - 6;
      const b = 0.16 + rng() * 0.45;
      col[i * 3] = b;
      col[i * 3 + 1] = b * 0.96;
      col[i * 3 + 2] = b * 0.90;
    }
    return { positions: pos, colors: col };
  }, [count, seed]);

  return (
    <points>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" count={count} array={positions} itemSize={3} />
        <bufferAttribute attach="attributes-color" count={count} array={colors} itemSize={3} />
      </bufferGeometry>
      <pointsMaterial size={0.055} vertexColors transparent opacity={0.68} sizeAttenuation depthWrite={false} />
    </points>
  );
};

// ----------------------------------------------------------------------------
// ASSET 1: TRUE 3D SPACETIME GRAVITY WELL + REAL NATURAL-EARTH GLOBE & MOON
// ----------------------------------------------------------------------------
const SpacetimeMetricWell: React.FC<{ rotY: number; theme: ThreeThemeCfg }> = ({ rotY, theme }) => {
  const { majorGeo, minorGeo } = useMemo(() => {
    const buildGrid = (step: number, majorOnly: boolean) => {
      const pts: number[] = [];
      const cols: number[] = [];
      const extent = 8.4;
      const samples = 180;
      const moonX = 3.55;
      const moonZ = 1.45;

      const evalPoint = (x: number, z: number) => {
        const r = Math.hypot(x, z);
        const rm = Math.hypot(x - moonX, z - moonZ);
        return -1.85 / Math.sqrt(r * r + 1.55) - 0.34 / Math.sqrt(rm * rm + 0.42);
      };

      const colorFor = (x: number, y: number, z: number, isAxis: boolean) => {
        const r = Math.hypot(x, z);
        const edgeFade = Math.max(0, 1 - Math.pow(r / (extent * 1.05), 2.5));
        const depth = Math.min(1, Math.abs(y) / 2.0);
        const boost = isAxis ? 0.16 : 0;
        const cr = (theme.gridFlat[0] * (1 - depth) + theme.gridWell[0] * depth + boost) * edgeFade;
        const cg = (theme.gridFlat[1] * (1 - depth) + theme.gridWell[1] * depth + boost) * edgeFade;
        const cb = (theme.gridFlat[2] * (1 - depth) + theme.gridWell[2] * depth + boost) * edgeFade;
        return [Math.min(1, cr), Math.min(1, cg), Math.min(1, cb)];
      };

      const lines: number[] = [];
      for (let v = -extent; v <= extent + 0.001; v += step) {
        const isMajor = Math.abs(Math.round(v) - v) < 0.02;
        if (majorOnly && !isMajor) continue;
        if (!majorOnly && isMajor) continue;
        lines.push(v);
      }

      for (const u of lines) {
        const isAxis = Math.abs(u) < 0.02;
        for (let s = 0; s < samples; s++) {
          const x0 = -extent + (s / samples) * (extent * 2);
          const x1 = -extent + ((s + 1) / samples) * (extent * 2);
          const y0 = evalPoint(x0, u);
          const y1 = evalPoint(x1, u);
          pts.push(x0, y0, u, x1, y1, u);
          cols.push(...colorFor(x0, y0, u, isAxis), ...colorFor(x1, y1, u, isAxis));
        }
        for (let s = 0; s < samples; s++) {
          const z0 = -extent + (s / samples) * (extent * 2);
          const z1 = -extent + ((s + 1) / samples) * (extent * 2);
          const y0 = evalPoint(u, z0);
          const y1 = evalPoint(u, z1);
          pts.push(u, y0, z0, u, y1, z1);
          cols.push(...colorFor(u, y0, z0, isAxis), ...colorFor(u, y1, z1, isAxis));
        }
      }

      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
      geo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
      return geo;
    };
    return { majorGeo: buildGrid(0.75, true), minorGeo: buildGrid(0.75, false) };
  }, [theme]);

  return (
    <group rotation={[0, rotY, 0]} position={[0, -0.22, 0]}>
      <lineSegments geometry={minorGeo}>
        <lineBasicMaterial vertexColors transparent opacity={0.22} blending={THREE.AdditiveBlending} depthWrite={false} />
      </lineSegments>
      <lineSegments geometry={majorGeo}>
        <lineBasicMaterial vertexColors transparent opacity={0.68} blending={THREE.AdditiveBlending} depthWrite={false} />
      </lineSegments>
    </group>
  );
};

// Real Natural Earth 110m Globe (0% procedural noise blobs)
const NaturalEarth3D: React.FC<{ rotY: number; theme: ThreeThemeCfg }> = ({ rotY, theme }) => {
  const earthMat = useMemo(() => {
    const { dayMap, nightMap } = buildRealEarthTextures();
    return new THREE.ShaderMaterial({
      uniforms: {
        uDayMap: { value: dayMap },
        uNightMap: { value: nightMap },
        uLightDir: { value: new THREE.Vector3(0.78, 0.36, 0.54).normalize() },
        uAtmo: { value: new THREE.Vector3(...theme.atmoRgb) },
      },
      vertexShader: `
        varying vec2 vUv;
        varying vec3 vNormal;
        varying vec3 vWorldPos;
        void main() {
          vUv = uv;
          vNormal = normalize(normalMatrix * normal);
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vWorldPos = wp.xyz;
          gl_Position = projectionMatrix * viewMatrix * wp;
        }
      `,
      fragmentShader: `
        uniform sampler2D uDayMap;
        uniform sampler2D uNightMap;
        uniform vec3 uLightDir;
        uniform vec3 uAtmo;
        varying vec2 vUv;
        varying vec3 vNormal;
        varying vec3 vWorldPos;

        void main() {
          vec3 n = normalize(vNormal);
          vec3 viewDir = normalize(cameraPosition - vWorldPos);
          float ndl = dot(n, normalize(uLightDir));
          float diff = smoothstep(-0.18, 0.85, ndl);
          float nightMask = smoothstep(0.16, -0.24, ndl);

          vec3 surf = texture2D(uDayMap, vUv).rgb;
          vec3 cities = texture2D(uNightMap, vUv).rgb;

          float fresnel = pow(1.0 - max(0.0, dot(n, viewDir)), 3.8);
          vec3 atmo = uAtmo * fresnel * (0.28 + 0.85 * max(0.0, ndl + 0.20));

          vec3 col = surf * (0.18 + 1.05 * diff) + cities * nightMask * 1.15 + atmo;
          gl_FragColor = vec4(col, 1.0);
        }
      `,
    });
  }, [theme]);

  const haloMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        uniforms: { uAtmo: { value: new THREE.Vector3(...theme.atmoRgb) } },
        transparent: true,
        blending: THREE.AdditiveBlending,
        side: THREE.BackSide,
        depthWrite: false,
        vertexShader: `
          varying vec3 vN; varying vec3 vV;
          void main() { vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.0); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }
        `,
        fragmentShader: `
          uniform vec3 uAtmo; varying vec3 vN; varying vec3 vV;
          void main() {
            float facing = clamp(dot(-vN, vV), 0.0, 1.0);
            float glow = pow(facing, 5.2) * smoothstep(0.0, 0.42, facing);
            gl_FragColor = vec4(uAtmo, glow * 0.52);
          }
        `,
      }),
    [theme]
  );

  // Rotate starting longitude so Americas/Atlantic/Europe face camera cleanly
  return (
    <group position={[0, 0.14, 0]} rotation={[0.16, rotY + 2.35, -0.22]}>
      <mesh material={earthMat}>
        <sphereGeometry args={[1.22, 64, 64]} />
      </mesh>
      <mesh material={haloMat}>
        <sphereGeometry args={[1.40, 48, 48]} />
      </mesh>
    </group>
  );
};

const MoonAndOrbit: React.FC<{ rotY: number; orbitColor: string }> = ({ rotY, orbitColor }) => {
  const orbitGeo = useMemo(() => {
    const pts: THREE.Vector3[] = [];
    const r = Math.hypot(3.55, 1.45);
    for (let i = 0; i <= 160; i++) {
      const a = (i / 160) * Math.PI * 2;
      pts.push(new THREE.Vector3(Math.cos(a) * r, -0.05, Math.sin(a) * r));
    }
    return new THREE.BufferGeometry().setFromPoints(pts);
  }, []);

  return (
    <group rotation={[0, rotY, 0]}>
      <line geometry={orbitGeo}>
        <lineBasicMaterial color={orbitColor} transparent opacity={0.28} />
      </line>
      <mesh position={[3.55, -0.05, 1.45]}>
        <sphereGeometry args={[0.25, 40, 40]} />
        <meshStandardMaterial color="#8E867B" roughness={0.88} metalness={0.08} />
      </mesh>
    </group>
  );
};

export const HeroSpacetimeWell3D: React.FC<{ width: number; height: number; frame: number; themeId?: CinemaTheme }> = ({
  width,
  height,
  frame,
  themeId = 'gold',
}) => {
  const theme = THREE_THEMES[themeId];
  const rotY = 0.25 + frame * 0.0065;
  const p = Math.min(1, Math.max(0, frame / 340));
  const ease = p * p * (3 - 2 * p);
  const camPos: [number, number, number] = [0.65 - ease * 1.3, 3.65 - ease * 0.55, 8.95 - ease * 1.35];
  return (
    <div style={{ width, height, background: theme.bgCss, position: 'relative' }}>
      <ThreeCanvas
        width={width}
        height={height}
        camera={{ position: camPos, fov: 35 }}
        onCreated={({ camera }) => {
          camera.lookAt(0, -0.22, 0);
        }}
      >
        <CameraLookAtUpdater camPos={camPos} />
        <ambientLight intensity={0.20} />
        <directionalLight position={[8, 6, 6]} intensity={2.2} color="#FFF6E5" />
        <pointLight position={[-5, 2, -4]} intensity={0.55} color={theme.ringColor} />
        <SpaceStars3D count={420} seed={20261} />
        <SpacetimeMetricWell rotY={rotY} theme={theme} />
        <NaturalEarth3D rotY={rotY * 1.25} theme={theme} />
        <MoonAndOrbit rotY={rotY} orbitColor={theme.orbitColor} />
      </ThreeCanvas>
    </div>
  );
};

const CameraLookAtUpdater: React.FC<{ camPos: [number, number, number] }> = ({ camPos }) => {
  const { camera } = useThree();
  camera.position.set(camPos[0], camPos[1], camPos[2]);
  camera.lookAt(0, -0.22, 0);
  camera.updateProjectionMatrix();
  return null;
};

// ----------------------------------------------------------------------------
// ASSET 2: TRUE 3D PRECISION GPS SATELLITE (OBSIDIAN + SOLAR GOLD)
// ----------------------------------------------------------------------------
export const HeroGpsSatellite3D: React.FC<{ width: number; height: number; frame: number; themeId?: CinemaTheme }> = ({
  width,
  height,
  frame,
  themeId = 'gold',
}) => {
  const theme = THREE_THEMES[themeId];
  const { wingGrid, busEdges, dishRings, orbitArc, signalArcs } = useMemo(() => {
    const pts: number[] = [];
    for (const side of [-1, 1]) {
      for (const seg of [0, 1]) {
        const x0 = side * (0.95 + seg * 1.48), x1 = side * (2.32 + seg * 1.48);
        const y0 = -0.52, y1 = 0.52;
        for (let i = 0; i <= 5; i++) { const x = x0 + ((x1 - x0) * i) / 5; pts.push(x, y0, 0.025, x, y1, 0.025); }
        for (let j = 0; j <= 4; j++) { const y = y0 + ((y1 - y0) * j) / 4; pts.push(x0, y, 0.025, x1, y, 0.025); }
      }
    }
    const wg = new THREE.BufferGeometry();
    wg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
    const be = new THREE.EdgesGeometry(new THREE.CylinderGeometry(0.62, 0.68, 0.95, 8));
    const drPts: THREE.Vector3[] = [];
    for (let i = 0; i <= 48; i++) { const a = (i / 48) * Math.PI * 2; drPts.push(new THREE.Vector3(Math.cos(a) * 0.42, 0, Math.sin(a) * 0.42)); }
    const oaPts: THREE.Vector3[] = [];
    for (let i = 0; i <= 96; i++) { const a = -0.55 + (i / 96) * 1.1; oaPts.push(new THREE.Vector3(Math.sin(a) * 10.2, Math.cos(a) * 10.2 - 9.25, -0.4)); }
    const sigs: THREE.BufferGeometry[] = [];
    for (let i = 1; i <= 6; i++) {
      const sPts: THREE.Vector3[] = [];
      const rad = 0.58 + i * 0.46;
      for (let s = 0; s <= 56; s++) { const a = -Math.PI * 0.68 + (s / 56) * Math.PI * 0.36; sPts.push(new THREE.Vector3(Math.cos(a) * rad, -0.55 + Math.sin(a) * rad, 0)); }
      sigs.push(new THREE.BufferGeometry().setFromPoints(sPts));
    }
    return { wingGrid: wg, busEdges: be, dishRings: new THREE.BufferGeometry().setFromPoints(drPts), orbitArc: new THREE.BufferGeometry().setFromPoints(oaPts), signalArcs: sigs };
  }, []);

  const earthLimbMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        uniforms: { uAtmo: { value: new THREE.Vector3(...theme.atmoRgb) } },
        transparent: true,
        vertexShader: `varying vec3 vN; varying vec3 vV; void main() { vN = normalize(normalMatrix * normal); vec4 mv = modelViewMatrix * vec4(position, 1.0); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`,
        fragmentShader: `uniform vec3 uAtmo; varying vec3 vN; varying vec3 vV; void main() { float rim = pow(1.0 - max(0.0, dot(vN, vV)), 3.6); vec3 col = mix(vec3(0.02, 0.02, 0.02), uAtmo, rim); gl_FragColor = vec4(col, 1.0); }`,
      }),
    [theme]
  );

  return (
    <div style={{ width, height, background: theme.bgCss }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [0, 0.3, 6.2], fov: 38 }}>
        <ambientLight intensity={0.35} />
        <directionalLight position={[6, 5, 5]} intensity={2.4} color="#FFF4D6" />
        <pointLight position={[-4, -2, 3]} intensity={0.85} color={theme.satAccent} />
        <SpaceStars3D count={400} seed={55421} />
        <line geometry={orbitArc}><lineBasicMaterial color={theme.orbitColor} transparent opacity={0.28} blending={THREE.AdditiveBlending} /></line>
        <group position={[0, 0.72, 0]} rotation={[0.28, -0.34 + frame * 0.002, -0.10]} scale={0.72}>
          <mesh><cylinderGeometry args={[0.61, 0.67, 0.94, 8]} /><meshStandardMaterial color="#181614" metalness={0.85} roughness={0.26} emissive="#2B1E0E" emissiveIntensity={0.35} /></mesh>
          <lineSegments geometry={busEdges}><lineBasicMaterial color={theme.satAccent} transparent opacity={0.95} /></lineSegments>
          {[0.50, -0.50].map((cy, idx) => (<mesh key={idx} position={[0, cy, 0]}><cylinderGeometry args={[0.48, 0.54, 0.10, 8]} /><meshStandardMaterial color="#2A2826" metalness={0.9} roughness={0.22} /></mesh>))}
          <group position={[0, 0.64, 0]}>
            <line geometry={dishRings}><lineBasicMaterial color={theme.orbitColor} transparent opacity={0.85} /></line>
            <mesh position={[0, 0.14, 0]}><sphereGeometry args={[0.055, 16, 16]} /><meshBasicMaterial color={theme.satAccent} /></mesh>
          </group>
          <mesh rotation={[0, 0, Math.PI / 2]}><cylinderGeometry args={[0.025, 0.025, 7.6, 12]} /><meshStandardMaterial color="#A8A29E" metalness={0.9} roughness={0.2} /></mesh>
          {[-1, 1].map((side) => [0, 1].map((seg) => (<mesh key={`${side}-${seg}`} position={[side * (1.635 + seg * 1.48), 0, 0]}><boxGeometry args={[1.37, 1.04, 0.028]} /><meshStandardMaterial color={theme.satPanelBg} metalness={0.78} roughness={0.22} emissive={theme.satPanelEmissive} emissiveIntensity={0.35} /></mesh>)))}
          <lineSegments geometry={wingGrid}><lineBasicMaterial color={theme.satPanelGrid} transparent opacity={0.72} blending={THREE.AdditiveBlending} /></lineSegments>
          <group position={[0, -0.68, 0]}>{[-0.20, -0.07, 0.07, 0.20].map((ax, i) => (<mesh key={i} position={[ax, -0.14, 0]}><cylinderGeometry args={[0.018, 0.018, 0.28, 12]} /><meshBasicMaterial color={theme.satAccent} /></mesh>))}</group>
          {signalArcs.map((g, idx) => (<line key={idx} geometry={g}><lineBasicMaterial color={idx % 2 === 0 ? theme.satAccent : theme.orbitColor} transparent opacity={0.72 - idx * 0.10} blending={THREE.AdditiveBlending} /></line>))}
        </group>
        <mesh position={[0, -9.35, -1.2]} material={earthLimbMat}><sphereGeometry args={[8.1, 96, 64]} /></mesh>
      </ThreeCanvas>
    </div>
  );
};
