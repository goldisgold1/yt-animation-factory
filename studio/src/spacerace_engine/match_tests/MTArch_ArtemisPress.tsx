/**
 * PRIVATE MATCH TEST (Flodit PDF section 3 step 5, addendum A2, archival row). Never publish, never use in an episode.
 *
 * Rebuilds @TheSpaceRaceYT "NASA Could Win The Space Race This Month" (64ZgzunmPOU) 3:20.04 to 3:35.04
 * (reference frames 4801 to 5160 at 24 fps), shot for shot. Round 5: NASA public-domain footage only
 * (sources, NASA IDs and licences in C:\Users\Administrator\Videos\spacerace_study\mt_archival\NOTES.md, outside git).
 *   Shot 1, 0 to 169 (7.08 s): real-time Artemis II liftoff (NASA KSC, Banana Creek long-lens camera), full bleed,
 *     a per-frame crop window that holds the rocket where the reference holds it (nose drift measured on the
 *     reference) and compensates most of the source camera's zoom-out (K 0.8); credit line flush with the top edge;
 *     thin translucent dark strip along the bottom edge.
 *   Shot 2, 170 to 359 (7.92 s): hard cut to a locked-off podium shot (NASA KSC Artemis Acceleration news
 *     conference, 4K), full bleed, a fixed 1.35x reframe to the reference's chest-up framing, no overlay, no move.
 * Frame clock only (PDF section 14): every value is a function of useCurrentFrame() or a per-frame table.
 */
