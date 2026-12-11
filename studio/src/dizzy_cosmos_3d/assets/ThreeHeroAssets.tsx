import React, { useMemo } from 'react';
import * as THREE from 'three';
import { ThreeCanvas } from '@remotion/three';
import { useThree } from '@react-three/fiber';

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
  // 1. INTERSTELLAR OBSIDIAN & SOLAR GOLD (Pure #000000 + Platinum Silver + Molten Gold)
  gold: {
    bgCss: 'radial-gradient(ellipse at 50% 44%, #090705 0%, #020202 62%, #000000 100%)',
    gridFlat: [0.36, 0.34, 0.32],
    gridWell: [0.96, 0.72, 0.30],
    ringColor: '#F2B84B',
    orbitColor: '#E8DFD1',
    atmoRgb: [0.95, 0.80, 0.52],
    satAccent: '#F2B84B',
    satPanelGrid: '#E2D8C8',
    satPanelBg: '#121110',
    satPanelEmissive: '#3D2B12',
  },
  // 2. EDITORIAL CHARCOAL, WARM IVORY & EMBER (Veritasium / A24 Documentary)
  editorial: {
    bgCss: 'radial-gradient(ellipse at 50% 44%, #100E0C 0%, #070606 64%, #030303 100%)',
    gridFlat: [0.40, 0.38, 0.34],
    gridWell: [0.90, 0.45, 0.32],
    ringColor: '#E59A3C',
    orbitColor: '#5EC2A6',
    atmoRgb: [0.92, 0.84, 0.68],
    satAccent: '#E59A3C',
    satPanelGrid: '#5EC2A6',
    satPanelBg: '#111412',
    satPanelEmissive: '#143028',
  },
  // 3. OBSIDIAN SILVER, CHAMPAGNE & AMETHYST (JWST Luxury Dark Mode)
  violet: {
    bgCss: 'radial-gradient(ellipse at 50% 44%, #0B0814 0%, #030206 64%, #000000 100%)',
    gridFlat: [0.38, 0.36, 0.44],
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

const SpaceStars3D: React.FC<{ count?: number; seed?: number }> = ({ count = 850, seed = 1337 }) => {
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
      const r = 18 + rng() * 32;
      const theta = rng() * Math.PI * 2;
      const phi = Math.acos(2 * rng() - 1);
      pos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
      pos[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta);
      pos[i * 3 + 2] = r * Math.cos(phi) - 6;
      const warm = rng();
      const b = 0.25 + rng() * 0.72;
      col[i * 3] = b * (warm > 0.4 ? 1.0 : 0.88);
      col[i * 3 + 1] = b * (warm > 0.4 ? 0.94 : 0.88);
      col[i * 3 + 2] = b * (warm > 0.4 ? 0.84 : 0.92);
    }
    return { positions: pos, colors: col };
  }, [count, seed]);

  return (
    <points>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" count={count} array={positions} itemSize={3} />
        <bufferAttribute attach="attributes-color" count={count} array={colors} itemSize={3} />
      </bufferGeometry>
      <pointsMaterial size={0.072} vertexColors transparent opacity={0.85} sizeAttenuation depthWrite={false} />
    </points>
  );
};

