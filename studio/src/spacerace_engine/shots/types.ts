/**
 * Shot list types. An episode is { shots, cues, durationS }; every shot names a type from the library and is driven
 * only by these props. Authoring guide: skills/lam-video-dizzy-cosmos/references/SHOT-LIST-FORMAT.md.
 */
import type { SectionLook } from '../episodes/dc02_mercury/MercuryGlobe';
import type { Cues, EaseName, Num, TimeVal } from './time';

export type XY = [number, number];

/** A lemon label. Opacity pops in at `at` (always on if omitted) and fades out over 0.3 s from `outAt`. */
export type LabelSpec = {
  text: string;
  x: number;
  y: number;
  size?: number; // px, default 40
  anchor?: 'start' | 'middle' | 'end';
  box?: boolean; // dark plate behind the text (use over bright pictures)
  at?: TimeVal;
  dur?: number; // pop length, default 0.35 s
  outAt?: TimeVal;
  outDur?: number; // default 0.3 s
  pointer?: { from: XY; to: XY; ring?: number }; // a lemon line with a dot at `to` (ring: a reticle of that radius instead)
};

/** A label placed relative to something in the shot (a body, a disc, a city). */
export type RelLabelSpec = Omit<LabelSpec, 'x' | 'y'> & { dx?: number; dy?: number };

export type TitleSpec = { text: string; at: TimeVal };

export type Common = {
  id?: string;
  start: TimeVal;
  dissolveIn?: number; // seconds of dissolve from the previous shot (default: hard cut)
  labels?: LabelSpec[];
  title?: TitleSpec; // Barlow Condensed wipe, top right
  note?: string; // small white line at the bottom centre
  credit?: string; // white credit line touching the top edge
  tag?: boolean; // "Illustration" bottom right (globe shots set it themselves when cut open)
};

export type StarsSpec = { dx?: Num; dy?: Num; fade?: Num };
export type SectionRef = 'mercury' | 'earth' | SectionLook;

export type GlobeViewSpec = {
  cx?: Num;
  cy?: Num;
  radiusPx?: Num;
  yaw?: Num;
  tilt?: Num;
  roll?: Num;
  sun?: [Num, Num, Num];
  expo?: Num;
  sliceDir?: [number, number, number];
  relief?: Num; // crater relief strength (default 6; 0 = flat)
  halo?: Num; // warm limb halation strength (default 1). An airless planet read as having a pale glow at 1 (DC-02 v3.2 check)
  reliefSmooth?: Num; // crater relief measured over this many steps on a blurred map (default 1). DC-02 uses 4: at 1 a
  // magnified JPEG map's compression blocks turned into speckle on close globes
  sat?: Num; // colour saturation (default 0.06, Mercury's grey-tan); about 0.9 for Earth
  haloColor?: [number, number, number]; // limb glow colour, e.g. [0.5, 0.72, 1.0] for Earth's atmosphere
  reliefExact?: boolean; // GPU speckle test: relief taps blended in float in the shader
};

/** The real Milky Way behind a globe (NASA SVS 4851). Keep opacity low behind a sunlit planet. */
export type SkySpec = { u?: number; v?: number; zoom?: number; roll?: number; opacity?: Num; dx?: Num; dy?: Num };
/** The Sun in frame: position in px (it may sit just behind a limb), strength 0..1, size in px (default 40). */
export type FlareSpec = { x: Num; y: Num; strength?: Num; size?: number };

export type CutawaySpec =
  | { mode: 'none' }
  | { mode: 'closed' } // cut, slice in place (looks whole; tagged as an illustration)
  | { mode: 'open' } // the octant is already gone
  | { mode: 'open-at'; at: TimeVal; dur?: number } // the slice lifts out over `dur` (default 1.4 s)
  | { mode: 'close-at'; at: TimeVal; until: TimeVal }; // the slice flies back in

export type RulerSpec = {
  draw: Num; // 0..1: how much of the centre-to-pole line is drawn
  core?: { at: TimeVal; text: string };
  coreSub?: { at: TimeVal; text: string };
  shell?: { at: TimeVal; text: string };
};

/** One or more moments (word cues) when something sparkles once (about 1.2 s of glints). */
export type SparkleAt = TimeVal | TimeVal[];

