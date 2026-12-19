# Shot list format (DC-Episode)

An episode is one JSON file. It lists shots in order. Each shot names a shot type from the library and gives its numbers. You write no React or three.js code.

- Library: `studio/src/spacerace_engine/shots/` (one file per group of shot types, `types.ts` lists every prop).
- Composition: `DC-Episode` (1920x1080, 24 fps). Its props are the JSON file.
- Worked example: `studio/props/dc02_pilot.shots.json`. It is the DC-02 pilot (86 s, 16 shots). It renders the same pixels as the hand-written `DC02-Pilot` (checked 2026-12-17: 19 frames, mean difference 0.000). Copy from it.
- The newer kinds (inner core and diamond band, libration, tug arrows and gravity map, fieldLines, chart): `studio/props/dc02_newkinds_test.shots.json` (62 s, one shot each; checked by stills 2026-12-17).

## 1. The file

```json
{
  "durationS": 85.8,
  "cues": { "water": [5.84, 6.36], "pct85": [45.96, 46.36] },
  "shots": [
    { "id": "H1 planet in glare", "type": "globe", "start": 0, "view": { "cx": 1090, "cy": 560 } },
    { "id": "H2 water ice", "type": "still", "start": 5.6, "src": "spacerace_assets/dc02_mercury/pia19411_water_ice_mercury.jpg", "size": [4000, 2179] }
  ]
}
```

- `durationS`: length in seconds (the mix length). The video ends there.
- `cues`: word name to `[start, end]` seconds. Made from the mix by `scripts/make_shot_cues.py` (section 5).
- `shots`: in time order. A shot runs from its `start` until the next shot starts.
- `grain` (optional): film grain strength, default 0.05.
- `textHandoff` (optional, always `true` for a new episode): in a dissolve, the outgoing credit line and labels leave by its middle and the incoming ones arrive after it, so text never stacks or ghosts. Off by default only so older lists render as they did.
- Extra keys (like `_about` or `id`) are ignored. Use `id` to name each shot; errors quote it.
- All file paths are relative to `studio/public/`.
- Text must not use em dashes or en dashes.

## 2. Times

Any time can be a number (seconds from the start of the episode) or a string:

| Write | Means |
|---|---|
| `12.5` | 12.5 s |
| `"water"` | the start of the word cue `water` |
| `"jacket.end"` | the end of the word cue `jacket` |
| `"pct85+0.25"`, `"slice-0.1"` | a cue plus or minus seconds |
| `"@start+1.0"` | this shot's start plus 1 s |
| `"@end-0.1"` | 0.1 s before this shot leaves the screen |

A shot's end (`@end`) is the next shot's start. If the next shot dissolves in, it is the end of that dissolve.

Put cuts and pops on word starts. Whisper ends words a little early.

## 3. Animated numbers

Most numbers (positions, sizes, angles, zoom) can also move. Four forms:

| Form | Example | Meaning |
|---|---|---|
| number | `330` | fixed |
| tween | `{ "from": 330, "to": 368, "ease": "linear" }` | from `t0` (default `@start`) to `t1` (default `@end`) |
| tween with times | `{ "from": 960, "to": 640, "t0": "@start", "t1": "@start+1.0", "ease": "snap" }` | held before `t0` and after `t1` |
| keyframes | `{ "keys": [["@start", 0], ["water", 1], ["@end", 0.5]], "ease": "smooth" }` | through every key |
| drift | `{ "base": 120, "rate": 2.2 }` | 120 at `since` (default `@start`), then +2.2 per second |

Eases: `linear`, `smooth` (default, slow in and out), `snap` (fast start, soft stop; used for label pops), `inQuad`, `outQuad`, `inOutQuad`, `inCubic`, `outCubic`, `inOutCubic`.

## 4. Fields every shot has

