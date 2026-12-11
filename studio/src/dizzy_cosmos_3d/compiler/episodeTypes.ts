// ============================================================================
// REUSABLE DECLARATIVE SCENE COMPILER TYPES (DIZZY COSMOS LEGO ENGINE v1.0)
// Any future episode (DC-01, DC-02, DC-03...) compiles purely from an
// EpisodeTimeline data spec using these reusable Obsidian & Solar Gold scenes.
// ============================================================================

export type SceneTemplateKind =
  | 'mug_drop_hook'
  | 'perspective_elevator'
  | 'twin_clocks'
  | 'spacetime_earth_3d'
  | 'chapter_title'
  | 'orbit_inverse_square'
  | 'sun_vanish_race'
  | 'apollo15_vacuum'
  | 'curved_geodesic_3d'
  | 'rubber_sheet_shatter'
  | 'harvard_tower_gamma'
  | 'gps_satellite_3d'
  | 'ligo_gravitational_waves'
  | 'quantum_planck_graviton';

export interface BeatCallout {
  /** Seconds relative to scene start */
  atSec: number;
  /** Duration to reveal words */
  revealSec?: number;
  /** Optional seconds relative to scene start when callout fades out */
  outSec?: number;
  text: string;
  subtext?: string;
  /** Semantic placement anchor */
  zone: 'top' | 'bottom' | 'center' | 'right' | 'left';
  accent?: 'ivory' | 'gold' | 'ember' | 'mint' | 'violet' | 'muted';
  sizePx?: number;
  /** Optional strike-through reveal time (relative to scene start) */
  strikeAtSec?: number;
}

export interface TimelineScene {
  id: string;
  kind: SceneTemplateKind;
  /** Exact start time in seconds on the mastered audio clock */
  startSec: number;
  /** Exact end time in seconds on the mastered audio clock */
  endSec: number;
  /** Template-specific configuration */
  params?: Record<string, string | number | boolean>;
  /** Voice-synced kinetic callouts */
  callouts?: BeatCallout[];
}

export interface EpisodeTimeline {
  episodeCode: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  totalDurationSec: number;
  totalFrames: number;
  scenes: TimelineScene[];
}