/** A solid inner core painted inside the liquid core on the cut faces (crystalline, with a crisp rim). */
export type InnerCoreSpec = {
  frac?: number; // radius as a fraction of the core's radius (default 0.5; Mercury: 0.3 to 0.7 measured)
  show?: Num; // 0..1 opacity (default 1); a tween fades it in
  glow?: Num; // 0..1 and up: warm halo around it (default 0)
  sparkleAt?: SparkleAt; // glints along its rim
};

/** A thin bright band at the top of the core (the core-mantle boundary), e.g. a possible diamond layer. */
export type DiamondBandSpec = {
  width?: number; // thickness as a fraction of the planet's radius (default 0.025; real Mercury: about 0.007)
  show?: Num; // 0..1 opacity (default 1)
  glow?: Num; // 0..1 and up: cool halo on both sides (default 0)
  sparkleAt?: SparkleAt; // glints along the band
};

/** Rocks the planet about its spin axis: yaw + amp * sin(2 pi (t - since) / period), eased in over half a period. */
export type LibrationSpec = { amp: Num; period?: number; since?: TimeVal }; // amp in degrees, period in s (default 2.4)

/** An illustrative gravity map painted onto the planet between t0 and t1 (colours: low blue to high red). */
export type GravitySpec = {
  t0: TimeVal; // painting starts
  t1: TimeVal; // fully painted
  opacity?: Num; // default 0.75
  detail?: number; // 1 = coarse (MESSENGER), 2.5 = sharp (BepiColombo); default 1
  sweep?: 'down' | 'east'; // north to south (default) or west to east from `lon0`
  lon0?: number; // degrees, where an east sweep starts (default 0)
  seed?: number; // another pattern (default 1)
};

export type GlobeShot = Common & {
  type: 'globe';
  map?: string; // texture under studio/public (equirectangular)
  section?: SectionRef;
  view: GlobeViewSpec;
  stars?: StarsSpec;
  glare?: Num;
  cutaway?: CutawaySpec;
  ruler?: RulerSpec;
  sky?: SkySpec; // replaces the plain dot stars with NASA's Milky Way
  flare?: FlareSpec;
  vignette?: number; // 0..1, default 0
  innerCore?: InnerCoreSpec; // on the cut faces (needs a cutaway)
  diamondBand?: DiamondBandSpec; // on the cut faces (needs a cutaway)
  libration?: LibrationSpec;
  gravity?: GravitySpec;
};

export type StillShot = Common & {
  type: 'still';
  src: string;
  size: XY; // the image's pixel size
  fit?: 'width' | 'height' | 'contain' | 'cover';
  push?: Num; // scale, 1 = fitted
  focus?: XY; // the screen point (fractions of the frame) that stays put while pushing
  background?: string;
  filter?: string; // CSS filter on the picture, a grade such as "contrast(1.2) brightness(1.05)" (picture v3)
  grade?: 'space'; // v3.2: the one dark space look: exposure and whites down, cool shadows, warm highlights, vignette, grain
  motion?: { rotate?: Num; dx?: Num; dy?: Num; dust?: number }; // v3.2: 2.5D: a slow turn and drift, a foreground dust layer
};

export type ClipShot = Common & {
  type: 'clip';
  src: string;
  startFromS?: number;
  playbackRate?: number;
  width?: number;
  height?: number;
  filter?: string; // CSS filter on the video, a grade such as "brightness(2)" (picture v3)
  backdrop?: 'blur'; // picture v3.1: a dark blurred copy of the clip fills the frame behind a small inset
  frame?: boolean; // picture v3.1: a light film-frame border and shadow around the inset
  crop?: number; // picture v3.1: scale the video inside its box (with frame: crops the source's own black bars)
  grade?: 'space'; // v3.2: the same dark space grade as the stills
  push?: Num; // v3.2: a slow push on the clip's box (scale about its centre)
};

export type OrbitSpec = {
  a: number; // semi-major axis in planet radii
  flat: number; // b = a * flat (how edge-on the orbit is seen)
  c?: number; // centre offset along the major axis, planet radii
  phase: Num; // radians
  glow: string; // colour of the dot's glow
  drawAt: TimeVal;
  drawDur?: number; // default 0.9 s
};