| Field | What it does |
|---|---|
| `type` | the shot type (section 6) |
| `start` | when the shot starts (hard cut) |
| `dissolveIn` | seconds of dissolve from the shot before. The default transition (0.5 to 1 s), per the style sheet's edit rules (2026-12-17): leave it out only for a deliberate hard cut (the music's drop, a switch into archival), about 0 to 3 in the first 90 s |
| `labels` | lemon labels: `{ "text", "x", "y", "size" (40), "anchor" ("start", "middle", "end"), "box" (dark plate), "at" (pop in), "outAt" (fade out), "pointer": { "from": [x, y], "to": [x, y] } }`. No `at` means always on |
| `title` | `{ "text": "A GIANT IMPACT?", "at": "@start+0.08" }`: the Barlow title wipe, top right |
| `note` | small white line, bottom centre (for example "Shown at the same size") |
| `credit` | the white credit line on the top edge (archival) |
| `tag` | `true` shows "Illustration" bottom right. Globe cutaways set it by themselves |

Screen coordinates are pixels on a 1920x1080 frame, from the top left.

## 5. Make the cues from the mix

1. Transcribe the final mix once and read the numbered words:
   `python scripts/make_shot_cues.py --audio <mix.wav> --words-out <ep>_words.json --list`
2. Write a cue spec, one cue per line:
   ```
   water      = water          # the first "water"
   strangest2 = strangest#1    # #2 would be the second one
   pct85      = 85             # numbers as Whisper writes them
   so1        = @106           # word number 106 in the list
   ```
3. Put the cues into the shot list:
   `python scripts/make_shot_cues.py --words <ep>_words.json --spec <ep>_cues.txt --shots studio/props/<ep>.shots.json --duration <mix length s>`

Cue names: letters, digits and `_`, not starting with a digit.

## 6. Shot types

### globe: the 3D planet

The approved 3D look (one hard sun, black space, soft limb, faint stars). Optional octant cutaway and ruler.

| Prop | Meaning |
|---|---|
| `map` | equirectangular texture. Always set it (Mercury: `spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg`) |
| `section` | the cut faces: `"mercury"`, `"earth"` or `{ "core": 0.85, "inner": 0.42, "mantle": ["#2b2420", "#40362f", "#5a4f46"] }` (fractions of the radius) |
| `view.cx`, `view.cy` | planet centre on screen, px |
| `view.radiusPx` | planet radius on screen, px |
| `view.yaw` | turn about the axis, degrees (map longitude toward the camera) |
| `view.tilt` | axis lean toward the camera, degrees (positive shows the north pole) |
| `view.roll` | turn in the picture plane, degrees |
| `view.sun` | `[x, y, z]` toward the sun (x right, y up, z toward the viewer). Cutaways: `[-0.38, 0.42, 0.82]` (front-left, lesson 1) |
| `view.expo` | exposure, 1 = normal (fade up from 0 in a cold open) |
| `view.halo` | warm limb halation, default 1. DC-02 uses 0.5: at 1 an airless planet reads as having a pale glow. Also on `orbits.planet` and fieldLines globes |
| `stars` | `{ "dx", "dy", "fade" }`: star drift in px (use a drift, for example `{ "rate": -6 }`) |
| `glare` | warm sun glare from the sun's side, 0 to about 0.6 |
| `cutaway` | `{ "mode": "none" }`, `"closed"` (cut but whole), `"open"` (octant already gone), `{ "mode": "open-at", "at": "slice+0.15" }` (lifts out over 1.4 s), `{ "mode": "close-at", "at": "cannonball", "until": "jacket.end+0.1" }` (flies back in) |
| `ruler` | a line from the centre to the north pole: `{ "draw": <0 to 1>, "core": { "at", "text" }, "coreSub": { "at", "text" }, "shell": { "at", "text" } }`. Give `core` for the core shot, `shell` for the shell shot |
| `innerCore` | a solid inner core on the cut faces (needs a cutaway): pale hot metal with a faint crystal grain, a thin outline and a bright rim, unlike the streaked liquid around it. `{ "frac", "show", "glow", "sparkleAt" }`, all optional (see below) |
| `diamondBand` | a thin bright band at the top of the core, the core-mantle boundary (the possible diamond layer): pale blue-white crystal facets. `{ "width", "show", "glow", "sparkleAt" }`, all optional (see below) |
| `libration` | rocks the planet gently about its spin axis: `{ "amp": <degrees>, "period": <s, default 2.4>, "since": <time, default @start> }`. Eases in over the first half swing. The real wobble is far too small to see, so add a label like "SPIN WOBBLES (EXAGGERATED)" in `labels` |
| `gravity` | an illustrative gravity map painted onto the planet, as in the orbits shot (below). Tags the shot "Illustration" |

