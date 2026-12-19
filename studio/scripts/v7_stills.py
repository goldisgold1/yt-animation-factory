"""Dizzy Cosmos v7 look: 2D and photo-card stills (style lock stage 3, PDF section 3 step 2), plus the side-by-side
sheets for step 3 (colour and black and white). Values come from STYLE_SHEET_v7_DRAFT.md (backdrops sampled from the
reference frames, 2026-12-19). Stills only; motion is built in Remotion later.

Usage: python studio/scripts/v7_stills.py <out_dir> <reference_frames_dir>
"""
from __future__ import annotations

import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H = 1920, 1080
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PLUTO = os.path.join(ROOT, "studio", "public", "spacerace_assets", "dc03_pluto")

# backdrop colours sampled from the reference frames (left, right)
BACK_2D = ((0x0A, 0x22, 0x36), (0x26, 0x44, 0x67))
BACK_CARD = ((0x13, 0x12, 0x17), (0x14, 0x20, 0x31))


def lerp(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def backdrop(cols, line_alpha):
    """Horizontal gradient, soft diagonal light planes, and a few thick glowing lines that fan out in perspective from a
    point below and left of the frame (round 2 fix after the step 3 comparison, 2026-12-19)."""
    g = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(g)
    for x in range(W):
        d.line([(x, 0), (x, H)], fill=lerp(cols[0], cols[1], (x / W) ** 1.3))
    planes = Image.new("L", (W, H), 0)
    pd = ImageDraw.Draw(planes)
    for k, a in ((0, 26), (1, 14), (2, 20)):
        x = 380 + k * 560
        pd.polygon([(x, H), (x + 360, H), (x + 1060, 0), (x + 700, 0)], fill=a)
    planes = planes.filter(ImageFilter.GaussianBlur(60))
    g = ImageChops.add(g, Image.merge("RGB", [planes.point(lambda v: v // 2), planes.point(lambda v: v * 2 // 3), planes]))
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).rectangle((0, 0, W, H), fill=255)
    ImageDraw.Draw(vig).ellipse((-W * 0.6, H * 0.45, W * 0.35, H * 1.6), fill=150)
    g = Image.composite(g, Image.new("RGB", (W, H), lerp(cols[0], (0, 0, 0), 0.4)), vig.filter(ImageFilter.GaussianBlur(160)))
    lines = Image.new("L", (W, H), 0)
    ld = ImageDraw.Draw(lines)
    # MEASURED from the reference (Hough lines, flat2d_filterwheel_voyager_2m12.png): perspective lines that converge
    # above and right of the frame, near (1.25 W, -1.2 H); shallow (about 28 deg) at the upper left, steep (67 to 77 deg)
    # on the right. Method changed after two wrong guesses (PDF section 3 step 3).
    vx, vy = 1.25 * W, -1.2 * H
    for k, xb in enumerate((-1.45, -0.95, -0.45, 0.05, 0.42, 0.66, 0.90)):
        bright = int(line_alpha * (0.45 + 0.55 * k / 6))
        ld.line([(vx, vy), (xb * W, H + 40)], fill=bright, width=6)
    glow = lines.filter(ImageFilter.GaussianBlur(9))
    tint = Image.new("RGB", (W, H), (226, 238, 252))
    g = Image.composite(tint, g, lines.filter(ImageFilter.GaussianBlur(1.2)))
    g = ImageChops.add(g, Image.merge("RGB", [glow.point(lambda v: v // 3), glow.point(lambda v: v // 2), glow.point(lambda v: v * 2 // 3)]))
    return g


def pluto_layers_2d():
    """Flat cross-section of Pluto (our topic) in the 2D main look. Round 2: the dark disc dominates, the layers sit
    inside it as a window with a brass-like rim and screws, glass-like highlight streaks, small detail (their filter wheel
    grammar), and the ice is a mid grey-blue so the black-and-white values match."""
    img = backdrop(BACK_2D, 235)
    cx, cy, r = W // 2, H // 2, int(H * 0.40)
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0x1A, 0x1A, 0x1C))
    rim = int(r * 0.80)
    d.ellipse((cx - rim, cy - rim, cx + rim, cy + rim), fill=(0xC8, 0xA0, 0x78))        # brass rim, like their filter rims
    shell = int(r * 0.72)
    d.ellipse((cx - shell, cy - shell, cx + shell, cy + shell), fill=(0x9F, 0xB3, 0xC4))  # ice shell, mid value
    ocean = int(r * 0.58)
    d.ellipse((cx - ocean, cy - ocean, cx + ocean, cy + ocean), fill=(0x2B, 0x8F, 0xB8))  # ocean, cyan accent
    core = int(r * 0.44)
    cg = Image.new("RGB", (2 * core, 2 * core))
    cd = ImageDraw.Draw(cg)
    for x in range(2 * core):
        t = abs(math.sin(math.pi * x / (2 * core) * 1.2))
        cd.line([(x, 0), (x, 2 * core)], fill=lerp((0x5A, 0x3E, 0x2A), (0x9C, 0x72, 0x4C), t))
    m = Image.new("L", (2 * core, 2 * core), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * core - 1, 2 * core - 1), fill=255)
    img.paste(cg, (cx - core, cy - core), m)
    for ang in (0, 120, 240):                                                          # three screws on the rim
        a = math.radians(ang + 30)
        sx, sy = cx + math.cos(a) * (rim - 14), cy + math.sin(a) * (rim - 14)
        d.ellipse((sx - 9, sy - 9, sx + 9, sy + 9), fill=(0x1A, 0x1A, 0x1C))
    hl = Image.new("L", (W, H), 0)                                                     # glass highlight streaks
    hd = ImageDraw.Draw(hl)
    hd.polygon([(cx - shell * 0.55, cy + shell * 0.9), (cx - shell * 0.35, cy + shell * 0.9),
                (cx + shell * 0.45, cy - shell * 0.9), (cx + shell * 0.25, cy - shell * 0.9)], fill=55)
    hd.polygon([(cx - shell * 0.15, cy + shell * 0.9), (cx - shell * 0.08, cy + shell * 0.9),
                (cx + shell * 0.72, cy - shell * 0.6), (cx + shell * 0.65, cy - shell * 0.65)], fill=35)
    win = Image.new("L", (W, H), 0)
    ImageDraw.Draw(win).ellipse((cx - shell, cy - shell, cx + shell, cy + shell), fill=255)
    hl = ImageChops.multiply(hl.filter(ImageFilter.GaussianBlur(6)), win)
    img = ImageChops.add(img, Image.merge("RGB", [hl] * 3))
    return img


def photo_card():
    """Real NASA photo as a flat card, about 75% of the height, no border, on the dark card backdrop."""
    img = backdrop(BACK_CARD, 215)
    p = Image.open(os.path.join(PLUTO, "PIA19952.jpg")).convert("RGB")
    pw, ph = p.size
    side = int(min(pw, ph) * 0.62)                                                      # the heart region, 4:3 card
    box = (int(pw * 0.18), int(ph * 0.26), int(pw * 0.18) + side, int(ph * 0.26) + int(side * 0.83))  # round 2: lit edge to edge
    card = p.crop(box)
    ch = int(H * 0.76)
    card = card.resize((int(ch * card.width / card.height), ch), Image.LANCZOS)
    img.paste(card, ((W - card.width) // 2, (H - ch) // 2))
    return img


def side_by_side(ref, ours, out, title_l, title_r):
    a = Image.open(ref).convert("RGB").resize((960, 540))
    b = ours.convert("RGB").resize((960, 540))
    s = Image.new("RGB", (1940, 1160), (20, 20, 20))
    s.paste(a, (0, 40)); s.paste(b, (980, 40))
    s.paste(ImageOps.grayscale(a).convert("RGB"), (0, 620)); s.paste(ImageOps.grayscale(b).convert("RGB"), (980, 620))
    f = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 22)
    q = ImageDraw.Draw(s)
    q.text((10, 8), title_l, fill="white", font=f); q.text((990, 8), title_r, fill="white", font=f)
    q.text((10, 588), "black and white (PDF section 3 step 3)", fill="white", font=f)
    s.save(out, quality=90)


if __name__ == "__main__":
    out, refs = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    a = pluto_layers_2d(); a.save(os.path.join(out, "step2_2d_pluto_layers.png"))
    side_by_side(os.path.join(refs, "flat2d_filterwheel_voyager_2m12.png"), a, os.path.join(out, "step3_2d.jpg"),
                 "REFERENCE: Primal Space, Voyager 2:12 (private study)", "OURS: Pluto layers, flat 2D, step 2 still")
    b = photo_card(); b.save(os.path.join(out, "step2_photocard_pluto.png"))
    side_by_side(os.path.join(refs, "photocard_voyager_1m57.png"), b, os.path.join(out, "step3_photocard.jpg"),
                 "REFERENCE: Primal Space, Voyager 1:57 (private study)", "OURS: Pluto photo card (NASA PIA19952), step 2 still")
    print("ok")


# ---- 3D finishing (space shots): navy haze behind, blurred dust in depth, render with transparent film on top ----
def space_backdrop(seed=4):
    import random
    random.seed(seed)
    g = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(g)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(4 + 4 * k), int(7 + 8 * k), int(14 + 16 * k)))   # round 2: darker base
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W * 0.45, -H * 0.15, W * 0.95, H * 0.55), fill=120)   # glow only behind the object
    glow = glow.filter(ImageFilter.GaussianBlur(260))
    g = ImageChops.add(g, Image.merge("RGB", [glow.point(lambda v: int(v * 0.10)), glow.point(lambda v: int(v * 0.32)),
                                             glow.point(lambda v: int(v * 0.70))]))

    def dust(n, rmin, rmax, blur, alpha):
        L = Image.new("L", (W, H), 0)
        dd = ImageDraw.Draw(L)
        for _ in range(n):
            x, y, r = random.uniform(0, W), random.uniform(0, H), random.uniform(rmin, rmax)
            dd.ellipse((x - r, y - r, x + r, y + r), fill=int(random.uniform(0.4, 1) * alpha))
        return L.filter(ImageFilter.GaussianBlur(blur))
    back = ImageChops.add(g, Image.merge("RGB", [dust(80, 1.5, 3, 1.2, 150)] * 3))
    back = ImageChops.add(back, Image.merge("RGB", [dust(22, 5, 9, 4, 60)] * 3))
    front = Image.merge("RGB", [dust(7, 14, 26, 12, 40)] * 3)
    return back, front


def finish_space(render_png, out_png, darken=1.0):
    from PIL import ImageEnhance
    fg = Image.open(render_png).convert("RGBA")
    if darken != 1.0:
        r, g, b, a = fg.split()
        rgb = ImageEnhance.Brightness(Image.merge("RGB", (r, g, b))).enhance(darken)
        fg = Image.merge("RGBA", (*rgb.split(), a))
    back, front = space_backdrop()
    back.paste(fg, (0, 0), fg)
    ImageChops.add(back, front).save(out_png)
    return Image.open(out_png)


def finish_space_motion(frames_dir, out_mp4, fps=24, seed=7):
    """Movement test finishing (style lock stage 3 step 4): haze behind, far dust drifting slowly (parallax), a few near
    dust streaks crossing fast with motion blur (the energy in their shots, round 5 correction), render on top.
    Encodes with the full FFmpeg build. Picture only."""
    import glob, random, subprocess, tempfile
    random.seed(seed)
    files = sorted(glob.glob(os.path.join(frames_dir, "fly_*.png")))
    n = len(files)
    back, _ = space_backdrop()
    far = [(random.uniform(0, W), random.uniform(0, H), random.uniform(1.5, 3)) for _ in range(140)]   # round 2: denser
    near = [(random.uniform(-200, W), random.uniform(0, H), random.uniform(2, 4), random.uniform(18, 34)) for _ in range(22)]   # round 2: denser, brighter
    tmp = tempfile.mkdtemp()
    for i, f in enumerate(files):
        t = i / max(1, n - 1)
        img = back.copy()
        L = Image.new("L", (W, H), 0); d = ImageDraw.Draw(L)
        for x, y, r in far:                                               # far dust: slow drift with the camera push
            xx = (x - 40 * t) % W; d.ellipse((xx - r, y - r, xx + r, y + r), fill=150)
        img = ImageChops.add(img, Image.merge("RGB", [L.filter(ImageFilter.GaussianBlur(1.2))] * 3))
        fg = Image.open(f).convert("RGBA")
        from PIL import ImageEnhance
        r_, g_, b_, a_ = fg.split()                                       # round 2: same colour correction as the still
        rgb = ImageEnhance.Color(Image.merge("RGB", (r_, g_, b_))).enhance(0.78)
        fg = Image.merge("RGBA", (*rgb.split(), a_)); img.paste(fg, (0, 0), fg)
        S = Image.new("L", (W, H), 0); sd = ImageDraw.Draw(S)
        for x, y, r, speed in near:                                       # near streaks: fast, blurred along the motion
            px = (x + speed * i) % (W + 400) - 200; py = y + speed * 0.35 * i % H
            sd.line([(px, py), (px - speed * 2.2, py - speed * 0.8)], fill=215, width=int(r))
        img = ImageChops.add(img, Image.merge("RGB", [S.filter(ImageFilter.GaussianBlur(3))] * 3))
        img.save(os.path.join(tmp, f"c_{i:04d}.png"))
    ff = r"C:/Users/Administrator/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-8.1.1-full_build/bin/ffmpeg.exe"
    subprocess.run([ff, "-v", "error", "-y", "-framerate", str(fps), "-i", os.path.join(tmp, "c_%04d.png"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-crf", "18", out_mp4], check=True)
    return out_mp4