/** Small arrows along one orbit that flicker on cues (the tiny gravitational tugs on a spacecraft). */
export type TugsSpec = {
  orbit?: number; // index into `orbits` (default 0)
  phases: number[]; // radians along the orbit, one arrow each
  at: TimeVal | TimeVal[]; // one time for all (staggered by `every`) or one per arrow
  every?: number; // s between arrows when `at` is one time (default 0.3)
  hold?: number; // s an arrow stays lit after its flicker, then fades (default 1.2; 0 = stays on)
  len?: number; // arrow length, px (default 44)
  dir?: 'in' | 'along'; // toward the planet's centre (default) or along the orbit
  color?: string; // default white
};

export type OrbitsShot = Common & {
  type: 'orbits';
  map?: string;
  section?: SectionRef;
  planet: GlobeViewSpec;
  stars?: StarsSpec;
  rot: number; // degrees, orbit plane turn on screen
  orbits: OrbitSpec[];
  tugs?: TugsSpec;
  gravity?: GravitySpec; // tags the shot "Illustration" unless tag is false
};

/** Dipole field lines around one planet, drawn in the picture plane and in a few planes around the axis. */
export type FieldSpec = {
  lines?: number; // field lines on each side (shells), default 4; fewer = a weaker field
  inner?: number; // where the innermost line crosses the magnetic equator, planet radii (default 1.5)
  reach?: number; // the outermost line, planet radii (default 3.2)
  planes?: number; // planes around the axis (default 3; 1 = a flat textbook diagram)
  opacity?: Num; // 0..1 (default 0.9); lower = weaker
  width?: number; // stroke px (default 3)
  color?: string; // default cool blue-white
  offset?: Num; // magnetic equator north of the real one, planet radii (Mercury: 484 / 2440 = 0.2)
  axisTilt?: Num; // degrees the magnetic axis leans in the picture plane (default 0)
  spin?: Num; // degrees the planes are turned about the axis (default a slow drift, 6 deg/s)
  drawAt?: TimeVal; // lines grow out of the planet from here (default: on from the start)
  drawDur?: number; // s per line (default 1.2)
  stagger?: number; // s between lines (default 0.12)
  poles?: { north?: number; south?: number; at?: TimeVal; reach?: number }; // open lines fanning out of each pole
  // the real equator (dashed, through the centre) and the magnetic one (solid, moves with `offset`)
  equator?: { real?: boolean; magnetic?: boolean; at?: TimeVal; span?: number }; // span: half length, planet radii (default 2.4)
};

export type FieldPlanetSpec = {
  kind?: 'globe' | 'textured' | 'image'; // the 3D globe (default), a lit textured sphere, or a picture of a disc
  map?: string; // globe: equirectangular map; textured: map; image: the disc picture
  cx: Num;
  cy: Num;
  r: Num; // radius, px
  view?: GlobeViewSpec; // globe only: yaw, tilt, sun, ... (cx, cy, radiusPx come from the planet)
  spin?: Num; // textured: turn angle, radians
  cutaway?: CutawaySpec; // globe only: open the planet like the globe shot (2026-12-18, the hook look pilot)
  section?: SectionRef; // globe only: interior look, 'mercury' (default) or 'earth'
  field?: FieldSpec;
  labels?: RelLabelSpec[]; // at (cx + dx, cy + dy)
};

export type FieldLinesShot = Common & {
  type: 'fieldLines';
  background?: string; // CSS; default dark navy
  grid?: boolean; // v3.2: the blueprint grid layer
  stars?: StarsSpec;
  zoom?: Num; // push about the frame centre (default 1.0 to 1.03 over the shot)
  planets: FieldPlanetSpec[];
};