`innerCore` and `diamondBand` (leave both out and the cutaway looks exactly as before):

| Prop | Meaning |
|---|---|
| `innerCore.frac` | radius as a fraction of the core's radius. Default 0.5 (Mercury: measured 0.3 to 0.7; 0.5 is "about 2,000 km wide" against a 2,074 km core radius) |
| `diamondBand.width` | thickness as a fraction of the planet's radius. Default 0.025. Real Mercury is about 15 to 18 km of 2,440 km (0.007), 2 to 3 px on screen, so it is exaggerated; say so on screen if it matters |
| `show` | 0 to 1 opacity, default 1. A tween fades it in: `{ "from": 0, "to": 1, "t0": "two", "t1": "two+0.8" }` |
| `glow` | 0 to about 1.5, default 0: a halo around it (warm for the inner core, cool for the band) and a brighter fill. Keyframes make it light up: `{ "keys": [["two", 0], ["two+0.4", 1], ["two+1.6", 0.3]] }` |
| `sparkleAt` | one time or a list (`"diamond"` or `[9.2, "diamond+2"]`): star glints run along it for about 1.2 s and the glow lifts with them. Glints only show on cut faces turned toward the camera, once the slice is mostly out |

The band sits just inside the core's edge (`section.core`), so it shows on `"mercury"`, `"earth"` or a custom section alike. Point at them with `labels` pointers (keep a pointer off the perfectly level, lesson 7).

```json
{ "id": "T1 diamond tease", "type": "globe", "start": "and3", "dissolveIn": 0.6,
  "map": "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg", "section": "mercury",
  "view": { "cx": 900, "cy": 560, "radiusPx": { "from": 400, "to": 440, "ease": "linear" },
    "yaw": { "from": -50, "to": -36, "ease": "inOutQuad" }, "tilt": 12, "sun": [-0.38, 0.42, 0.82] },
  "cutaway": { "mode": "open" },
  "innerCore": { "show": { "from": 0, "to": 1, "t0": "@start+0.8", "t1": "@start+1.6" } },
  "diamondBand": { "width": 0.03, "show": { "from": 0, "to": 1, "t0": "diamond-0.6", "t1": "diamond" },
    "glow": { "keys": [["diamond", 0], ["diamond+0.3", 0.7], ["@end", 0.35]] }, "sparkleAt": "diamond" },
  "labels": [ { "text": "DIAMOND LAYER?", "x": 1380, "y": 205, "size": 40, "box": true, "at": "diamond+0.2",
                "pointer": { "from": [1370, 215], "to": [1022, 272] } } ] }
```

To dive toward the band, push `radiusPx` to about 1,000 or more and move `cx`, `cy` so the planet's centre sits low in the frame (test shot B in `studio/props/dc02_newkinds_test.shots.json`).

Every view number may move (section 3). All angles stay in degrees.

```json
{ "id": "P1 slice and ruler", "type": "globe", "start": 37.72,
  "map": "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg", "section": "mercury",
  "stars": { "dx": { "rate": -7 } },
  "view": { "cx": { "from": 930, "to": 900, "ease": "linear" }, "cy": 560,
    "radiusPx": { "from": 330, "to": 400, "ease": "inOutQuad" },
    "yaw": { "from": -54, "to": -26, "ease": "inOutQuad" }, "tilt": 12, "sun": [-0.38, 0.42, 0.82] },
  "cutaway": { "mode": "open-at", "at": "slice+0.15" },
  "ruler": { "draw": { "from": 0, "to": 1, "t0": "core2", "t1": "pct85+0.2", "ease": "snap" },
    "core": { "at": "pct85", "text": "IRON CORE" }, "coreSub": { "at": "pct85+0.25", "text": "85% OF THE RADIUS" } } }
```

### still: an archival picture

Full-bleed picture with a slow push toward a point.

| Prop | Meaning |
|---|---|
| `src`, `size` | the image and its pixel size `[w, h]` |
| `fit` | `"width"` (default), `"height"`, `"contain"`, `"cover"` |
| `push` | scale, 1 = fitted. A clear push is about 1.0 to 1.38 (1.16 read as a frozen photo) |
| `focus` | `[fx, fy]`, fractions of the frame: this point stays put while pushing |
| `labels` | as in section 4. Use `"box": true` over bright pictures. A pointer's `to` is where it points at push 1; it follows the push |
| `credit` | required for archival: "Image courtesy of ..." |

