/**
 * Test composition for KuiperBelt3D: back half, then the sun (optional MT2D glow plus a white disc), then front half,
 * all over black, so a still can be put side by side with the reference frame ref_f4s.png.
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { KuiperBelt3D } from './KuiperBelt3D';

const SUN = { x: 583, y: 752, r: 138 };

export const KuiperBelt3DTest: React.FC<{ panX?: number; glow?: boolean }> = ({ panX = 0, glow = true }) => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    <KuiperBelt3D half="back" panX={panX} />
    <AbsoluteFill>
      <svg width={1920} height={1080} viewBox="0 0 1920 1080">
        <defs>
          {/* same stops as the sun glow in MT2D_PlutoKuiper.tsx */}
          <radialGradient id="beltTestGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="#FFF6B0" stopOpacity={1} />
            <stop offset="24%" stopColor="#F2D800" stopOpacity={0.98} />
            <stop offset="40%" stopColor="#D2B900" stopOpacity={0.7} />
            <stop offset="60%" stopColor="#7F5D0A" stopOpacity={0.32} />
            <stop offset="80%" stopColor="#1E1600" stopOpacity={0.1} />
            <stop offset="100%" stopColor="#000" stopOpacity={0} />
          </radialGradient>
        </defs>
        <g transform={`translate(${panX}, 0)`}>
          {glow && <ellipse cx={SUN.x} cy={730} rx={560} ry={600} fill="url(#beltTestGlow)" />}
          <circle cx={SUN.x} cy={SUN.y} r={SUN.r} fill="#F5F9FB" />
        </g>
      </svg>
    </AbsoluteFill>
    <KuiperBelt3D half="front" panX={panX} />
  </AbsoluteFill>
);