export type ChartBarSpec = {
  name: string; // under the bar
  sub?: string; // a smaller second line under the name
  value?: number; // bars: height; range: a single estimate (a dot)
  min?: number; // range: from
  max?: number; // range: to
  was?: number; // range: an earlier estimate (ghost mark and an arrow to `value`)
  at?: TimeVal; // starts growing (default: one after another from @start+0.4)
  highlight?: boolean; // yellow
  highlightAt?: TimeVal; // turns yellow at this moment
  valueText?: string; // replaces the automatic number label
  // a scale object above an upright bar: a shaded disc (planet), a mountain or an ocean trench (picture v3)
  marker?: {
    kind?: 'disc' | 'mountain' | 'trench';
    color?: string;
    r?: number;
    image?: string; // disc only (v3.3): a real disc photo, a PNG with alpha under public/
    bands?: string[]; // disc only (v3.3): cloud band colours, top to bottom (Jupiter, Saturn)
    ring?: string; // disc only (v3.3): ring colour (Saturn)
  };
};

export type ChartShot = Common & {
  type: 'chart';
  kind?: 'bars' | 'range'; // upright bars (default) or horizontal min-to-max bars
  area?: [number, number, number, number]; // plot box [x, y, w, h], px
  min?: number; // axis start (default 0)
  max?: number; // axis end (default: a round number above the largest value)
  ticks?: number[]; // axis ticks (default: about 4 round steps)
  axisLabel?: string;
  unit?: string; // after each automatic value, e.g. " KM"
  decimals?: number; // decimals of the automatic numbers (default: as many as each number has, e.g. 5429, 2.7)
  grow?: number; // s a bar takes to grow (default 0.6)
  stagger?: number; // s between bars without `at` (default 0.35)
  zoom?: Num; // push (default 1.0 to 1.035 over the shot)
  zoomFocus?: [number, number]; // v3.3: the point the push closes in on, px (default the plot box centre)
  float?: number; // v3.3: markers drift up and down by this many px (a slow sway, each bar out of step), default 0
  background?: string;
  stars?: StarsSpec;
  bars: ChartBarSpec[]; // may be empty for a text card (needs a heading)
  theme?: 'dark' | 'light' | 'accent' | 'blueprint'; // light: cream; accent: deep purple; blueprint: navy with a drifting grid (v3.2)
  settle?: number; // v3.2: bars ease from this share (e.g. 0.85) to full over the first 1.2 s, values counting with them
  sweep?: boolean; // v3.2: a soft light sheen travels up the bars every few seconds
  heading?: string; // drawn by the chart in the theme's colours (top left; centred on a text card)
  headingAt?: TimeVal;
  subheading?: string;
  subheadingAt?: TimeVal;
  source?: string; // small source line, bottom left
};

export type BodySpec = {
  kind: 'molten' | 'textured';
  texture?: string;
  radiusKm: number;
  x: Num;
  y?: number;
  tiltX?: number;
  spinMul?: number;
  labels?: RelLabelSpec[]; // x = body x + dx, y = cy + largestPx + dy
};

export type ScaleShot = Common & {
  type: 'scale';
  moltenDetail?: boolean; // picture v3.1: a detailed molten texture (convection cells, dark cooled seams)
  ground?: boolean;
  stars?: StarsSpec;
  cy: number;
  largestPx: number;
  spin?: Num;
  bodies: BodySpec[];
};

export type CitySpec = RelLabelSpec & { lonlat: XY; dotAt?: TimeVal };

export type MapShot = Common & {
  type: 'map';
  background?: string;
  center?: XY; // [lon, lat] at the frame centre
  pxPerDeg?: number;
  bbox?: [number, number, number, number]; // [west, south, east, north]; used when center is not given
  margin?: number;
  outlines?: string; // a name from shots/outlines.ts
  highlight?: string[];
  zoom?: Num;
  regions?: { text: string; lonlat: XY; kind?: 'land' | 'sea'; size?: number }[];
  route?: { points: XY[]; draw?: Num; label?: RelLabelSpec };
  cities?: CitySpec[];
};

export type SectionsShot = Common & {
  type: 'sections';
  ground?: boolean;
  stars?: StarsSpec;
  cy: number;
  r: number;
  zoom?: Num;
  discs: { look: SectionRef; cx: number; labels?: RelLabelSpec[] }[]; // labels at (cx + dx, cy + r + dy)
  pan?: Num; // v3.2: px the discs drift sideways (camera move)
  background?: string; // v3.2: CSS instead of the dark ground
  grid?: boolean; // v3.2: the blueprint grid layer
};

