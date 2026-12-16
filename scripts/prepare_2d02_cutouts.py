"""Prepare 0px-padded orthographic 3D-shaded aerospace cutouts for V2D02_SizeAndPhysics.

Outputs in studio/public/spacerace_assets/cutouts_2d02/:
  - blue_moon_mk1_tight.png          (3.0M x 8.0M)
  - lunar_starship_hls_9m_tight.png  (9.0M x 50.0M sleek cylinder)
  - apex_cargo_4_5m_tight.png        (4.5M x 2.0M from apex_cargo_raw.png)
  - nova_c_1_6m_tight.png            (1.6M x 4.3M from nova_c_raw.png)
"""
from __future__ import annotations

import os
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

REPO = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO / "studio" / "public" / "spacerace_assets"
OUT_DIR = ASSETS_DIR / "cutouts_2d02"


def tight_alpha_trim(im: Image.Image, alpha_thresh: int = 12) -> Image.Image:
    im = im.convert("RGBA")
    arr = np.array(im)
    mask = arr[:, :, 3] > alpha_thresh
    ys, xs = np.where(mask)
    if len(xs) == 0 or len(ys) == 0:
        raise ValueError("Image has no opaque pixels")
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    y0, y1 = int(ys.min()), int(ys.max()) + 1
    return im.crop((x0, y0, x1, y1))


def build_blue_moon() -> Path:
    src = ASSETS_DIR / "blue_moon_mk1_3d.png"
    dst = OUT_DIR / "blue_moon_mk1_tight.png"
    im = tight_alpha_trim(Image.open(src), alpha_thresh=15)
    im.save(dst)
    print(f"[OK] {dst.name}: {im.size} (aspect w/h={im.size[0]/im.size[1]:.3f})")
    return dst


