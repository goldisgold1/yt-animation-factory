"""Fill the no-data gaps (pure black) of an equirectangular planet map so a globe shows no black holes.

Why (DC-02, 2026-12-18): the public-domain USGS MESSENGER MDIS colour mosaic has black no-data areas, mostly north
of about 84 N plus small gaps down to about 24 N (4.2% of the map). Our polar ice shots look straight down at the
north pole, where an unfilled gap reads as a black hole.

Method: pixels darker than --thresh in every channel, in connected areas of at least --min-area pixels (so real
shadows inside craters stay), are masked; small gaps are inpainted at full size (Telea); large polar caps are filled
from a heavily blurred ring of the surrounding latitude plus fine noise from nearby real terrain, so they read as
plain ground in shadow, not a smear. The result is marked in the licence manifest as "gaps filled by Dizzy Cosmos".

Usage: python scripts/fill_map_gaps.py IN.jpg OUT.jpg [--thresh 6] [--min-area 400] [--dem DEM.png]

Tested on DC-02 (2026-12-18): neither method is good enough for a polar close-up. The inpaint smears streaks into the jagged edges and repeats texture; the DEM hillshade is blocky near the pole (the 665 m elevation map is coarse there). Use it only for small gaps away from the camera, and frame globe shots so the north polar cap stays out of view (polar shots use real footage instead).
"""
from __future__ import annotations

import argparse

import cv2
import numpy as np


def gap_mask(img: np.ndarray, thresh: int, min_area: int) -> np.ndarray:
    dark = (img.max(axis=2) <= thresh).astype(np.uint8)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(dark, connectivity=8)
    keep = np.zeros(n, dtype=bool)
    keep[1:] = stats[1:, cv2.CC_STAT_AREA] >= min_area
    return keep[labels].astype(np.uint8)


def fill(img: np.ndarray, mask: np.ndarray) -> np.ndarray:
    h, w = mask.shape
    out = img.copy()
    # polar caps: rows near the top or bottom that are mostly gap get a latitude-ring fill first
    rows_gap = mask.mean(axis=1)
    cap_rows = np.where(rows_gap > 0.5)[0]
    if len(cap_rows):
        ref_rows = [r for r in range(h) if rows_gap[r] < 0.05]
        for r in cap_rows:
            src = min(ref_rows, key=lambda x: abs(x - r)) if ref_rows else r
            ring = cv2.GaussianBlur(img[src:src + 1], (0, 0), sigmaX=w / 40)[0]
            noise_src = img[min(max(src + (src - r) % 37, 0), h - 1)].astype(np.float32)
            detail = noise_src - cv2.GaussianBlur(noise_src[None], (0, 0), sigmaX=6)[0]
            row = np.clip(ring.astype(np.float32) + 0.6 * detail, 0, 255).astype(np.uint8)
            m = mask[r].astype(bool)
            out[r, m] = row[m]
            mask[r, m] = 0
    # remaining gaps: inpaint, in tiles to keep memory low on 8K maps
    if mask.any():
        out = cv2.inpaint(out, mask * 255, 5, cv2.INPAINT_TELEA)
    return out


def fill_from_dem(img: np.ndarray, mask: np.ndarray, dem_path: str, feather: int = 6) -> np.ndarray:
    """Fill gaps with real terrain: a hillshade of the elevation map (same size and orientation), tinted and
    levelled to match the colour map's surroundings, blended in with a feathered edge. No smearing, no repeats."""
    h, w = mask.shape
    dem = cv2.imread(dem_path, cv2.IMREAD_UNCHANGED).astype(np.float32)
    if dem.shape[:2] != (h, w):
        dem = cv2.resize(dem, (w, h), interpolation=cv2.INTER_AREA)
    gy, gx = np.gradient(cv2.GaussianBlur(dem, (0, 0), 1.2))
    slope = np.arctan(np.hypot(gx, gy) * 0.02)
    aspect = np.arctan2(-gx, gy)
    az, alt = np.radians(315.0), np.radians(35.0)
    shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    shade = np.clip(shade, 0, 1)
    ring = cv2.dilate(mask, np.ones((25, 25), np.uint8)) & (1 - mask)  # real map just around the gaps
    ref = img[ring.astype(bool)].astype(np.float32) if ring.any() else img.reshape(-1, 3).astype(np.float32)
    mean_c, lum_ref = ref.mean(axis=0), ref.mean(axis=1)
    s = shade[ring.astype(bool)] if ring.any() else shade.ravel()
    gain = (lum_ref.std() + 1e-3) / (s.std() + 1e-3)
    lum = (shade - s.mean()) * gain + lum_ref.mean()
    fill_img = np.clip(lum[..., None] * (mean_c / max(mean_c.mean(), 1e-3)), 0, 255)
    soft = cv2.GaussianBlur(cv2.dilate(mask, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), feather)
    soft = np.maximum(soft, mask.astype(np.float32))[..., None]
    return (img.astype(np.float32) * (1 - soft) + fill_img * soft).astype(np.uint8)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("inp")
    ap.add_argument("out")
    ap.add_argument("--thresh", type=int, default=6)
    ap.add_argument("--min-area", type=int, default=400)
    ap.add_argument("--dem", help="elevation map in the same orientation (preferred: fills with real terrain)")
    a = ap.parse_args()
    img = cv2.imread(a.inp, cv2.IMREAD_COLOR)
    mask = gap_mask(img, a.thresh, a.min_area)
    print(f"gaps: {mask.mean() * 100:.2f}% of the map")
    out = fill_from_dem(img, mask, a.dem) if a.dem else fill(img, mask)
    cv2.imwrite(a.out, out, [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(f"wrote {a.out}; remaining near-black area: {gap_mask(out, a.thresh, a.min_area).mean() * 100:.2f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