export type ScenarioImpactShot = Common & {
  type: 'scenarioImpact';
  ground?: boolean;
  stars?: StarsSpec;
  cx: number;
  cy: number;
  r: number;
  coreR: number;
  coreFrac?: number;
  hit: TimeVal;
  blast: TimeVal;
  impactor?: { from?: XY; r?: number; aim?: XY; graze?: number }; // graze: impactor radii outside the contact point (glancing hits)
  chunks?: number;
  look?: 'flat' | 'hot'; // hot: full-frame fireball, glowing debris, shock ring, camera push and shake (picture v3)
  run?: { to: XY; r?: number; dur?: number }; // hot only: a hit-and-run, the impactor flies on to `to` after the hit
  spray?: [number, number]; // hot only: debris directions, radians (0 = right, counter-clockwise), default [-1.3, 0.6]
  zoom?: Num; // hot only: push about the planet (default 1.0 to 1.1)
  shake?: number; // hot only: px of camera shake at the hit (default 12)
  debrisLife?: number; // v3.2, hot only: debris lives this many times longer (default 1)
  // hot only: scale the hit flash and shock ring (default 1). A glancing hit that 'might avoid an intense shock' should
  // not blow up like a head-on one (DC-02 final check, 2026-12-19)
  flashScale?: number;
  ringScale?: number;
};

export type ScenarioMigrateShot = Common & {
  type: 'scenarioMigrate';
  ground?: boolean;
  stars?: StarsSpec;
  sun: XY;
  inner: XY; // [a, b] px
  outer: XY;
  knock: TimeVal;
  settle: TimeVal;
  phase: Num;
  innerPhaseOffset?: number;
  planetR?: number;
  planetColor?: string;
  background?: string; // CSS, replaces the dark ground (picture v3: a lighter blue so the frame is not a dark void)
  grid?: boolean; // v3.2: the blueprint grid layer
  zoom?: Num; // v3.2: a slow push about the frame centre
};

export type BlackShot = Common & { type: 'black' };

// ---- DC-02 v8 shot types (2026-12-18): the spin, the radar wobble, super-Mercuries and BepiColombo's instruments ----

/** spinOrbit: Mercury going round the Sun on its eccentric orbit, turning exactly 3 times for every 2 orbits (the 3:2
 * spin-orbit resonance). A lemon marker on the surface shows the turning; an optional counter adds up orbits and spins. */
export type SpinOrbitShot = Common & {
  type: 'spinOrbit';
  sun?: XY; // px, default [380, 540]
  sunR?: number; // px, default 70
  a?: number; // orbit semi-major axis in px, default 640
  e?: number; // eccentricity, default 0.2056 (Mercury)
  flat?: number; // vertical squash of the orbit (a tilted view), default 0.5
  period?: number; // seconds per orbit on screen, default 6
  since?: TimeVal; // when the motion starts (default @start)
  phase0?: number; // starting mean anomaly in degrees, default 0 (perihelion)
  planetR?: number; // globe radius px, default 64
  map?: string;
  drawAt?: TimeVal; // the orbit line draws on over 1 s (default: drawn)
  counter?: { at: TimeVal; x?: number; y?: number }; // "ORBITS n / SPINS m" from `at`
  background?: string; // CSS, default the navy blueprint ground
  grid?: boolean; // default true
};

/** dayYear: Mercury's year against its solar day as bars on a day axis, drawn in on cues. */
export type DayYearRowSpec = { text: string; days: number; at: TimeVal; highlight?: boolean; value?: string };
export type DayYearShot = Common & {
  type: 'dayYear';
  rows: DayYearRowSpec[]; // 1 to 3 rows
  axisDays?: number; // axis length in Earth days, default 200
  tickEvery?: number; // default 20
  unit?: string; // default "EARTH DAYS"
  bracket?: { at: TimeVal; row: number; every: number; text: string }; // split a row's bar into equal parts (e.g. 176 = 2 x 88)
  heading?: { text: string; at?: TimeVal };
};

/** sunPath: the sky seen from Mercury's surface; the Sun rises, stops, slips back below the horizon and rises again
 * (what an observer at some longitudes sees near perihelion), then climbs. `progress` 0..1 moves the Sun along it. */
