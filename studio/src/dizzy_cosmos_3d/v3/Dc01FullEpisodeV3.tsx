import React, { useEffect, useMemo, useRef, useState } from 'react';
import { continueRender, delayRender, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import {
  BeatSpec,
  renderAltitudeTimeWaves,
  renderEquationDeconstructor,
  renderGeodesicLoupeDrift,
  renderHeroGravityWarp,
  renderIconMindmapConstellation,
  renderSciencePaperProof,
  renderStreamingMessengerRiver,
} from './v3ArchetypesA';
import {
  renderDualCurvePotentialGraph,
  renderHorizontalScaleLineup,
  renderKineticBreatherPunch,
  renderSpeedometerArcGauge,
  renderVolumetricOrbitalCloud,
  renderWireframeLabCutaway,
} from './v3ArchetypesB';
import { drawStarfield, easeOutCubic, generateStarfield, StarPoint, win } from './v3Core';
import { preloadMoatAssets } from './nasaPlanets';
import { DC01_TIMELINE_V3 } from './dc01TimelineV3';

function dispatchBeat(
  ctx: CanvasRenderingContext2D,
  beat: BeatSpec,
  tSec: number,
  alphaScale: number,
  stars: StarPoint[]
): void {
  if (alphaScale <= 0.01) return;
  const lt = Math.max(0, tSec - beat.startSec);
  const dur = Math.max(0.5, beat.endSec - beat.startSec);
  // Continuous subtle documentary lens push (1.00 -> 1.048, matching Space Race camera life & eliminating static holds!)
  const camP = Math.min(1, lt / dur);
  const camScale =
    beat.archetype === 'science_paper_proof'
      ? 1.0 + 0.028 * camP
      : beat.archetype === 'wireframe_lab_cutaway' && beat.params.mode === 'apollo_moon_drop'
        ? 1.0
        : 1.0 + 0.046 * camP;
  const camPanX =
    beat.archetype === 'wireframe_lab_cutaway' && beat.params.mode === 'apollo_moon_drop'
      ? 0
      : Math.sin(tSec * 0.25 + beat.startSec) * 6.0;
  ctx.save();
  ctx.globalAlpha = alphaScale;
  if (camScale !== 1.0 || camPanX !== 0) {
    ctx.translate(960 + camPanX, 540);
    ctx.scale(camScale, camScale);
    ctx.translate(-960, -540);
  }
  switch (beat.archetype) {
    case 'hero_gravity_warp':
      renderHeroGravityWarp(ctx, beat, lt, dur, tSec);
      break;
    case 'altitude_time_waves':
      renderAltitudeTimeWaves(ctx, beat, lt, dur, tSec);
      break;
    case 'geodesic_loupe_drift':
      renderGeodesicLoupeDrift(ctx, beat, lt, dur, tSec);
      break;
    case 'icon_mindmap_constellation':
      renderIconMindmapConstellation(ctx, beat, lt, dur, tSec, stars);
      break;
    case 'equation_deconstructor':
      renderEquationDeconstructor(ctx, beat, lt, dur, tSec, stars);
      break;
    case 'streaming_messenger_river':
      renderStreamingMessengerRiver(ctx, beat, lt, dur, tSec);
      break;
    case 'wireframe_lab_cutaway':
      renderWireframeLabCutaway(ctx, beat, lt, dur, tSec, stars);
      break;
    case 'speedometer_arc_gauge':
      renderSpeedometerArcGauge(ctx, beat, lt, dur, tSec, stars);
      break;
    case 'dual_curve_potential_graph':
      renderDualCurvePotentialGraph(ctx, beat, lt, dur, tSec, stars);
      break;
    case 'horizontal_scale_lineup':
      renderHorizontalScaleLineup(ctx, beat, lt, dur, tSec, stars);
      break;
    case 'volumetric_orbital_cloud':
      renderVolumetricOrbitalCloud(ctx, beat, lt, dur, tSec);
      break;
    case 'kinetic_breather_punch':
      renderKineticBreatherPunch(ctx, beat, lt, dur, tSec);
      break;
    case 'science_paper_proof':
      renderSciencePaperProof(ctx, beat, lt, dur, tSec, stars);
      break;
  }
  ctx.restore();
}

export const Dc01FullEpisodeV3: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [assetsReady, setAssetsReady] = useState(false);

  useEffect(() => {
    const handle = delayRender('Loading fonts and NASA 3D Moat textures for Dc01FullEpisodeV3');
    Promise.all([
      document.fonts.load('400 24px "Inter"'),
      document.fonts.load('500 42px "Inter"'),
      document.fonts.load('600 72px "Inter"'),
      document.fonts.ready,
      preloadMoatAssets(['earth', 'moon', 'sun']),
    ])
      .catch(() => undefined)
      .finally(() => {
        setAssetsReady(true);
        continueRender(handle);
      });
  }, []);

  const stars = useMemo(() => generateStarfield(185, 73109), []);

  useEffect(() => {
    if (!assetsReady) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const tSec = frame / fps;
    drawStarfield(ctx, stars, tSec);

    const fadeSec = 0.24;
    for (let i = 0; i < DC01_TIMELINE_V3.length; i++) {
      const b = DC01_TIMELINE_V3[i];
      if (tSec < b.startSec - fadeSec || tSec > b.endSec + fadeSec) continue;
      let a = 1.0;
      if (i > 0 && tSec < b.startSec + fadeSec) {
        a = Math.min(a, easeOutCubic(win(tSec, b.startSec - fadeSec * 0.5, fadeSec * 1.5)));
      }
      if (i < DC01_TIMELINE_V3.length - 1 && tSec > b.endSec - fadeSec) {
        a = Math.min(a, 1 - easeOutCubic(win(tSec, b.endSec - fadeSec, fadeSec * 1.5)));
      }
      if (a > 0.01) {
        dispatchBeat(ctx, b, tSec, a, stars);
      }
    }
  }, [assetsReady, fps, frame, height, stars, width]);

  const apolloStartFrame = Math.round(177.8 * fps);
  const apolloDurFrames = Math.round((187.64 - 177.8) * fps);
  const tSecNow = frame / fps;
  const apolloFade =
    tSecNow < 177.8 || tSecNow > 187.64
      ? 0
      : Math.min(
          1,
          Math.min(
            easeOutCubic(win(tSecNow, 177.8, 0.32)),
            1 - easeOutCubic(win(tSecNow, 187.34, 0.3))
          )
        );

  return (
    <div style={{ width, height, backgroundColor: '#000000', position: 'relative' }}>
      <canvas ref={canvasRef} width={width} height={height} style={{ display: 'block' }} />
      <Sequence from={apolloStartFrame} durationInFrames={apolloDurFrames}>
        <div
          style={{
            position: 'absolute',
            left: 138,
            top: 207,
            width: 836,
            height: 576,
            overflow: 'hidden',
            opacity: apolloFade,
            border: '2px solid rgba(225, 238, 255, 0.5)',
            boxSizing: 'border-box',
          }}
        >
          <OffthreadVideo
            src={staticFile('assets/dc01_moat/apollo15_hammer_feather_nasa.mp4')}
            muted
            startFrom={Math.round(24.0 * fps)}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transform: 'scale(1.10)',
            }}
          />
        </div>
      </Sequence>
    </div>
  );
};

