// ============================================================================
// DETERMINISTIC BOUNDING-BOX & AIR-GAP COLLISION GUARD (ROOT LAYOUT ENGINE)
// Prevents text-on-prop, arrow-on-prop, and multi-line wrap collisions BEFORE
// rendering any frame. Enforces >= 28px clean air gap (matching Carter Studios).
// ============================================================================

export interface LayoutBox {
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

/**
 * Signed axis-aligned separation gap between two bounding boxes.
 * Negative = overlapping pixels; Positive = clear air gap in pixels.
 */
export function boxGapPx(a: LayoutBox, b: LayoutBox): number {
  const dx = Math.max(b.x0 - a.x1, a.x0 - b.x1);
  const dy = Math.max(b.y0 - a.y1, a.y0 - b.y1);
  if (dx < 0 && dy < 0) {
    // True overlap: return negative penetration depth
    return Math.max(dx, dy);
  }
  return Math.max(dx, dy);
}

/**
 * Build an accurate bounding box for a rotated/scaled prop centered at (cx, cy).
 */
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
 * Check all pairs of active foreground elements on a frame.
 * Returns any pair closer than `minGapPx` (default 28px air gap).
 */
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
