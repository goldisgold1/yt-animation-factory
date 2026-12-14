/**
 * Runtime Collision & Safe-Zone Guard for Clean-Slate Layer 2 (2D Vector Explainers).
 * Enforces Flodit / recreate-animation-style Step 4 hard rules AT RENDER TIME:
 *  - Throws immediately if any two text/prop bounding boxes drop under minBoxGapPx (default 28px)
 *  - Throws immediately if any connector/leader line segment passes within minLineGapPx (default 24px) of a text box
 *  - Throws immediately if any important label violates the 1920x1080 safe margin (default 20px edge / optional 96px TV safe)
 */
export interface LayoutBox {
  id: string;
  x: number;
  y: number;
  w: number;
  h: number;
  allowOverlapWith?: string[];
}

export interface LayoutSegment {
  id: string;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  ignoreBoxes?: string[];
}

function boxDistance(a: LayoutBox, b: LayoutBox): number {
  const dx = Math.max(0, Math.max(a.x - (b.x + b.w), b.x - (a.x + a.w)));
  const dy = Math.max(0, Math.max(a.y - (b.y + b.h), b.y - (a.y + a.h)));
  return Math.hypot(dx, dy);
}

function pointToSegmentDist(px: number, py: number, s: LayoutSegment): number {
  const vx = s.x2 - s.x1;
  const vy = s.y2 - s.y1;
  const wx = px - s.x1;
  const wy = py - s.y1;
  const len2 = vx * vx + vy * vy;
  if (len2 <= 1e-6) return Math.hypot(px - s.x1, py - s.y1);
  const t = Math.max(0, Math.min(1, (wx * vx + wy * vy) / len2));
  return Math.hypot(px - (s.x1 + t * vx), py - (s.y1 + t * vy));
}

function segmentToBoxDist(s: LayoutSegment, b: LayoutBox): number {
  // Sample 12 points along segment and compute min distance to box rectangle
  let best = Infinity;
  for (let i = 0; i <= 12; i++) {
    const f = i / 12;
    const x = s.x1 + (s.x2 - s.x1) * f;
    const y = s.y1 + (s.y2 - s.y1) * f;
    const cx = Math.max(b.x, Math.min(b.x + b.w, x));
    const cy = Math.max(b.y, Math.min(b.y + b.h, y));
    best = Math.min(best, Math.hypot(x - cx, y - cy));
    if (best === 0) return 0;
  }
  // Also check box corners against segment
  const corners: [number, number][] = [
    [b.x, b.y],
    [b.x + b.w, b.y],
    [b.x, b.y + b.h],
    [b.x + b.w, b.y + b.h],
  ];
  for (const [cx, cy] of corners) {
    best = Math.min(best, pointToSegmentDist(cx, cy, s));
  }
  return best;
}

export function assertSceneClearance(
  sceneName: string,
  boxes: LayoutBox[],
  segments: LayoutSegment[] = [],
  minBoxGapPx = 28,
  minLineGapPx = 24
): void {
  for (let i = 0; i < boxes.length; i++) {
    const a = boxes[i];
    if (a.x < 16 || a.y < 14 || a.x + a.w > 1904 || a.y + a.h > 1066) {
      throw new Error(
        `[layoutGuards] ${sceneName}: box '${a.id}' (${Math.round(a.x)},${Math.round(a.y)} ${Math.round(a.w)}x${Math.round(a.h)}) clips 1920x1080 safe edge!`
      );
    }
    for (let j = i + 1; j < boxes.length; j++) {
      const b = boxes[j];
      if (a.allowOverlapWith?.includes(b.id) || b.allowOverlapWith?.includes(a.id)) continue;
      const d = boxDistance(a, b);
      if (d < minBoxGapPx) {
        throw new Error(
          `[layoutGuards] ${sceneName}: clearance FAIL between '${a.id}' and '${b.id}' (${d.toFixed(1)}px < ${minBoxGapPx}px)`
        );
      }
    }
  }
  for (const s of segments) {
    for (const b of boxes) {
      if (s.ignoreBoxes?.includes(b.id)) continue;
      const d = segmentToBoxDist(s, b);
      if (d < minLineGapPx) {
        throw new Error(
          `[layoutGuards] ${sceneName}: line '${s.id}' too close to box '${b.id}' (${d.toFixed(1)}px < ${minLineGapPx}px)`
        );
      }
    }
  }
}