def build_lunar_starship() -> Path:
    """Create sleek 9M x 50M cylindrical HLS cutout from lunar_starship_hls_3d.png.

    Strips splayed spider legs outside the 9M cylindrical wall (x=162..384)
    and replaces the lower splayed zone with a clean recessed landing-bay skirt
    sampled from the spacecraft's own white cylindrical lighting profile.
    """
    src = ASSETS_DIR / "lunar_starship_hls_3d.png"
    dst = OUT_DIR / "lunar_starship_hls_9m_tight.png"
    im = Image.open(src).convert("RGBA")
    arr = np.array(im)

    # Measure cylindrical body bounds in clean mid-hull rows y=600..900
    cyl_rows = arr[600:900, :, 3] > 20
    xs_cyl = np.where(cyl_rows.any(axis=0))[0]
    x_left, x_right = int(xs_cyl.min()), int(xs_cyl.max())  # ~162..384 (223px)
    cyl_w = x_right - x_left + 1

    # Crop horizontally to cylinder (+ 1px AA margin), keeping top nose to y=1040
    # Wait: keep thruster ring at y~500..550 trimmed flush to cylinder wall for sleek 9M profile
    crop_x0 = x_left
    crop_x1 = x_right + 1
    # Find top opaque row inside cylinder
    top_ys = np.where(arr[:, crop_x0:crop_x1, 3] > 15)[0]
    y_top = int(top_ys.min())

    # Clean hull slice from y_top down to y=960 (just above leg flare), upscaled 3x for razor-smooth 8M close-up
    y_flare = 960
    upper_im = Image.fromarray(arr[y_top:y_flare, crop_x0:crop_x1], mode="RGBA")
    hi_w = cyl_w * 3  # 672px wide -> zero stair-stepping even at 810px in 8M close-up!
    hi_upper_h = upper_im.size[1] * 3
    upper = np.array(upper_im.resize((hi_w, hi_upper_h), Image.Resampling.LANCZOS), dtype=np.float32)

    # Target total height for exact 9:50 aspect -> h = round(hi_w * 50 / 9)
    target_h = int(round(hi_w * 50.0 / 9.0))
    lower_h = max(480, target_h - upper.shape[0])

    # Build lower cylindrical skirt seamlessly continuing the exact horizontal shading of upper bottom band
    ref_band = upper[-120:-24].mean(axis=0)  # (hi_w, 4)
    lower = np.tile(ref_band[None, :, :], (lower_h, 1, 1)).astype(np.float32)

    # Smooth vertical feather at the seam (first 48 rows) so zero horizontal step shows
    seam_ref = upper[-1].astype(np.float32)
    for row_i in range(min(48, lower_h)):
        w_blend = row_i / 48.0
        lower[row_i, :, :3] = seam_ref[:, :3] * (1.0 - w_blend) + lower[row_i, :, :3] * w_blend

    yy = np.linspace(0.0, 1.0, lower_h)[:, None]
    xx = np.linspace(0.0, 1.0, hi_w)[None, :]

    # Gentle cylindrical falloff toward base
    lower[:, :, :3] *= (1.0 - 0.05 * yy[:, :, None])

    # Subtle weld ring at 20% down lower skirt
    ring_y = int(lower_h * 0.20)
    lower[ring_y : ring_y + 4, :, :3] *= 0.89

    # Smooth anti-aliased arched recessed dark landing-leg bays matching Space Race Still 12
    for bx0, bx1 in [(0.04, 0.20), (0.80, 0.96)]:
        bc = 0.5 * (bx0 + bx1)
        br = 0.5 * (bx1 - bx0)
        ux = (xx - bc) / br  # -1..1 across bay width
        arch_y = 0.42 + 0.14 * (1.0 - np.sqrt(np.clip(1.0 - np.clip(ux * ux, 0.0, 1.0), 0.0, 1.0)))
        # Smooth subpixel signed-distance alpha mask (0 outside, 1 inside)
        side_mask = np.clip((1.0 - np.abs(ux)) * 28.0, 0.0, 1.0)
        top_mask = np.clip((yy - arch_y) * 90.0, 0.0, 1.0)
        bot_mask = np.clip((0.988 - yy) * 140.0, 0.0, 1.0)
        bay_alpha = side_mask * top_mask * bot_mask

        # Soft white outer fairing highlight shoulder around bay
        bevel_side = np.clip((1.24 - np.abs(ux)) * 12.0, 0.0, 1.0)
        bevel_top = np.clip((yy - (arch_y - 0.07)) * 25.0, 0.0, 1.0)
        bevel_alpha = bevel_side * bevel_top * bot_mask * (1.0 - bay_alpha)
        lower[:, :, :3] = np.clip(lower[:, :, :3] * (1.0 + 0.045 * bevel_alpha[:, :, None]), 0, 255)

        # Recessed dark cavity with curved metallic strut highlight inside
        cavity_shade = 0.14 + 0.26 * np.exp(-((ux - 0.12) ** 2) / 0.18) * (0.65 + 0.35 * yy)
        target_r = lower[:, :, 0] * cavity_shade
        target_g = lower[:, :, 1] * cavity_shade
        target_b = lower[:, :, 2] * (cavity_shade + 0.025)
        lower[:, :, 0] = lower[:, :, 0] * (1.0 - bay_alpha) + target_r * bay_alpha
        lower[:, :, 1] = lower[:, :, 1] * (1.0 - bay_alpha) + target_g * bay_alpha
        lower[:, :, 2] = lower[:, :, 2] * (1.0 - bay_alpha) + target_b * bay_alpha

    # Subtle dark metallic base shadow at bottom 1.5%
    rim_y = int(lower_h * 0.985)
    lower[rim_y:, :, :3] *= 0.48
    lower[:, :, 3] = 255.0

    combined = np.concatenate([upper.astype(np.float32), lower], axis=0)
    combined = np.clip(combined, 0, 255).astype(np.uint8)
    out_im = tight_alpha_trim(Image.fromarray(combined, mode="RGBA"), alpha_thresh=15)
    out_im.save(dst)
    print(f"[OK] {dst.name}: {out_im.size} (aspect w/h={out_im.size[0]/out_im.size[1]:.3f}, target 9/50=0.180)")
    return dst