export type SunPathShot = Common & {
  type: 'sunPath';
  progress: Num; // 0..1 along the path (tween it on cues)
  horizonY?: number; // px, default 780
  ghost?: Num; // 0..1 opacity of the whole path drawn faint ahead of the Sun (default 0.25)
  sunSize?: number; // px, default 46
  marks?: { u: number; text: string; at: TimeVal; dy?: number }[]; // a lemon label at path position u (0..1) from `at`
};

/** radarWobble: a radar dish on Earth (a real photo when `dish.src` is given), a beam to Mercury and the echo back,
 * the planet rocking in longitude (exaggerated, said on screen), and an inset of a solid planet's wobble against the
 * measured one. */
export type RadarWobbleShot = Common & {
  type: 'radarWobble';
  dish?: { src?: string; size?: XY; credit?: string }; // image under studio/public; drawn as a silhouette when absent
  beamAt?: TimeVal; // pulses start (default @start)
  planet?: { cx?: number; cy?: number; r?: number; ampDeg?: number; period?: number; since?: TimeVal; map?: string };
  chart?: { at: TimeVal; solid?: number; measured?: number; solidText?: string; measuredText?: string };
  exaggerated?: string; // the on-screen caveat, default "MOTION EXAGGERATED"
};

/** exoplanetCutaway: an iron-rich world around a red dwarf, cut open ("cutaway" mode), or the same world beside Earth
 * to scale ("lineup" mode). */
export type ExoplanetCutawayShot = Common & {
  type: 'exoplanetCutaway';
  mode?: 'cutaway' | 'lineup'; // default cutaway
  star?: { x?: number; y?: number; r?: number; color?: string };
  // sun: light direction override (lineup: a frontal light keeps the disc round beside Earth's photo); halo and haloColor:
  // a rim glow so a hot world's dark side still reads as a sphere (DC-02 final check: K2-229 b looked like a cold, lopsided rock)
  planet?: { cx?: number; cy?: number; r?: number; yawRate?: number; tint?: string; map?: string; coreFrac?: number;
    sun?: [number, number, number]; halo?: number; haloColor?: [number, number, number] };
  cutaway?: CutawaySpec; // default open-at @start+0.8
  lineup?: { planetKm: number; earthKm?: number; earthSrc: string; largestPx?: number; planetText?: string; earthText?: string; at?: TimeVal };
};

/** instrumentCards: 2 to 4 cards that rise in on cues, each an icon, a title and one line (BepiColombo's instruments). */
export type InstrumentCardSpec = {
  icon: 'radio' | 'accel' | 'laser' | 'magnet' | 'camera' | 'xray' | 'gamma';
  title: string;
  line: string;
  at: TimeVal;
  highlight?: boolean;
};
export type InstrumentCardsShot = Common & {
  type: 'instrumentCards';
  cards: InstrumentCardSpec[];
  layout?: 'row' | 'grid'; // default row (grid for 4)
  heading?: { text: string; at?: TimeVal };
};

export type ShotSpec =
  | SpinOrbitShot
  | DayYearShot
  | SunPathShot
  | RadarWobbleShot
  | ExoplanetCutawayShot
  | InstrumentCardsShot
  | GlobeShot
  | StillShot
  | ClipShot
  | OrbitsShot
  | ScaleShot
  | MapShot
  | SectionsShot
  | ScenarioImpactShot
  | ScenarioMigrateShot
  | FieldLinesShot
  | ChartShot
  | BlackShot;

export type EpisodeProps = {
  shots: ShotSpec[];
  cues: Cues;
  durationS: number;
  grain?: number; // grain opacity, default 0.05
  // In a dissolve between two shots with different text (the credit line, or the labels, title and note), fade the
  // old text out over the first half and the new text in over the second half, so the two never overlap. DC-02 v3.2
  // showed two credit lines stacked for the whole dissolve, and labels ("GRAVITY MAP", "MAGNETIC SORTING?") as
  // ghosts over the next shot. Opt-in so earlier shot lists render exactly as before.
  textHandoff?: boolean;
};

export type { EaseName, Num, TimeVal };