```json
{ "id": "H2 water ice", "type": "still", "start": 5.6,
  "src": "spacerace_assets/dc02_mercury/pia19411_water_ice_mercury.jpg", "size": [4000, 2179],
  "push": { "from": 1.0, "to": 1.38, "ease": "inOutQuad" }, "focus": [0.48, 0.52],
  "labels": [ { "text": "WATER ICE", "x": 1245, "y": 290, "size": 46, "box": true, "at": "water+0.5",
                "pointer": { "from": [1230, 300], "to": [930, 555] } } ],
  "credit": "Image courtesy of NASA/JHU APL/Carnegie Institution of Washington" }
```

### clip: archival footage

| Prop | Meaning |
|---|---|
| `src` | video under `studio/public` (muted; the mix is added after the render) |
| `startFromS` | seconds into the file to start (start where the subject is fully in frame, lesson 9) |
| `playbackRate` | below 1 slows it (0.72 made the pilot's clip end on the cut) |
| `width`, `height` | box size, centred (default full frame) |
| `credit` | "Video courtesy of ..." |

Clips sit above the film grain. A dissolve into or out of a clip works, but a hard cut is safer.

```json
{ "id": "P10 MESSENGER", "type": "clip", "start": 81.86,
  "src": "spacerace_assets/dc02_mercury/pia11412_messenger_departing_1080.mp4", "startFromS": 2.3, "playbackRate": 0.72,
  "width": 1080, "height": 1080, "credit": "Video courtesy of NASA/JHU APL/Carnegie Institution of Washington" }
```

### orbits: spacecraft around the 3D planet

| Prop | Meaning |
|---|---|
| `map`, `section` | as globe |
| `planet` | a globe `view` (cx, cy, radiusPx, yaw, tilt, sun) |
| `rot` | degrees the orbit plane is turned on screen |
| `orbits` | list of `{ "a" (planet radii), "flat" (b = a x flat; 0.42 is seen from the side), "c" (centre offset, radii), "phase" (radians; use a drift), "glow" (dot colour), "drawAt" }` |
| `tugs` | small arrows along one orbit that flicker on cues (the tiny gravitational tugs a mapping orbiter feels), see below |
| `gravity` | an illustrative gravity map painted onto the planet over a time range, see below. Tags the shot "Illustration" (set `"tag": false` to drop it) |

The far half of each orbit passes behind the planet. Put the names in `labels`.

`tugs`:

| Prop | Meaning |
|---|---|
| `orbit` | which orbit in `orbits` (default 0) |
| `phases` | radians along that orbit, one arrow each (the same angle as an orbit's `phase`): from 0 to 3.14 the arrow is on the near half, in front of the planet; from 3.14 to 6.28 it is behind |
| `at` | one time for all (arrow i flickers at `at` + i x `every`) or a list, one time per arrow |
| `every` | seconds between arrows when `at` is one time (default 0.3) |
| `hold` | seconds an arrow stays lit after its flicker, then it fades over 0.3 s (default 1.2; 0 keeps it on) |
| `len` | arrow length in px (default 44) |
| `dir` | `"in"` points at the planet's centre (default), `"along"` points along the orbit |
| `color` | default white |

`gravity` (also works on a globe shot):

| Prop | Meaning |
|---|---|
| `t0`, `t1` | painting starts and ends (fully painted from `t1`) |
| `opacity` | how strongly it colours the surface, default 0.75 (may move) |
| `detail` | 1 = coarse blobs (MESSENGER), 2.5 = sharp (BepiColombo) |
| `sweep` | `"down"` paints north to south (default), `"east"` paints west to east from `lon0` degrees |
| `seed` | another pattern (default 1) |

Colours: strong lows deep blue, strong highs red, near zero mostly see-through. It is a made-up pattern, not measured data: keep the "Illustration" tag.

```json
{ "id": "W3 tiny tugs", "type": "orbits", "start": "tiny-0.3", "dissolveIn": 0.6,
  "map": "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg",
  "planet": { "cx": 820, "cy": 580, "radiusPx": 230, "yaw": { "base": 40, "rate": 5 }, "tilt": 8, "sun": [-0.45, 0.35, 0.82] },
  "rot": -24,
  "orbits": [ { "a": 2.2, "flat": 0.45, "c": 0.95, "phase": { "base": 5.2, "rate": 0.5 }, "glow": "#9fd0ff", "drawAt": "@start+0.2" } ],
  "tugs": { "phases": [5.75, 0.2, 0.75, 1.3, 1.85], "at": "tugs", "every": 0.35, "hold": 2.5 },
  "gravity": { "t0": "map", "t1": "map+3.8", "detail": 1 },
  "labels": [ { "text": "TINY TUGS", "x": 1540, "y": 480, "size": 40, "box": true, "at": "tugs+0.2" } ] }
```

```json
{ "id": "H6 BepiColombo", "type": "orbits", "start": 29.72, "map": "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg",
  "planet": { "cx": 640, "cy": 650, "radiusPx": 160, "yaw": { "base": 70, "rate": 6 }, "tilt": 8, "sun": [-0.45, 0.35, 0.82] },
  "rot": -35,
  "orbits": [ { "a": 1.42, "flat": 0.42, "phase": { "base": 1.2, "rate": 1.6 }, "glow": "#9fd0ff", "drawAt": "two" } ],
  "title": { "text": "BEPICOLOMBO", "at": "orbit-0.1" } }
```

### scale: bodies to scale

Turning 3D balls side by side, sized by real radius. The biggest is `largestPx` px in radius.

| Prop | Meaning |
|---|---|
| `cy` | centre line, px |
| `largestPx` | radius of the biggest body, px |
| `spin` | turn angle (radians; use a drift) |
| `bodies` | list of `{ "kind": "molten" or "textured", "texture" (textured only), "radiusKm", "x" (can move), "tiltX", "spinMul", "labels" }` |

Body labels sit at the body's x, `dy` px below the bottom of the biggest body. `stars.fade` 0.6 keeps the stars quiet.

```json
{ "id": "P3 core vs Moon", "type": "scale", "start": 49.28, "cy": 520, "largestPx": 300,
  "spin": { "base": 0.6, "rate": 0.08 }, "stars": { "dx": { "rate": -5 }, "fade": 0.6 },
  "bodies": [
    { "kind": "molten", "radiusKm": 2074, "x": 640, "tiltX": 0.25, "spinMul": 1.6,
      "labels": [ { "text": "MERCURY'S IRON CORE", "dy": 80, "size": 38, "at": "that+0.3" } ] },
    { "kind": "textured", "texture": "spacerace_assets/textures/nasa_lroc_color_2k.jpg", "radiusKm": 1740,
      "x": { "from": 2350, "to": 1300, "t0": "bigger-0.2", "t1": "bigger+0.6", "ease": "snap" },
      "labels": [ { "text": "THE MOON", "dy": 80, "size": 38, "at": "bigger+0.4" } ] } ] }
```

### map: a place on Earth

| Prop | Meaning |
|---|---|
| `bbox` | `[west, south, east, north]` degrees; the map fits it with a `margin` (0.1). Or give `center` `[lon, lat]` and `pxPerDeg` |
| `outlines` | a name from `shots/outlines.ts` (now: `"us-southwest"`, codes `US-AZ US-CA US-ID US-NV US-OR US-UT`) |
| `highlight` | outline codes drawn a little lighter |
| `zoom` | slow zoom, for example `{ "from": 1.0, "to": 1.06, "ease": "linear" }` |
| `regions` | `{ "text", "lonlat", "kind": "land" or "sea" }`: quiet place names |
| `route` | `{ "points": [[lon, lat], ...], "draw": <0 to 1>, "label": { "text", "dx", "dy", "size", "at" } }`. The label sits at the middle of the first and last point plus dx, dy |
| `cities` | `{ "lonlat", "text", "dx", "dy", "size", "anchor", "at", "dotAt" }`. No `dotAt` means the dot is always on |

Hold a map at least 3.5 s (lesson 8). A new region needs its outlines added to `shots/outlines.ts` (code work: ask Claude).

### sections: cross-sections side by side

Painted with the same painter as the 3D cut faces, shown at the same size.

```json
{ "id": "P6 Earth vs Mercury", "type": "sections", "start": 64.35, "cy": 500, "r": 290,
  "zoom": { "from": 1.0, "to": 1.04, "ease": "linear" }, "stars": { "dx": { "rate": -4 }, "fade": 0.5 },
  "discs": [
    { "look": "earth", "cx": 560, "labels": [ { "text": "EARTH", "dy": 80, "size": 44 } ] },
    { "look": "mercury", "cx": 1360, "labels": [ { "text": "MERCURY", "dy": 80, "size": 44 } ] } ],
  "note": "Shown at the same size" }
```

`look` takes the same values as the globe's `section`. Disc labels sit at the disc's x, `dy` px below its bottom.

### scenarioImpact: a giant impact strips the rock

| Prop | Meaning |
|---|---|
| `cx`, `cy`, `r` | the young planet, px |
| `coreR` | its core radius, px (what is left) |
| `hit` | when the impactor lands (it flies in from `@start`) |
| `blast` | the word that ends the stripping (the planet shrinks to the core by `blast + 0.6`) |
| `impactor` | `{ "from": [1900, 80], "r": 110, "aim": [0.7, -0.55] }` (aim in planet radii from the centre) |

Debris flies right and down-right, clear of the title.

### scenarioMigrate: born farther out, knocked inward

| Prop | Meaning |
|---|---|
| `sun` | `[x, y]` of the Sun, px |
| `inner`, `outer` | orbit ellipses `[a, b]`, px |
| `phase` | where on the orbit (radians; a drift) |
| `knock` | when it is knocked inward; `settle` when it arrives (for example `"@end-0.1"`) |

### fieldLines: magnetic fields around one or two planets

Planets on dark navy with their dipole field drawn as glowing lines that grow out of the surface. Lines lie in a few planes around the magnetic axis that turn slowly (the shot always moves); a line behind the planet is hidden, a line in the picture plane is brightest. The whole picture pushes in slowly (`zoom`, default 1.0 to 1.03).

| Prop | Meaning |
|---|---|
| `planets` | one or two `{ "kind", "map", "cx", "cy", "r", "view", "spin", "field", "labels" }` |
| `kind` | `"globe"` the 3D globe (default; any equirectangular `map`), `"textured"` a lit textured sphere as in the scale shot (`map` equirectangular, turned by `spin` radians), `"image"` a picture of a lit disc (`map`, for example `spacerace_assets/textures/planet_t1_earth.png`; there is no Earth map in the repo yet) |
| `map` | always set it (the Colab packer only adds files the shot list names) |
| `cx`, `cy`, `r` | centre and radius on screen, px (may move) |
| `view` | globe only: `yaw`, `tilt`, `sun`, ... as the globe shot. Use `tilt: 0` so the drawn equators match the planet |
| `labels` | at (`cx` + `dx`, `cy` + `dy`), moving with the push; they get a dark plate unless `"box": false` (the plate keeps field lines from running through text) |
| `zoom`, `stars`, `background` | push (a number or a tween), star drift, CSS background (default dark navy) |

`field` (all optional):

| Prop | Meaning |
|---|---|
| `lines` | field lines on each side, default 4. Fewer and fainter = a weaker field |
| `opacity` | 0 to 1, default 0.9 (may move: fade Earth's back while Mercury's stays) |
| `width` | stroke px, default 3 |
| `inner`, `reach` | where the innermost and outermost lines cross the magnetic equator, in planet radii (defaults 1.5 and 3.2). A line reaching `L` radii sideways rises only about 0.4 `L` above the equator: dipole loops are flat |
| `planes` | planes around the axis, default 3 (a 3D cage); 1 = a flat textbook diagram |
| `spin` | degrees the planes are turned about the axis, default a drift of 6 degrees a second (0 when `planes` is 1) |
| `offset` | magnetic equator north of the real one, in planet radii (Mercury: 484 / 2,440 = 0.2). It may move: a tween slides the whole cage north. The lines then crowd into the north pole and spread out over the south |
| `axisTilt` | degrees the magnetic axis leans in the picture plane (Earth: about 11) |
| `drawAt`, `drawDur`, `stagger` | lines grow out of the surface from both ends starting at `drawAt` (left out: on from the start), each over `drawDur` s (1.2), the next line `stagger` s later (0.12) |
| `poles` | `{ "north": 8, "south": 3, "at", "reach" }`: open lines fanning out of each pole over the same polar cap, so more lines = a stronger field there. `reach` (planet radii) defaults to the field's `reach` + 0.6 |
| `equator` | `{ "real": true, "magnetic": true, "at", "span" }`: the real equator (white, dashed, through the centre) and the magnetic one (solid, in the field colour, moves with `offset`), `span` planet radii each way (default 2.4). They pop in at `at` |
| `color` | default a cool blue-white `#9ad8ff` |

```json
{ "id": "F3 lopsided field", "type": "fieldLines", "start": "lopsided-0.4", "dissolveIn": 0.6,
  "planets": [ { "kind": "globe", "map": "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg", "cx": 760, "cy": 560, "r": 210,
    "view": { "yaw": { "base": 60, "rate": 4 }, "tilt": 0, "sun": [-0.6, 0.3, 0.75] },
    "field": { "lines": 5, "inner": 1.35, "reach": 2.9,
      "offset": { "from": 0, "to": 0.2, "t0": "five", "t1": "five+1.2" },
      "equator": { "at": "equator", "span": 2.9 },
      "poles": { "north": 8, "south": 3, "at": "three" } },
    "labels": [
      { "text": "484 KM NORTH", "dx": 640, "dy": -100, "size": 40, "anchor": "start", "at": "five+1.3" },
      { "text": "MAGNETIC EQUATOR", "dx": 640, "dy": -32, "size": 30, "anchor": "start", "at": "five+1.1" },
      { "text": "EQUATOR", "dx": 640, "dy": 10, "size": 30, "anchor": "start", "at": "equator" },
      { "text": "NORTH 3.4× SOUTH", "dx": 640, "dy": 230, "size": 40, "anchor": "start", "at": "three+0.6" } ] } ] }
```

Two planets: put them far enough apart that the fields do not touch (a field is `reach` x `r` px wide on each side), and add `"note": "Not to scale"` when the sizes are not real.

### chart: bars that grow one by one

Two kinds. `"bars"` (default): upright bars side by side, the name under each bar, its value counting up above it. `"range"`: one row per estimate, a horizontal bar from `min` to `max` on a number axis, the name under the bar; a single estimate is a dot, and `was` adds a dashed ring at an earlier estimate with an arrow to the new one. Chosen bars are lemon yellow, the rest purple. No gridlines (they would run through the numbers), only tick marks. The chart pushes in slowly (`zoom`, default 1.0 to 1.035).

| Prop | Meaning |
|---|---|
| `kind` | `"bars"` or `"range"` |
| `bars` | the bars in order: `{ "name", "sub", "value", "min", "max", "was", "at", "highlight", "highlightAt", "valueText" }` |
| `name` | under the bar (planet, study). `sub`: a smaller second line (bars only) |
| `value` | bars: the height. range: a single estimate (a dot) |
| `min`, `max` | range: the bar runs from `min` to `max` |
| `was` | range, with `value`: the earlier estimate |
| `at` | when the bar starts growing (default: one after another, `stagger` s apart from `@start` + 0.4). Grows over `grow` s (0.6) |
| `highlight` | `true` = yellow. `highlightAt`: turns yellow at that time |
| `valueText` | replaces the automatic label (`5,429`, `2.7 TO 5.6 KM`, `11.6 KM`) |
| `unit` | added after each automatic value, for example `" KM"` |
| `decimals` | default: as many as each number has |
| `min`, `max`, `ticks` (shot) | the axis; default from 0 to a round number above the largest value, about 4 to 6 ticks |
| `axisLabel` | small caption: above the axis on the left (bars), under the axis on the right (range) |
| `area` | the plot box `[x, y, w, h]` px. Defaults: bars `[330, 270, 1300, 560]`, range `[300, 250, 1340, 540]` (clear of the title) |
| `zoom`, `stars`, `background` | as fieldLines |
| `zoomFocus` | `[x, y]` px the push closes in on (default the plot box centre). Near the top (`[600, 150]`) the bars grow downward, away from the heading |
| `float` | markers sway up and down by this many px, each bar out of step (DC-02: 5); keeps a held chart moving |
| bar `marker` | a scale object over the bar: `{ "kind": "disc" | "mountain" | "trench", "color", "r" }`; a disc can take a real photo (`"image"`: a disc PNG with alpha), cloud bands (`"bands"`: colours top to bottom) and a ring (`"ring"`: its colour). Plain gradient marbles read as generic next to real planets |

Hold a chart at least 3.5 s after its last bar lands (lesson 8). Put sources in `note` or the description.

```json
{ "id": "W2 density", "type": "chart", "start": "second-0.3", "dissolveIn": 0.6, "kind": "bars", "axisLabel": "KG/M³",
  "title": { "text": "DENSITY", "at": "@start+0.2" },
  "bars": [
    { "name": "MERCURY", "value": 5429, "at": "second", "highlight": true },
    { "name": "VENUS", "value": 5243, "at": "second+0.3" },
    { "name": "EARTH", "value": 5513, "at": "second+0.6", "highlight": true },
    { "name": "MARS", "value": 3934, "at": "second+0.9" },
    { "name": "JUPITER", "value": 1326, "at": "second+1.2" },
    { "name": "SATURN", "value": 687, "at": "second+1.5" },
    { "name": "URANUS", "value": 1270, "at": "second+1.8" },
    { "name": "NEPTUNE", "value": 1638, "at": "second+2.1" } ] }
```

```json
{ "id": "S3 how much smaller", "type": "chart", "start": "agreeing-0.3", "dissolveIn": 0.6, "kind": "range", "unit": " KM",
  "axisLabel": "HOW MUCH MERCURY'S RADIUS SHRANK (KM)",
  "bars": [
    { "name": "WATTERS 2021", "min": 1, "max": 2, "at": "agreeing+0.3" },
    { "name": "LOVELESS AND KLIMCZAK 2025", "min": 2.7, "max": 5.6, "at": "agreeing+1.0" },
    { "name": "BYRNE ET AL. 2014 (AS CITED BY WATTERS)", "min": 4, "max": 7, "at": "agreeing+1.7" },
    { "name": "NISHIYAMA ET AL. 2026", "value": 11.6, "was": 8.3, "at": "twelve", "highlight": true } ],
  "note": "Ranges as published; the 2026 estimate was raised from 8.3 km" }
```

### black

Nothing on screen (the grain still runs). End an episode with one after the last line.

## 7. Check stills before any render

Never render the full video on the owner's PC. Stills only.

1. Bundle (reuse one folder, the disk is tight): from `studio`, `npx remotion bundle src/index.ts --out-dir=out/bundle_pilot`
2. Render key frames (frame = seconds x 24): `node scripts/render_stills.cjs out/bundle_pilot DC-Episode <outDir> 72,200,600 0.5 props/<ep>.shots.json`
3. Contact sheet: `python scripts/compare_stills.py --sheet <outDir>/sheet.png <outDir>`. Look at it. Check labels against the lessons in `GEMINI-RUNBOOK.md`.
4. A bad shot list stops at step 2 with a list of problems (unknown cue, unknown type, bad time, shots out of order). Fix and repeat.
5. Delete the stills when done. Keep the sheet.

To look around freely: `npx remotion studio src/index.ts --props=props/<ep>.shots.json` and open `DC-Episode`.

After any change to `studio/src/spacerace_engine/shots/`, prove the pilot still matches: render the same frames of `DC02-Pilot` and of `DC-Episode` with `props/dc02_pilot.shots.json`, then `python scripts/compare_stills.py <pilotDir> <episodeDir>`. Every frame should stay under about 2. (A deliberate new look in `MercuryGlobe.tsx` changes both the same way.)

## 8. Render on Colab

From the repo root:

```
python scripts/pack_remotion_colab_job.py --composition DC-Episode --props studio/props/<ep>.shots.json \
    --audio <final mix.wav> --output <EP>_r1.mp4 --zip <job.zip>
```

`--props` puts the shot list in the job, and adds every file the shot list names to the job by itself. Add `--assets <path under studio/public>` only for files it cannot see. Then follow runbook stage 10: upload the zip and `colab/remotion_render_job.py` to Drive, run it on a GPU runtime, download, unassign the runtime.

## 9. What still needs code

A new kind of picture (a new diagram, a new 3D object), a new map region, or a new planet look. Ask Claude to add a shot type or an option to the library; then it becomes data again.