import React from 'react';
import { AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { LAUNCH_LEFT, LAUNCH_T0_FRAMES, LAUNCH_TOP, LAUNCH_ZOOM } from './MTArch_ArtemisPress_track';

const W = 1920;
const H = 1080;
const CUT = 170; // reference hard cut: frame 170 = 7.083 s
const TOTAL = 360;

// ---------- Shot 1: launch ----------
// Excerpt of NASA ID KSC-20260401-MH-AJN01-0001-Artemis_II_Isolated_Launch_Views-M19183 (~large.mp4, 1920x1080, 30 fps),
// source 1436.8 s to 1446.0 s (Banana Creek (LAUNCH) camera). Played in real time (30 fps conformed to 24).
const LAUNCH_SRC = 'spacerace_assets/mtarch/nasa_artemis2_launch_bananacreek.mp4';

// Light per-channel grade, sRGB: out = in * slope + intercept. Round 5: the NASA plate has a neutral
// grey late-afternoon sky (about 163, 163, 163); this cool lift puts it near the reference's hazy pale blue
// (165, 187, 210) while whites stay white.
// Round 5b (after Gemini): slope back to 1 for more contrast in the gantry and smoke, and the cast moved from
// lavender toward the reference's cyan-blue (more green and blue, red nearly untouched).
const LAUNCH_GRADE = { r: [1, 2 / 255], g: [1, 24 / 255], b: [1, 47 / 255], saturate: 1 };

// Credit line: reference "Video courtesy of China Central Television (CCTV)", plain white humanist sans,
// x-height about 14.5 px, baseline at y 21, centred, no box, no shadow, touching the top edge.
const CREDIT = 'Video courtesy of NASA Kennedy Space Center (KSC)';
const CREDIT_FONT = '"Segoe UI", "Open Sans", Arial, sans-serif';
const CREDIT_SIZE = 29;
const CREDIT_BASELINE = 21.2;

// Bottom strip: reference rows 1072 (50% black) and 1073 to 1079 (73% black) on the launch shot only.
const STRIP = [
  { y: 1072, h: 1, a: 0.5 },
  { y: 1073, h: 7, a: 0.73 },
];

// ---------- Shot 2: speaker ----------
// Round 6: excerpt of NASA ID KSC-20261023-VP-RTD01-001-ARTEMIS-ACCELERATION-CONFERENCE-PROGRAM-4k-M27955 (~orig.mp4,
// 3840x2160), source 486.7 s to 496.7 s, re-timed to 30 fps; we use 1.0 s to 8.92 s of the excerpt. NASA Administrator
// Jared Isaacman standing at a podium with a gooseneck mic, facing the camera, locked-off camera (backdrop drift
// under 0.2 px, MEASURED), flag and black drape on the left, a blue lunar-surface wall on the right.
const PODIUM_SRC = 'spacerace_assets/mtarch/nasa_artemis_acceleration_isaacman_podium_4k.mp4';
const PODIUM_START = 24; // 1.0 s into the excerpt
// Static reframe: the source is a waist-up podium shot (head about 336 px tall in 1080 terms, centre x about 940).
// A fixed 1.35x crop of the 4K frame (sharp, about 2844 source px wide) puts the head at about 454 px like the
// reference's 445 to 460. The source has little headroom, so the hair top lands about 60 px from the top (theirs 110).
const PODIUM_ZOOM = 1.35;
const PODIUM_LEFT = 251;
const PODIUM_TOP = 0;
// Speaker grade: gamma 1.25 keeps the face down, amplitudes near 1 keep the shirt white, a small cool floor keeps
// the blacks off zero (round 5c values, re-checked on this clip).
const PODIUM_GRADE = { gamma: 1.25, amp: [0.97, 0.98, 1], floor: [10 / 255, 10 / 255, 14 / 255], saturate: 1 };
// Backdrop qualifier (round 6): their wall behind the speaker is dark navy (luma about 16); this clip's lunar wall is
// bright blue (luma about 115). Strongly blue pixels (mask = clamp(K x (B minus R) minus C), softened) are scaled
// down to a dim navy; the suit, shirt, skin and the black drape are not blue enough to be touched.
const BACKDROP = { k: 6, c: 1.5, soft: 1.5, slope: 0.25 };
// Output-space sharpen on the launch plate: the crop is a 2x to 4.2x upscale of a 1080p feed.
const SHARPEN = 0.3;

type Grade = { r: number[]; g: number[]; b: number[]; saturate: number };
const GradeFilter: React.FC<{ id: string; grade: Grade }> = ({ id, grade }) => (
  <filter id={id} colorInterpolationFilters="sRGB" x="0" y="0" width="100%" height="100%">
    <feComponentTransfer>
      <feFuncR type="linear" slope={grade.r[0]} intercept={grade.r[1]} />
      <feFuncG type="linear" slope={grade.g[0]} intercept={grade.g[1]} />
      <feFuncB type="linear" slope={grade.b[0]} intercept={grade.b[1]} />
    </feComponentTransfer>
    <feColorMatrix type="saturate" values={String(grade.saturate)} />
  </filter>
);

const GradeDefs: React.FC = () => (
  <svg width={0} height={0} style={{ position: 'absolute' }}>
    <defs>
      <GradeFilter id="mtarchLaunchGrade" grade={LAUNCH_GRADE} />
      <filter id="mtarchPodiumGrade" colorInterpolationFilters="sRGB" x="0" y="0" width="100%" height="100%">
        <feColorMatrix
          in="SourceGraphic"
          type="matrix"
          values={`0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  ${-BACKDROP.k} 0 ${BACKDROP.k} 0 ${-BACKDROP.c}`}
          result="maskRaw"
        />
        <feGaussianBlur in="maskRaw" stdDeviation={BACKDROP.soft} result="mask" />
        <feComponentTransfer in="SourceGraphic" result="graded">
          <feFuncR type="gamma" amplitude={PODIUM_GRADE.amp[0]} exponent={PODIUM_GRADE.gamma} offset={PODIUM_GRADE.floor[0]} />
          <feFuncG type="gamma" amplitude={PODIUM_GRADE.amp[1]} exponent={PODIUM_GRADE.gamma} offset={PODIUM_GRADE.floor[1]} />
          <feFuncB type="gamma" amplitude={PODIUM_GRADE.amp[2]} exponent={PODIUM_GRADE.gamma} offset={PODIUM_GRADE.floor[2]} />
        </feComponentTransfer>
        <feComponentTransfer in="SourceGraphic" result="dim">
          <feFuncR type="linear" slope={BACKDROP.slope} intercept={0} />
          <feFuncG type="linear" slope={BACKDROP.slope} intercept={0} />
          <feFuncB type="linear" slope={BACKDROP.slope} intercept={0} />
        </feComponentTransfer>
        <feComposite in="dim" in2="mask" operator="in" result="dimMasked" />
        <feComposite in="dimMasked" in2="graded" operator="over" />
      </filter>
      <filter id="mtarchSharpen" colorInterpolationFilters="sRGB" x="0" y="0" width="100%" height="100%">
        <feConvolveMatrix
          order="3"
          preserveAlpha="true"
          kernelMatrix={`0 ${-SHARPEN} 0 ${-SHARPEN} ${1 + 4 * SHARPEN} ${-SHARPEN} 0 ${-SHARPEN} 0`}
        />
      </filter>
    </defs>
  </svg>
);

const CroppedVideo: React.FC<{ src: string; startFrom: number; zoom: number; left: number; top: number; filter: string }> = ({
  src,
  startFrom,
  zoom,
  left,
  top,
  filter,
}) => (
  <div
    style={{
      position: 'absolute',
      left: 0,
      top: 0,
      width: W,
      height: H,
      transformOrigin: '0 0',
      transform: `scale(${zoom}) translate(${-left}px, ${-top}px)`,
      filter,
    }}
  >
    <OffthreadVideo src={staticFile(src)} startFrom={startFrom} muted style={{ width: W, height: H, display: 'block' }} />
  </div>
);

const LaunchShot: React.FC = () => {
  const f = Math.min(CUT - 1, Math.max(0, useCurrentFrame()));
  return (
    <AbsoluteFill style={{ backgroundColor: '#000', overflow: 'hidden' }}>
      <div style={{ position: 'absolute', inset: 0, filter: 'url(#mtarchSharpen)' }}>
        <CroppedVideo
          src={LAUNCH_SRC}
          startFrom={LAUNCH_T0_FRAMES}
          zoom={LAUNCH_ZOOM[f]}
          left={LAUNCH_LEFT[f]}
          top={LAUNCH_TOP[f]}
          filter="url(#mtarchLaunchGrade)"
        />
      </div>
      <svg width={W} height={H} style={{ position: 'absolute', left: 0, top: 0 }}>
        <text x={W / 2} y={CREDIT_BASELINE} textAnchor="middle" fill="#FFFFFF" fontFamily={CREDIT_FONT} fontSize={CREDIT_SIZE} fontWeight={400}>
          {CREDIT}
        </text>
        {STRIP.map((s) => (
          <rect key={s.y} x={0} y={s.y} width={W} height={s.h} fill={`rgba(0,0,0,${s.a})`} />
        ))}
      </svg>
    </AbsoluteFill>
  );
};

const PodiumShot: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: '#000', overflow: 'hidden' }}>
    <CroppedVideo
      src={PODIUM_SRC}
      startFrom={PODIUM_START}
      zoom={PODIUM_ZOOM}
      left={PODIUM_LEFT}
      top={PODIUM_TOP}
      filter="url(#mtarchPodiumGrade)"
    />
  </AbsoluteFill>
);

export const MTArch_ArtemisPress: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    <GradeDefs />
    <Sequence from={0} durationInFrames={CUT} name="Launch (NASA Artemis II, Banana Creek)">
      <LaunchShot />
    </Sequence>
    <Sequence from={CUT} durationInFrames={TOTAL - CUT} name="Speaker (NASA Artemis Acceleration news conference)">
      <PodiumShot />
    </Sequence>
  </AbsoluteFill>
);
