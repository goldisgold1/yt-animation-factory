/**
 * DC-Episode: a whole episode from a shot list (props { shots, cues, durationS }), no new code per episode.
 * Each shot runs from its `start` to the next shot's start (hard cut) or dissolves in over `dissolveIn` seconds.
 * Layers, bottom to top: the current shot (and the one it dissolves from), the film grain, then archival clips
 * (real footage keeps its own grain; this also matches the pilot, where the MESSENGER clip sits above the grain).
 * Proof: DC-Episode with studio/props/dc02_pilot.shots.json renders the same stills as DC02-Pilot.
 * Deterministic: frame clock and seeded random only.
 */
import React, { useMemo } from 'react';
import { AbsoluteFill, CalculateMetadataFunction, Sequence, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { GlobeShot } from './GlobeShot';
import { ClipShot, StillShot } from './MediaShots';
import { OrbitsShot } from './OrbitsShot';
import { ScaleShot } from './ScaleShot';
import { BlackShot, MapShot, ScenarioImpactShot, ScenarioMigrateShot, SectionsShot } from './DiagramShots';
import { FieldLinesShot } from './FieldLinesShot';
import { ChartShot } from './ChartShot';
import { DayYearShot, SpinOrbitShot, SunPathShot } from './SpinShots';
import { ExoplanetCutawayShot, InstrumentCardsShot, RadarWobbleShot } from './ProbeShots';
import { clamp, makeCtx, resolveTime, type Cues, type ShotCtx } from './time';
import type { EpisodeProps, ShotSpec } from './types';
import { Grain, useFonts } from './ui';

export const EPISODE_FPS = 24;

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const SHOT_TYPES: Record<ShotSpec['type'], React.FC<{ spec: any; ctx: ShotCtx }>> = {
  globe: GlobeShot,
  still: StillShot,
  clip: ClipShot,
  orbits: OrbitsShot,
  scale: ScaleShot,
  map: MapShot,
  sections: SectionsShot,
  scenarioImpact: ScenarioImpactShot,
  scenarioMigrate: ScenarioMigrateShot,
  fieldLines: FieldLinesShot,
  chart: ChartShot,
  black: BlackShot,
  spinOrbit: SpinOrbitShot,
  dayYear: DayYearShot,
  sunPath: SunPathShot,
  radarWobble: RadarWobbleShot,
  exoplanetCutaway: ExoplanetCutawayShot,
  instrumentCards: InstrumentCardsShot,
};

export type TimedShot = { spec: ShotSpec; idx: number; start: number; cutOut: number; end: number; dissolve: number; uid: string };

/** Absolute start, cut-out and last-visible time of every shot. */
export const buildTimeline = (shots: ShotSpec[], cues: Cues, durationS: number): TimedShot[] => {
  const starts = shots.map((s) => resolveTime(s.start, cues));
  return shots.map((s, i) => {
    const last = i + 1 >= shots.length;
    const cutOut = last ? durationS : starts[i + 1];
    const end = last ? durationS : cutOut + (shots[i + 1].dissolveIn ?? 0);
    const uid = `s${i}${(s.id ?? '').replace(/[^A-Za-z0-9]/g, '')}`;
    return { spec: s, idx: i, start: starts[i], cutOut, end, dissolve: s.dissolveIn ?? 0, uid };
  });
};

const TIME_KEYS = new Set([
  'start', 'at', 'outAt', 't0', 't1', 'since', 'until', 'drawAt', 'dotAt', 'hit', 'blast', 'knock', 'settle', 'sparkleAt', 'highlightAt',
  'headingAt', 'subheadingAt', 'beamAt',
]);

/** Every problem in a shot list, in plain words (unknown types, unknown cues, bad times, shots out of order). */
export const checkEpisode = (p: EpisodeProps): string[] => {
  const errs: string[] = [];
  if (!p || !Array.isArray(p.shots) || !p.shots.length) return ['props need a non-empty "shots" list'];
  if (!p.cues || typeof p.cues !== 'object') errs.push('props need a "cues" object (name: [start, end])');
  if (!(p.durationS > 0)) errs.push('props need "durationS" > 0');
  let tl: TimedShot[] = [];
  try {
    tl = buildTimeline(p.shots, p.cues ?? {}, p.durationS);
  } catch (e) {
    return [...errs, `shot start: ${(e as Error).message}`];
  }
  tl.forEach((s, i) => {
    const name = `shot ${i} (${s.spec.id ?? s.spec.type})`;
    if (!SHOT_TYPES[s.spec.type]) errs.push(`${name}: unknown type "${s.spec.type}"; known: ${Object.keys(SHOT_TYPES).join(', ')}`);
    if (i && !(s.start > tl[i - 1].start)) errs.push(`${name}: starts at ${s.start}, not after the shot before (${tl[i - 1].start})`);
    if (s.start >= p.durationS) errs.push(`${name}: starts at ${s.start}, after the end (${p.durationS})`);
    const walk = (v: unknown, key: string) => {
      if (Array.isArray(v)) {
        if (key === 'keys') v.forEach((k) => Array.isArray(k) && walk(k[0], 'at'));
        else v.forEach((x) => walk(x, TIME_KEYS.has(key) ? key : '')); // a list of times (sparkleAt, tugs.at) is checked too
      } else if (v && typeof v === 'object') {
        Object.entries(v as Record<string, unknown>).forEach(([k, x]) => walk(x, k));
      } else if (TIME_KEYS.has(key) && (typeof v === 'string' || typeof v === 'number')) {
        try {
          resolveTime(v, p.cues ?? {}, s);
        } catch (e) {
          errs.push(`${name}: ${key}: ${(e as Error).message}`);
        }
      }
    };
    walk(s.spec, '');
  });
  return errs;
};

export const dcEpisodeMetadata: CalculateMetadataFunction<EpisodeProps> = ({ props }) => {
  const errs = checkEpisode(props);
  if (errs.length) throw new Error(`DC-Episode shot list has ${errs.length} problem(s):\n- ${errs.join('\n- ')}`);
  return { durationInFrames: Math.max(1, Math.ceil(props.durationS * EPISODE_FPS)), fps: EPISODE_FPS };
};

export const DC_EPISODE_DEFAULTS: EpisodeProps = {
  shots: [{ id: 'demo', type: 'globe', start: 0, view: { yaw: { base: 0, rate: 4 } }, stars: { dx: { base: 0, rate: -6 } } }],
  cues: {},
  durationS: 3,
};

const ShotView: React.FC<{ s: TimedShot; t: number; frame: number; fps: number; cues: Cues; alpha?: [number, number] }> = ({
  s, t, frame, fps, cues, alpha,
}) => {
  const Comp = SHOT_TYPES[s.spec.type];
  const ctx = makeCtx(t, frame, fps, cues, { start: s.start, end: s.end }, s.uid);
  if (alpha) [ctx.creditAlpha, ctx.labelAlpha] = alpha;
  return <Comp spec={s.spec} ctx={ctx} />;
};

const unit = (v: number) => Math.min(1, Math.max(0, v));

/** The text a shot carries, as textHandoff compares it: its credit line, and its labels, title and note. */
export const creditText = (x?: TimedShot) => x?.spec.credit ?? '';
export const labelText = (x?: TimedShot) =>
  x ? JSON.stringify([(x.spec.labels ?? []).map((l) => l.text), x.spec.title?.text ?? '', x.spec.note ?? '']) : '';

/**
 * How visible one kind of a shot's text should be on screen at time t (0 to 1), for textHandoff. Where the shot
 * dissolves to or from a shot whose text differs, the outgoing text is gone by the middle of the dissolve and the
 * incoming text appears only after it, so the two never stack. The same text on both sides: no change.
 */
export const textVisibility = (tl: TimedShot[], s: TimedShot, t: number, text: (x?: TimedShot) => string): number => {
  let v = 1;
  const before = tl[s.idx - 1];
  if (s.dissolve > 0 && before && text(before) !== text(s)) {
    v = Math.min(v, unit(2 * ((t - s.start) / s.dissolve) - 1));
  }
  const nxt = tl[s.idx + 1];
  if (nxt && nxt.dissolve > 0 && text(nxt) !== text(s)) {
    v = Math.min(v, unit(1 - 2 * ((t - nxt.start) / nxt.dissolve)));
  }
  return v;
};

export const DC_Episode: React.FC<EpisodeProps> = ({ shots, cues, durationS, grain, textHandoff }) => {
  useFonts();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const tl = useMemo(() => buildTimeline(shots, cues, durationS), [shots, cues, durationS]);
  let i = -1;
  for (let k = 0; k < tl.length; k++) if (t >= tl[k].start) i = k;
  const cur = i >= 0 ? tl[i] : null;
  const prev = i > 0 ? tl[i - 1] : null;
  const isClip = (s: TimedShot | null) => s?.spec.type === 'clip';
  // layer = the opacity the shot's whole layer is drawn at; its text is scaled so it shows at textVisibility
  const view = (s: TimedShot, layer = 1) => {
    const a = (text: (x?: TimedShot) => string) => (layer > 0 ? unit(textVisibility(tl, s, t, text) / layer) : 0);
    const alpha: [number, number] | undefined = textHandoff ? [a(creditText), a(labelText)] : undefined;
    return <ShotView key={s.idx} s={s} t={t} frame={frame} fps={fps} cues={cues} alpha={alpha} />;
  };

  let main: React.ReactNode = null;
  if (cur && !isClip(cur)) {
    if (cur.dissolve > 0 && prev) {
      const a = interpolate(t, [cur.start, cur.start + cur.dissolve], [0, 1], clamp);
      main = (
        <AbsoluteFill>
          {a < 1 && !isClip(prev) ? view(prev) : null}
          <AbsoluteFill style={{ opacity: a }}>{view(cur, a)}</AbsoluteFill>
        </AbsoluteFill>
      );
    } else {
      main = view(cur);
    }
  } else if (cur && prev && cur.dissolve > 0 && t < cur.start + cur.dissolve && !isClip(prev)) {
    main = view(prev); // a still shot under a clip that dissolves in
  }

  const frameOf = (s: number) => Math.ceil(s * fps - 1e-6);
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      {main}
      <Grain frame={frame} opacity={grain ?? 0.05} />
      {tl.filter(isClip).map((s) => {
        const from = frameOf(s.start);
        const aIn = s.dissolve > 0 ? interpolate(t, [s.start, s.start + s.dissolve], [0, 1], clamp) : 1;
        const nxt = tl[s.idx + 1];
        const aOut = nxt && nxt.dissolve > 0 ? interpolate(t, [nxt.start, nxt.start + nxt.dissolve], [1, 0], clamp) : 1;
        const o = aIn * aOut;
        return (
          <Sequence key={s.idx} from={from} durationInFrames={Math.max(1, frameOf(s.end) - from)} name={s.spec.id ?? `clip ${s.idx}`}>
            {o < 1 ? <AbsoluteFill style={{ opacity: o }}>{view(s, o)}</AbsoluteFill> : view(s)}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