// ============================================================================
// SHARED ENGINE 1 MOAT SHOWCASE: 12 FULL-EPISODE STILLS ACROSS ALL 3 LAYERS
// Layer 1: Photoreal 3D NASA Planets | Layer 2: Deep-Navy Editorial Charts
// Layer 3: Real NASA Public-Domain Archive + Published Science Journal Proof
// ============================================================================
export const SHOWCASE_12_TIMESTAMPS: { label: string; tSec: number; archetype: string }[] = [
  { label: '01 | 0:05 Geodesic Loupe + 3D NASA Earth', tSec: 5.5, archetype: 'geodesic_loupe_drift' },
  { label: '02 | 0:15 Wireframe Elevator (Hook)', tSec: 15.2, archetype: 'wireframe_lab_cutaway' },
  { label: '03 | 0:26 Altitude Time Waves (33 cm)', tSec: 26.8, archetype: 'altitude_time_waves' },
  { label: '04 | 0:38 Navy 7-Level Lineup (LIGO Arms)', tSec: 38.0, archetype: 'horizontal_scale_lineup' },
  { label: '05 | 1:02 Navy Equation (1687 Principia)', tSec: 62.5, archetype: 'equation_deconstructor' },
  { label: '06 | 1:12 Navy Inverse-Square + 3D Earth', tSec: 72.5, archetype: 'dual_curve_potential_graph' },
  { label: '07 | 1:32 Navy Mind-Map + 3D NASA Moon', tSec: 93.2, archetype: 'icon_mindmap_constellation' },
  { label: '08 | 3:03 Real NASA Apollo 15 Archive (1971)', tSec: 183.6, archetype: 'wireframe_lab_cutaway' },
  { label: '09 | 7:25 Hero Spacetime Warp + 3D Earth', tSec: 445.1, archetype: 'hero_gravity_warp' },
  { label: '10 | 7:50 Navy Speedometer (99% Bent Time)', tSec: 470.2, archetype: 'speedometer_arc_gauge' },
  { label: '11 | 8:38 Real Science Paper Proof (NIST 2010)', tSec: 518.5, archetype: 'science_paper_proof' },
  { label: '12 | 10:34 Binary Black Holes Cloud (2015)', tSec: 634.0, archetype: 'volumetric_orbital_cloud' },
];

export const Dc01V3StillShowcase: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [assetsReady, setAssetsReady] = useState(false);

  useEffect(() => {
    const handle = delayRender('Loading fonts and NASA 3D Moat textures for Dc01V3StillShowcase');
    Promise.all([
      document.fonts.load('400 24px "Inter"'),
      document.fonts.load('500 42px "Inter"'),
      document.fonts.load('600 72px "Inter"'),
      document.fonts.ready,
      preloadMoatAssets(['earth', 'moon', 'sun']),
    ])
      .catch(() => undefined)
      .finally(() => {
        setAssetsReady(true);
        continueRender(handle);
      });
  }, []);

  const stars = useMemo(() => generateStarfield(185, 73109), []);

  useEffect(() => {
    if (!assetsReady) return;
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    const item = SHOWCASE_12_TIMESTAMPS[Math.min(SHOWCASE_12_TIMESTAMPS.length - 1, Math.max(0, frame))];
    const tSec = item.tSec;
    drawStarfield(ctx, stars, tSec);

    const beat = DC01_TIMELINE_V3.find((b) => tSec >= b.startSec && tSec < b.endSec) || DC01_TIMELINE_V3[0];
    dispatchBeat(ctx, beat, tSec, 1.0, stars);
  }, [assetsReady, frame, height, stars, width]);

  return (
    <div style={{ width, height, backgroundColor: '#000000', position: 'relative' }}>
      <canvas ref={canvasRef} width={width} height={height} style={{ display: 'block' }} />
    </div>
  );
};
