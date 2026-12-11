// ============================================================================
// DETERMINISTIC BOUNDING-BOX & LINE-SEGMENT COLLISION GUARD (ROOT LAYOUT ENGINE)
// Prevents text-on-prop, arrow-on-prop, and connector-line-through-text bugs
// AT RENDER TIME. Enforces >= 28px box air gap & >= 24px line-to-text clearance.
// ============================================================================

export interface LayoutBox {
  id: string;
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

export interface LayoutSegment {
  id: string;
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

export interface CollisionReport {
  a: string;
  b: string;
  gapPx: number;
  requiredGapPx: number;
}

export function boxGapPx(a: LayoutBox, b: LayoutBox): number {
  const dx = Math.max(b.x0 - a.x1, a.x0 - b.x1);
  const dy = Math.max(b.y0 - a.y1, a.y0 - b.y1);
  return Math.max(dx, dy);
}

export function rotatedPropBox(
  id: string,
  cx: number,
  cy: number,
  halfW: number,
  halfH: number,
  scale = 1,
  tiltRad = 0,
  extraTopPx = 0
): LayoutBox {
  const c = Math.abs(Math.cos(tiltRad));
  const s = Math.abs(Math.sin(tiltRad));
  const hw = (halfW * c + halfH * s) * scale;
  const hh = (halfW * s + halfH * c) * scale;
  return {
    id,
    x0: cx - hw,
    y0: cy - hh - extraTopPx * scale,
    x1: cx + hw,
    y1: cy + hh,
  };
}

/**
 * Cohen-Sutherland / Liang-Barsky check: returns true if segment (x0,y0)-(x1,y1)
 * enters or comes within `padPx` of `box`. Catches dashed connector lines slicing text!
 */
export function segmentIntersectsBox(seg: LayoutSegment, box: LayoutBox, padPx = 24): boolean {
  const minX = box.x0 - padPx;
  const maxX = box.x1 + padPx;
  const minY = box.y0 - padPx;
  const maxY = box.y1 + padPx;
  const dx = seg.x1 - seg.x0;
  const dy = seg.y1 - seg.y0;
  let t0 = 0;
  let t1 = 1;
  const p = [-dx, dx, -dy, dy];
  const q = [seg.x0 - minX, maxX - seg.x0, seg.y0 - minY, maxY - seg.y0];
  for (let i = 0; i < 4; i++) {
    if (Math.abs(p[i]) < 1e-9) {
      if (q[i] < 0) return false;
    } else {
      const t = q[i] / p[i];
      if (p[i] < 0) {
        if (t > t1) return false;
        if (t > t0) t0 = t;
      } else {
        if (t < t0) return false;
        if (t < t1) t1 = t;
      }
    }
  }
  return t0 <= t1;
}

export function findLayoutCollisions(boxes: LayoutBox[], minGapPx = 28): CollisionReport[] {
  const issues: CollisionReport[] = [];
  for (let i = 0; i < boxes.length; i++) {
    for (let j = i + 1; j < boxes.length; j++) {
      const gap = boxGapPx(boxes[i], boxes[j]);
      if (gap < minGapPx) {
        issues.push({
          a: boxes[i].id,
          b: boxes[j].id,
          gapPx: Math.round(gap),
          requiredGapPx: minGapPx,
        });
      }
    }
  }
  return issues;
}

/**
 * Hard render-time assertion: throws immediately inside Remotion if ANY two foreground
 * elements collide (< minGapPx) OR ANY connector/arrow line passes within `linePadPx` of text!
 */
export function assertSceneClearance(
  sceneName: string,
  boxes: LayoutBox[],
  segments: LayoutSegment[] = [],
  minGapPx = 28,
  linePadPx = 24
): void {
  const boxIssues = findLayoutCollisions(boxes, minGapPx);
  if (boxIssues.length > 0) {
    const first = boxIssues[0];
    throw new Error(
      `[LAYOUT COLLISION in ${sceneName}] '${first.a}' vs '${first.b}' gap=${first.gapPx}px < required ${first.requiredGapPx}px`
    );
  }
  for (const seg of segments) {
    for (const box of boxes) {
      if (segmentIntersectsBox(seg, box, linePadPx)) {
        throw new Error(
          `[LINE-THROUGH-TEXT COLLISION in ${sceneName}] line '${seg.id}' enters ${linePadPx}px safe zone of '${box.id}'`
        );
      }
    }
  }
}
