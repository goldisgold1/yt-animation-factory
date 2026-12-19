/**
 * Timing for shot lists: cue strings, eases and animated numbers.
 * A time is a number (seconds from the start of the episode) or a string:
 *   "pct85"         the start of the word cue pct85
 *   "jacket.end"    the end of the word cue jacket
 *   "pct85+0.25"    any of the above plus or minus seconds
 *   "@start+1.0"    this shot's start;  "@end-0.1"  the last moment this shot is on screen
 * Deterministic: everything here is a pure function of the frame time.
 */
import { Easing, interpolate } from 'remotion';

export type Cues = Record<string, readonly [number, number] | [number, number]>;
export type TimeVal = number | string;

export const EASES = {
  linear: Easing.linear,
  smooth: Easing.bezier(0.45, 0, 0.55, 1), // the pilot's default move ease
  snap: Easing.bezier(0.215, 0.61, 0.355, 1), // the pilot's label pop
  inQuad: Easing.in(Easing.quad),
  outQuad: Easing.out(Easing.quad),
  inOutQuad: Easing.inOut(Easing.quad),
  inCubic: Easing.in(Easing.cubic),
  outCubic: Easing.out(Easing.cubic),
  inOutCubic: Easing.inOut(Easing.cubic),
} as const;
export type EaseName = keyof typeof EASES;

export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;

export const ease = (name: EaseName | undefined, dflt: EaseName = 'smooth') => {
  const e = EASES[name ?? dflt];
  if (!e) throw new Error(`unknown ease "${name}"; use one of ${Object.keys(EASES).join(', ')}`);
  return e;
};

/** An animated number. */
export type Num =
  | number
  | { from: number; to: number; t0?: TimeVal; t1?: TimeVal; ease?: EaseName } // tween, default @start to @end
  | { keys: [TimeVal, number][]; ease?: EaseName } // keyframes
  | { base?: number; rate: number; since?: TimeVal }; // steady drift: base + rate * seconds since `since` (default @start)

export type ShotWindow = { start: number; end: number };

const TIME_RE = /^\s*(@start|@end|[A-Za-z_][A-Za-z0-9_]*)(?:\.(start|end))?\s*(?:([+-])\s*(\d+(?:\.\d*)?|\.\d+))?\s*$/;

export const resolveTime = (v: TimeVal, cues: Cues, shot?: ShotWindow): number => {
  if (typeof v === 'number') return v;
  if (typeof v !== 'string') throw new Error(`a time must be a number or a cue string, got ${JSON.stringify(v)}`);
  if (/^\s*-?\d+(\.\d+)?\s*$/.test(v)) return parseFloat(v);
  const m = TIME_RE.exec(v);
  if (!m) throw new Error(`bad time "${v}": use 12.5, "cue", "cue+0.2", "cue.end-0.1", "@start+1" or "@end-0.5"`);
  let base: number;
  if (m[1] === '@start' || m[1] === '@end') {
    if (!shot) throw new Error(`"${v}": @start and @end only work inside a shot`);
    base = m[1] === '@start' ? shot.start : shot.end;
  } else {
    const c = cues[m[1]];
    if (!c) throw new Error(`unknown cue "${m[1]}" in "${v}"`);
    base = m[2] === 'end' ? c[1] : c[0];
  }
  if (!m[3]) return base;
  const off = parseFloat(m[4]);
  return m[3] === '+' ? base + off : base - off;
};

export const evalNum = (v: Num | undefined, dflt: number, t: number, T: (x: TimeVal) => number): number => {
  if (v === undefined || v === null) return dflt;
  if (typeof v === 'number') return v;
  if ('keys' in v) {
    return interpolate(t, v.keys.map((k) => T(k[0])), v.keys.map((k) => k[1]), { ...clamp, easing: ease(v.ease) });
  }
  if ('rate' in v) return (v.base ?? 0) + v.rate * (t - T(v.since ?? '@start'));
  if ('from' in v) return interpolate(t, [T(v.t0 ?? '@start'), T(v.t1 ?? '@end')], [v.from, v.to], { ...clamp, easing: ease(v.ease) });
  throw new Error(`bad animated number ${JSON.stringify(v)}: use a number, {from,to}, {keys} or {base,rate}`);
};

/** The label pop: 0 to 1 over `dur` seconds from `s`. */
export const popAt = (t: number, s: number, d = 0.35) => interpolate(t, [s, s + d], [0, 1], { ...clamp, easing: EASES.snap });

/** Everything a shot component needs to read its spec at the current frame. */
export type ShotCtx = {
  t: number; // seconds from the start of the episode
  frame: number;
  fps: number;
  cues: Cues;
  start: number; // this shot's start (seconds)
  end: number; // the last moment it is on screen (the next shot's start, plus that shot's dissolve)
  uid: string; // unique per shot, for SVG ids
  T: (v: TimeVal) => number;
  N: (v: Num | undefined, dflt: number) => number;
  pop: (at: TimeVal | undefined, dur?: number) => number; // 1 when `at` is undefined
  creditAlpha?: number; // opacity of the credit line inside this shot (set by DC-Episode's textHandoff), default 1
  labelAlpha?: number; // opacity of the labels, title and note inside this shot (textHandoff), default 1
};

export const makeCtx = (t: number, frame: number, fps: number, cues: Cues, win: ShotWindow, uid: string): ShotCtx => {
  const T = (v: TimeVal) => resolveTime(v, cues, win);
  return {
    t, frame, fps, cues, start: win.start, end: win.end, uid, T,
    N: (v, d) => evalNum(v, d, t, T),
    pop: (at, dur) => (at === undefined ? 1 : popAt(t, T(at), dur ?? 0.35)),
  };
};