// ----------------------------------------------------------------------------
// ASSET 1: TRUE 3D SPACETIME GRAVITY WELL + NATURAL PHOTO-STYLE EARTH & MOON
// ----------------------------------------------------------------------------
const SpacetimeMetricWell: React.FC<{ rotY: number; theme: ThreeThemeCfg }> = ({ rotY, theme }) => {
  const { majorGeo, minorGeo } = useMemo(() => {
    const buildGrid = (step: number, majorOnly: boolean) => {
      const pts: number[] = [];
      const cols: number[] = [];
      const extent = 9.0;
      const samples = 200;
      const moonX = 3.55;
      const moonZ = 1.45;

      const evalPoint = (x: number, z: number) => {
        const r = Math.hypot(x, z);
        const rm = Math.hypot(x - moonX, z - moonZ);
        return -1.88 / Math.sqrt(r * r + 1.55) - 0.34 / Math.sqrt(rm * rm + 0.42);
      };

      const colorFor = (x: number, y: number, z: number, isAxis: boolean) => {
        const r = Math.hypot(x, z);
        const edgeFade = Math.max(0, 1 - Math.pow(r / (extent * 1.15), 2.3));
        const depth = Math.min(1, Math.abs(y) / 2.1);
        const boost = isAxis ? 0.22 : 0;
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

  const rings = useMemo(() => {
    const out: THREE.BufferGeometry[] = [];
    for (const rad of [1.1, 1.85, 2.8, 4.1]) {
      const pts: THREE.Vector3[] = [];
      const y = -1.88 / Math.sqrt(rad * rad + 1.55) + 0.02;
      for (let i = 0; i <= 128; i++) {
        const a = (i / 128) * Math.PI * 2;
        pts.push(new THREE.Vector3(Math.cos(a) * rad, y, Math.sin(a) * rad));
      }
      out.push(new THREE.BufferGeometry().setFromPoints(pts));
    }
    return out;
  }, []);

  return (
    <group rotation={[0, rotY, 0]} position={[0, -0.22, 0]}>
      <lineSegments geometry={minorGeo}>
        <lineBasicMaterial vertexColors transparent opacity={0.38} blending={THREE.AdditiveBlending} depthWrite={false} />
      </lineSegments>
      <lineSegments geometry={majorGeo}>
        <lineBasicMaterial vertexColors transparent opacity={0.86} blending={THREE.AdditiveBlending} depthWrite={false} />
      </lineSegments>
      {rings.map((g, idx) => (
        <line key={idx} geometry={g}>
          <lineBasicMaterial color={theme.ringColor} transparent opacity={0.34 - idx * 0.06} blending={THREE.AdditiveBlending} />
        </line>
      ))}
    </group>
  );
};

// Natural photographic obsidian-terrestrial planet (warm stone/earth/ivory-clouds/gold cities — ZERO neon blue!)
const NaturalEarth3D: React.FC<{ rotY: number; theme: ThreeThemeCfg }> = ({ rotY, theme }) => {
  const earthMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        uniforms: {
          uLightDir: { value: new THREE.Vector3(0.78, 0.42, 0.52).normalize() },
          uAtmo: { value: new THREE.Vector3(...theme.atmoRgb) },
        },
        vertexShader: `
          varying vec3 vNormal;
          varying vec3 vWorldPos;
          varying vec3 vLocalPos;
          void main() {
            vLocalPos = position;
            vNormal = normalize(normalMatrix * normal);
            vec4 wp = modelMatrix * vec4(position, 1.0);
            vWorldPos = wp.xyz;
            gl_Position = projectionMatrix * viewMatrix * wp;
          }
        `,
        fragmentShader: `
          uniform vec3 uLightDir;
          uniform vec3 uAtmo;
          varying vec3 vNormal;
          varying vec3 vWorldPos;
          varying vec3 vLocalPos;

          float hash(vec3 p) {
            p = fract(p * 0.3183099 + 0.1);
            p *= 17.0;
            return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
          }
          float noise(vec3 x) {
            vec3 i = floor(x), f = fract(x);
            f = f * f * (3.0 - 2.0 * f);
            return mix(
              mix(mix(hash(i+vec3(0,0,0)), hash(i+vec3(1,0,0)), f.x),
                  mix(hash(i+vec3(0,1,0)), hash(i+vec3(1,1,0)), f.x), f.y),
              mix(mix(hash(i+vec3(0,0,1)), hash(i+vec3(1,0,1)), f.x),
                  mix(hash(i+vec3(0,1,1)), hash(i+vec3(1,1,1)), f.x), f.y), f.z);
          }
          float fbm(vec3 p) {
            float v = 0.0, a = 0.5;
            for (int i = 0; i < 5; i++) { v += a * noise(p); p *= 2.04; a *= 0.5; }
            return v;
          }

          void main() {
            vec3 n = normalize(vNormal);
            vec3 viewDir = normalize(cameraPosition - vWorldPos);
            float ndl = dot(n, normalize(uLightDir));
            float diff = smoothstep(-0.18, 0.88, ndl);

            float h = fbm(normalize(vLocalPos) * 2.8 + vec3(1.2, 0.5, -0.7));
            float land = smoothstep(0.51, 0.545, h);
            float coast = smoothstep(0.498, 0.525, h) * (1.0 - smoothstep(0.53, 0.558, h));
            float clouds = smoothstep(0.56, 0.72, fbm(normalize(vLocalPos) * 4.4 + vec3(3.1, -1.4, 2.0)));

            // Obsidian Technical Observatory oceans + dark basalt continents + crisp golden coast & lat/lon grid
            vec3 lp = normalize(vLocalPos);
            vec3 oceanCol = vec3(0.028, 0.032, 0.042);
            vec3 landCol = vec3(0.12, 0.105, 0.088);
            vec3 base = mix(oceanCol, landCol, land);
            base += uAtmo * coast * 0.42;

            // Subtle precision 18-deg geodesic lat/lon lines on globe surface
            float lat = asin(clamp(lp.y, -1.0, 1.0));
            float lon = atan(lp.z, lp.x);
            float gLat = 1.0 - smoothstep(0.0, 0.022, abs( fract(lat / 0.314159 + 0.5) - 0.5 ));
            float gLon = 1.0 - smoothstep(0.0, 0.022, abs( fract(lon / 0.314159 + 0.5) - 0.5 ));
            float geoGrid = max(gLat, gLon) * 0.14;
            base += uAtmo * geoGrid;
            base = mix(base, vec3(0.94, 0.91, 0.86), clouds * 0.24);

            // Warm golden night-side city lights on dark hemisphere
            float nightMask = smoothstep(0.18, -0.22, ndl);
            float city = smoothstep(0.63, 0.73, fbm(lp * 16.0)) * land * nightMask;

            // Subtle warm solar Fresnel rim (zero neon cyan wall)
            float fresnel = pow(1.0 - max(0.0, dot(n, viewDir)), 3.6);
            vec3 atmo = uAtmo * fresnel * (0.34 + 0.88 * max(0.0, ndl + 0.22));

            vec3 col = base * (0.14 + 0.98 * diff) + vec3(1.0, 0.76, 0.32) * city * 1.35 + atmo;
            gl_FragColor = vec4(col, 1.0);
          }
        `,
      }),
    [theme]
  );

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
            float glow = pow(facing, 4.8) * smoothstep(0.0, 0.45, facing);
            gl_FragColor = vec4(uAtmo, glow * 0.65);
          }
        `,
      }),
    [theme]
  );

  return (
    <group position={[0, 0.15, 0]} rotation={[0.18, rotY, -0.32]}>
      <mesh material={earthMat}>
        <sphereGeometry args={[1.23, 64, 64]} />
      </mesh>
      <mesh material={haloMat}>
        <sphereGeometry args={[1.44, 48, 48]} />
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

  const moonMat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        uniforms: { uLightDir: { value: new THREE.Vector3(0.78, 0.42, 0.52).normalize() } },
        vertexShader: `
          varying vec3 vN; varying vec3 vP; varying vec3 vW;
          void main() { vP = position; vN = normalize(normalMatrix * normal); vec4 wp = modelMatrix * vec4(position, 1.0); vW = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp; }
        `,
        fragmentShader: `
          uniform vec3 uLightDir; varying vec3 vN; varying vec3 vP; varying vec3 vW;
          float hash(vec3 p){ p=fract(p*0.3183099+0.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
          float noise(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.0-2.0*f); return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
          void main() {
            vec3 lp = normalize(vP);
            float maria = noise(lp * 3.2) * 0.55 + noise(lp * 7.5) * 0.30 + noise(lp * 18.0) * 0.15;
            float craters = smoothstep(0.62, 0.74, noise(lp * 14.0));
            vec3 regolith = mix(vec3(0.32, 0.30, 0.27), vec3(0.76, 0.73, 0.68), smoothstep(0.32, 0.72, maria));
            regolith -= craters * 0.16;
            vec3 n = normalize(vN);
            float diff = smoothstep(-0.12, 0.88, dot(n, normalize(uLightDir)));
            float rim = pow(1.0 - max(0.0, dot(n, normalize(cameraPosition - vW))), 3.0);
            vec3 col = regolith * (0.10 + 0.96 * diff) + vec3(0.95, 0.78, 0.46) * rim * 0.32;
            gl_FragColor = vec4(col, 1.0);
          }
        `,
      }),
    []
  );

  return (
    <group rotation={[0, rotY, 0]}>
      <line geometry={orbitGeo}>
        <lineBasicMaterial color={orbitColor} transparent opacity={0.38} />
      </line>
      <mesh position={[3.55, -0.05, 1.45]} material={moonMat}>
        <sphereGeometry args={[0.28, 48, 48]} />
      </mesh>
    </group>
  );
};

const CinemaCameraRig: React.FC<{ frame: number }> = ({ frame }) => {
  const progress = Math.min(1, Math.max(0, frame / 340));
  const ease = progress * progress * (3 - 2 * progress);
  const camX = 0.85 - ease * 1.65;
  const camY = 3.85 - ease * 0.72;
  const camZ = 9.05 - ease * 1.55;
  return (
    <perspectiveCamera
      makeDefault={false}
      position={[camX, camY, camZ]}
    />
  );
};

export const HeroSpacetimeWell3D: React.FC<{ width: number; height: number; frame: number; themeId?: CinemaTheme }> = ({
  width,
  height,
  frame,
  themeId = 'gold',
}) => {
  const theme = THREE_THEMES[themeId];
  const rotY = 0.42 + frame * 0.0085;
  const p = Math.min(1, Math.max(0, frame / 340));
  const ease = p * p * (3 - 2 * p);
  const camPos: [number, number, number] = [0.75 - ease * 1.5, 3.72 - ease * 0.62, 8.95 - ease * 1.45];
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
        <ambientLight intensity={0.22} />
        <directionalLight position={[8, 6, 6]} intensity={2.3} color="#FFF6E5" />
        <pointLight position={[-5, 2, -4]} intensity={0.65} color={theme.ringColor} />
        <SpaceStars3D count={800} seed={20261} />
        <SpacetimeMetricWell rotY={rotY} theme={theme} />
        <NaturalEarth3D rotY={rotY * 1.4} theme={theme} />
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
// ASSET 2: TRUE 3D PRECISION GPS SATELLITE (OBSIDIAN + SOLAR GOLD — ZERO BLUE!)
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
        fragmentShader: `uniform vec3 uAtmo; varying vec3 vN; varying vec3 vV; void main() { float rim = pow(1.0 - max(0.0, dot(vN, vV)), 3.6); vec3 col = mix(vec3(0.025, 0.024, 0.026), uAtmo, rim); gl_FragColor = vec4(col, 1.0); }`,
      }),
    [theme]
  );

  return (
    <div style={{ width, height, background: theme.bgCss }}>
      <ThreeCanvas width={width} height={height} camera={{ position: [0, 0.3, 6.2], fov: 38 }}>
        <ambientLight intensity={0.35} />
        <directionalLight position={[6, 5, 5]} intensity={2.4} color="#FFF4D6" />
        <pointLight position={[-4, -2, 3]} intensity={0.85} color={theme.satAccent} />
        <SpaceStars3D count={750} seed={55421} />
        <line geometry={orbitArc}><lineBasicMaterial color={theme.orbitColor} transparent opacity={0.28} blending={THREE.AdditiveBlending} /></line>
        <group position={[0, 1.05, 0]} rotation={[0.28, -0.34 + frame * 0.002, -0.10]} scale={0.72}>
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