def cutout_from_solid_bg(raw_path: Path, dst_path: Path, bg_tol: int = 34) -> Path:
    """Chroma-magenta key + edge-despill OR border flood-fill for white studio renders."""
    im = Image.open(raw_path).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape

    # Sample background color from the 4 corners
    corners = np.array([
        arr[0, 0, :3],
        arr[0, w - 1, :3],
        arr[h - 1, 0, :3],
        arr[h - 1, w - 1, :3],
    ], dtype=np.float32)
    bg_rgb = np.median(corners, axis=0)
    is_magenta_bg = (bg_rgb[0] > 180) and (bg_rgb[2] > 180) and (bg_rgb[1] < 80)

    if is_magenta_bg:
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        # Magenta dominance metric: high on #FF00FF and anti-aliased pink edge pixels, ~0 on neutral grey/white/chrome
        mag = np.minimum(r, b) - g
        # Full key for strong magenta (both exterior and enclosed holes like grid fins!)
        # Smooth ramp between mag=28 (opaque) and mag=115 (fully transparent)
        alpha_arr = np.clip((115.0 - mag) / (115.0 - 28.0) * 255.0, 0.0, 255.0)
        # Also kill any pixel very close to bg_rgb
        diff = np.sqrt(((arr[:, :, :3] - bg_rgb[None, None, :]) ** 2).sum(axis=2))
        alpha_arr = np.where(diff < 75.0, 0.0, alpha_arr)

        # Dilate transparency mask by 3px to target edge-despill strictly on fringe pixels
        trans = alpha_arr < 245.0
        edge_zone = trans.copy()
        for _ in range(3):
            dil = edge_zone.copy()
            dil[1:, :] |= edge_zone[:-1, :]
            dil[:-1, :] |= edge_zone[1:, :]
            dil[:, 1:] |= edge_zone[:, :-1]
            dil[:, :-1] |= edge_zone[:, 1:]
            edge_zone = dil

        # Magenta edge-despill: neutralize residual pink cast on boundary pixels into clean neutral white/chrome
        out_rgb = arr[:, :, :3].copy()
        spill = edge_zone & (mag > 4.0)
        despill_cap = g + 2.0
        out_rgb[:, :, 0] = np.where(spill, np.minimum(r, despill_cap), r)
        out_rgb[:, :, 2] = np.where(spill, np.minimum(b, despill_cap), b)

        out_arr = np.zeros((h, w, 4), dtype=np.uint8)
        out_arr[:, :, :3] = np.clip(out_rgb, 0, 255).astype(np.uint8)
        out_arr[:, :, 3] = np.clip(alpha_arr, 0, 255).astype(np.uint8)
        out_im = tight_alpha_trim(Image.fromarray(out_arr, mode="RGBA"), alpha_thresh=24)
        out_im.save(dst_path)
        print(f"[OK-CHROMA] {dst_path.name}: {out_im.size} (aspect w/h={out_im.size[0]/out_im.size[1]:.3f})")
        return dst_path

    # Border flood-fill for pure white background
    diff = np.sqrt(((arr[:, :, :3] - bg_rgb[None, None, :]) ** 2).sum(axis=2))
    is_bg_cand = diff < bg_tol

    visited = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_bg_cand[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg_cand[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg_cand[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    alpha_arr = np.where(visited, 0.0, 255.0).astype(np.float32)
    near_bg = (diff < bg_tol * 1.8) & (~visited)
    bg_dilated = np.zeros_like(visited)
    bg_dilated[1:, :] |= visited[:-1, :]
    bg_dilated[:-1, :] |= visited[1:, :]
    bg_dilated[:, 1:] |= visited[:, :-1]
    bg_dilated[:, :-1] |= visited[:, 1:]

    edge_blend = bg_dilated & near_bg
    alpha_arr[edge_blend] = np.clip((diff[edge_blend] - bg_tol * 0.6) / (bg_tol * 1.2) * 255.0, 0, 255)

    out_arr = np.array(im, dtype=np.uint8)
    out_arr[:, :, 3] = alpha_arr.astype(np.uint8)
    out_im = tight_alpha_trim(Image.fromarray(out_arr, mode="RGBA"), alpha_thresh=18)
    out_im.save(dst_path)
    print(f"[OK] {dst_path.name}: {out_im.size} (aspect w/h={out_im.size[0]/out_im.size[1]:.3f})")
    return dst_path


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    build_blue_moon()

    starship_raw = OUT_DIR / "lunar_starship_hls_raw.png"
    if starship_raw.exists():
        cutout_from_solid_bg(starship_raw, OUT_DIR / "lunar_starship_hls_9m_tight.png")
    else:
        print(f"[WAIT] Missing raw image: {starship_raw} (keeping existing cutout)")

    for raw_name, dst_name in [
        ("apex_cargo_raw.png", "apex_cargo_4_5m_tight.png"),
        ("nova_c_raw.png", "nova_c_1_6m_tight.png"),
        ("super_heavy_booster_raw.png", "super_heavy_booster_tight.png"),
    ]:
        raw_p = OUT_DIR / raw_name
        dst_p = OUT_DIR / dst_name
        if raw_p.exists():
            cutout_from_solid_bg(raw_p, dst_p)
        else:
            print(f"[WAIT] Missing raw image: {raw_p}")


if __name__ == "__main__":
    main()
