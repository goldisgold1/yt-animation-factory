import React, { useEffect, useMemo, useRef } from 'react';
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig } from 'remotion';
import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import { clamp01 } from '../primitives';
import { HeroGpsSatellite3D, HeroSpacetimeWell3D } from '../assets/ThreeHeroAssets';
import { GapCurvedSphereGeodesic } from '../assets/Dc01GapAssets';
import { EpisodeTimeline, TimelineScene } from './episodeTypes';
import { sceneAlphaEnvelope } from './cinemaPrimitives';
import { renderSceneCanvas2D } from './sceneTemplates';

// ============================================================================
// UNIVERSAL REUSABLE EPISODE SCENE COMPILER (DIZZY COSMOS LEGO ENGINE v1.0)
// Compiles ANY EpisodeTimeline data file into 1920x1080 @ 30fps pure-code
// Three.js r187 WebGL + Canvas 2D cinema. Zero per-episode boilerplate!
// ============================================================================

function findActiveScene(scenes: TimelineScene[], t: number): TimelineScene {
  for (let i = 0; i < scenes.length; i++) {
    const s = scenes[i];
    if (t >= s.startSec && t < s.endSec) return s;
  }
  return scenes[scenes.length - 1];
}

export const EpisodeTimelineVideo: React.FC<{ timeline: EpisodeTimeline }> = ({ timeline }) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const t = frame / fps;

  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const handleRef = useRef<number | null>(null);
  if (handleRef.current === null && typeof document !== 'undefined') {
    handleRef.current = delayRender(`Fonts ${timeline.episodeCode}`);
  }

  const activeScene = useMemo(() => findActiveScene(timeline.scenes, t), [timeline.scenes, t]);
  const localT = Math.max(0, t - activeScene.startSec);
  const localFrame = Math.max(0, Math.round(localT * fps));
  const dur = Math.max(0.5, activeScene.endSec - activeScene.startSec);
  const envAlpha = sceneAlphaEnvelope(localT, dur, 0.36, 0.36);

  const is3DBacked =
    activeScene.kind === 'spacetime_earth_3d' ||
    activeScene.kind === 'curved_geodesic_3d' ||
    activeScene.kind === 'gps_satellite_3d';

  useEffect(() => {
    let alive = true;
    const draw = async () => {
      if (typeof document !== 'undefined' && document.fonts) {
        await Promise.all([
          document.fonts.load('400 32px Inter'),
          document.fonts.load('500 40px Inter'),
          document.fonts.load('600 54px Inter'),
          document.fonts.load('700 68px Inter'),
        ]);
      }
      if (!alive) return;
      const canvas = canvasRef.current;
      if (!canvas) return;
      const ctx = canvas.getContext('2d');
      if (!ctx) return;
      renderSceneCanvas2D(ctx, activeScene, localT, t, is3DBacked);
      if (handleRef.current !== null) {
        continueRender(handleRef.current);
        handleRef.current = null;
      }
    };
    draw();
    return () => { alive = false; };
  }, [activeScene, localT, t, is3DBacked, width, height]);

  return (
    <AbsoluteFill style={{ backgroundColor: '#000000' }}>
      {activeScene.kind === 'spacetime_earth_3d' && (
        <AbsoluteFill style={{ opacity: envAlpha }}>
          <HeroSpacetimeWell3D width={width} height={height} frame={localFrame} themeId="gold" />
        </AbsoluteFill>
      )}
      {activeScene.kind === 'curved_geodesic_3d' && (
        <AbsoluteFill style={{ opacity: envAlpha }}>
          <GapCurvedSphereGeodesic
            width={width}
            height={height}
            progress={clamp01(0.12 + (localT / Math.max(4, dur * 0.72)) * 0.88)}
            hideLabels
            animFrame={localFrame}
          />
        </AbsoluteFill>
      )}
      {activeScene.kind === 'gps_satellite_3d' && (
        <AbsoluteFill style={{ opacity: envAlpha }}>
          <HeroGpsSatellite3D width={width} height={height} frame={localFrame} themeId="gold" />
        </AbsoluteFill>
      )}
      <AbsoluteFill>
        <canvas ref={canvasRef} width={width} height={height} style={{ width, height, display: 'block' }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
