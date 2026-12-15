import json
import os
import random
import urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO_ROOT = Path(r"C:\Users\Administrator\.gemini\antigravity\scratch\yt-animation-factory")
ARTIFACT_DIR = Path(r"C:\Users\Administrator\.gemini\antigravity\brain\b72e0a9d-13da-4d2e-bed7-fc2f70f5dad0")
PROJ_THUMBS = REPO_ROOT / "niches" / "dizzy-cosmos" / "projects" / "DC-01-europa-beneath-ice" / "thumbnails"
PROJ_THUMBS.mkdir(parents=True, exist_ok=True)
COMP_CACHE = ARTIFACT_DIR / "scratch" / "gate_a_comp_thumbs"
COMP_CACHE.mkdir(parents=True, exist_ok=True)

BASE_A = ARTIFACT_DIR / "europa_jupiter_imax_thumbnail_base_1797335825052.jpg"
BASE_B = ARTIFACT_DIR / "europa_cutaway_thumbnail_base_1797335825696.jpg"
BASE_C = ARTIFACT_DIR / "europa_orbital_thumbnail_base_1797335840495.jpg"

FONT_CANDIDATES_DISPLAY = [
    r"C:\Windows\Fonts\impact.ttf",
    r"C:\Windows\Fonts\ariblk.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\segoeuib.ttf",
]
FONT_CANDIDATES_UI = [
    r"C:\Windows\Fonts\segoeuib.ttf",
    r"C:\Windows\Fonts\arialbd.ttf",
]
FONT_CANDIDATES_UI_REG = [
    r"C:\Windows\Fonts\segoeui.ttf",
    r"C:\Windows\Fonts\arial.ttf",
]


def load_font(candidates, size):
    for fp in candidates:
        if os.path.exists(fp):
            return ImageFont.truetype(fp, size)
    return ImageFont.load_default()


def draw_text_with_shadow(img, xy, text, font, fill, shadow_alpha=200, blur=10, offset=(0, 8)):
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.text((xy[0] + offset[0], xy[1] + offset[1]), text, font=font, fill=(0, 0, 0, shadow_alpha))
    shadow = shadow.filter(ImageFilter.GaussianBlur(blur))
    out = Image.alpha_composite(img.convert("RGBA"), shadow)
    draw = ImageDraw.Draw(out)
    draw.text(xy, text, font=font, fill=fill)
    return out


def add_corner_mark(img, text="@DizzyCosmos"):
    w, h = img.size
    font = load_font(FONT_CANDIDATES_UI, max(20, int(h * 0.025)))
    return draw_text_with_shadow(
        img,
        (int(w * 0.032), int(h * 0.935)),
        text,
        font,
        fill=(255, 255, 255, 190),
        shadow_alpha=210,
        blur=4,
        offset=(0, 2),
    )


def build_thumb_a():
    img = Image.open(BASE_A).convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    f_big = load_font(FONT_CANDIDATES_DISPLAY, 215)
    # Place stacked "DEEP" / "OCEAN" in upper-left pure black void
    img = draw_text_with_shadow(img, (92, 86), "DEEP", f_big, fill=(255, 255, 255, 255), blur=14, offset=(0, 10))
    img = draw_text_with_shadow(img, (92, 295), "OCEAN", f_big, fill=(255, 184, 0, 255), blur=14, offset=(0, 10))
    img = add_corner_mark(img)
    out = img.convert("RGB")
    for dst in [PROJ_THUMBS / "DC01_Thumb_A_Monument.jpg", ARTIFACT_DIR / "DC01_Thumb_A_Monument.jpg"]:
        out.save(dst, quality=95)
    return out


def build_thumb_b():
    img = Image.open(BASE_B).convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    f_num = load_font(FONT_CANDIDATES_DISPLAY, 225)
    f_sub = load_font(FONT_CANDIDATES_DISPLAY, 195)
    # Place stacked "100 KM" / "DEEP" in left pure black space void
    img = draw_text_with_shadow(img, (96, 265), "100 KM", f_num, fill=(255, 184, 0, 255), blur=14, offset=(0, 10))
    img = draw_text_with_shadow(img, (96, 495), "DEEP", f_sub, fill=(255, 255, 255, 255), blur=14, offset=(0, 10))
    img = add_corner_mark(img)
    out = img.convert("RGB")
    for dst in [PROJ_THUMBS / "DC01_Thumb_B_AnomalyScale.jpg", ARTIFACT_DIR / "DC01_Thumb_B_AnomalyScale.jpg"]:
        out.save(dst, quality=95)
    return out


def build_thumb_c():
    img = Image.open(BASE_C).convert("RGBA").resize((1920, 1080), Image.Resampling.LANCZOS)
    f_big = load_font(FONT_CANDIDATES_DISPLAY, 210)
    # Place stark single word "ALIVE?" in lower-left pure black void leaving luminous plume untouched
    img = draw_text_with_shadow(img, (92, 625), "ALIVE?", f_big, fill=(255, 255, 255, 255), blur=14, offset=(0, 10))
    img = add_corner_mark(img)
    out = img.convert("RGB")
    for dst in [PROJ_THUMBS / "DC01_Thumb_C_StarkMystery.jpg", ARTIFACT_DIR / "DC01_Thumb_C_StarkMystery.jpg"]:
        out.save(dst, quality=95)
    return out


def fetch_comp_thumb(video_id):
    dst = COMP_CACHE / f"{video_id}.jpg"
    if not dst.exists():
        for variant in ["maxresdefault.jpg", "sddefault.jpg", "hqdefault.jpg"]:
            url = f"https://i.ytimg.com/vi/{video_id}/{variant}"
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=12) as resp:
                    data = resp.read()
                if len(data) > 8000:
                    dst.write_bytes(data)
                    break
            except Exception:
                continue
    im = Image.open(dst).convert("RGB")
    w, h = im.size
    # If 4:3 (hqdefault 480x360), crop top/bottom black bars to exact 16:9
    target_h = int(round(w * 9 / 16))
    if h > target_h + 4:
        top = (h - target_h) // 2
        im = im.crop((0, top, w, top + target_h))
    return im.resize((320, 180), Image.Resampling.LANCZOS)


def round_corners(im, radius=12):
    mask = Image.new("L", im.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle([(0, 0), (im.size[0] - 1, im.size[1] - 1)], radius=radius, fill=255)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.paste(im.convert("RGBA"), (0, 0), mask)
    return out


def wrap_title(draw, text, font, max_w):
    words = text.split()
    lines = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if draw.textlength(cand, font=font) <= max_w:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines[:2]


def build_9card_dark_feed(thumb_a, thumb_b, thumb_c):
    cards = [
        {"id": "OURS_A", "img": thumb_a.resize((320, 180), Image.Resampling.LANCZOS), "title": "What NASA Found Beneath Europa's Ice", "dur": "14:42", "meta": "Space Documentary  |  1.8M views"},
        {"id": "OURS_B", "img": thumb_b.resize((320, 180), Image.Resampling.LANCZOS), "title": "What NASA Found Beneath Europa's Ice", "dur": "14:42", "meta": "Space Documentary  |  1.8M views"},
        {"id": "OURS_C", "img": thumb_c.resize((320, 180), Image.Resampling.LANCZOS), "title": "What NASA Found Beneath Europa's Ice", "dur": "14:42", "meta": "Space Documentary  |  1.8M views"},
        {"id": "COMP_1_FXF", "img": fetch_comp_thumb("FXF-nD4U5zk"), "title": "Jupiter Is Not What You Think", "dur": "16:08", "meta": "Space Documentary  |  7.1M views"},
        {"id": "COMP_2_ASE", "img": fetch_comp_thumb("ASEchqxT_5I"), "title": "Something Weird Is Happening On Europa", "dur": "15:19", "meta": "Space Documentary  |  6.2M views"},
        {"id": "COMP_3_s0m", "img": fetch_comp_thumb("s0mNlXGd2Bc"), "title": "What NASA Found on Io", "dur": "14:51", "meta": "Space Documentary  |  5.5M views"},
        {"id": "COMP_4_qQA", "img": fetch_comp_thumb("qQAM7FvLVio"), "title": "Why is everyone going to this hole in the Moon", "dur": "15:34", "meta": "Space Documentary  |  3.2M views"},
        {"id": "COMP_5_pZh", "img": fetch_comp_thumb("pZh5BWCNmmE"), "title": "Uranus: The Weirdest Planet in the Solar System", "dur": "21:14", "meta": "Space Documentary  |  4.7M views"},
        {"id": "COMP_6_NiV", "img": fetch_comp_thumb("NiVGpee8M7s"), "title": "What Voyager 1 Found Beyond the Edge of Our Solar System", "dur": "22:05", "meta": "Space Documentary  |  3.4M views"},
    ]

    rng = random.Random(20261215)
    rng.shuffle(cards)

    # YouTube Dark Mode (#0F0F0F) 3x3 Grid with exact 320x180 cards
    pad_x, pad_y = 32, 32
    gap_x, gap_y = 24, 28
    card_w, thumb_h, meta_h = 320, 180, 76
    card_h = thumb_h + meta_h
    header_h = 56
    W = pad_x * 2 + card_w * 3 + gap_x * 2
    H = header_h + pad_y + card_h * 3 + gap_y * 2 + pad_y

    canvas = Image.new("RGBA", (W, H), (15, 15, 15, 255))
    draw = ImageDraw.Draw(canvas)

    f_hdr = load_font(FONT_CANDIDATES_UI, 20)
    f_title = load_font(FONT_CANDIDATES_UI, 14)
    f_meta = load_font(FONT_CANDIDATES_UI_REG, 12)
    f_dur = load_font(FONT_CANDIDATES_UI, 11)

    draw.text((pad_x, 18), "YouTube Home Feed Simulation (320x180 Dark Mode - Unlabeled 9-Card Gate A Test)", font=f_hdr, fill=(241, 241, 241, 255))

    slot_key = {}
    for idx, c in enumerate(cards):
        row = idx // 3
        col = idx % 3
        x = pad_x + col * (card_w + gap_x)
        y = header_h + pad_y + row * (card_h + gap_y)
        slot_num = idx + 1
        slot_key[f"Slot_{slot_num}"] = {"id": c["id"], "title": c["title"]}

        rounded = round_corners(c["img"], radius=12)
        canvas.alpha_composite(rounded, (x, y))

        # Subtle slot number badge top-left
        draw.rounded_rectangle([(x + 6, y + 6), (x + 28, y + 24)], radius=4, fill=(0, 0, 0, 190))
        draw.text((x + 13, y + 8), str(slot_num), font=f_dur, fill=(255, 255, 255, 235))

        # Duration badge bottom-right
        dw = int(draw.textlength(c["dur"], font=f_dur)) + 10
        draw.rounded_rectangle([(x + card_w - dw - 6, y + thumb_h - 22), (x + card_w - 6, y + thumb_h - 6)], radius=4, fill=(0, 0, 0, 215))
        draw.text((x + card_w - dw - 1, y + thumb_h - 21), c["dur"], font=f_dur, fill=(255, 255, 255, 255))

        # Neutral circular avatar + 2-line title + muted meta
        av_y = y + thumb_h + 10
        draw.ellipse([(x, av_y), (x + 32, av_y + 32)], fill=(45, 52, 68, 255))
        lines = wrap_title(draw, c["title"], f_title, card_w - 44)
        ty = av_y - 1
        for ln in lines:
            draw.text((x + 42, ty), ln, font=f_title, fill=(241, 241, 241, 255))
            ty += 18
        draw.text((x + 42, ty + 3), c["meta"], font=f_meta, fill=(170, 170, 170, 255))

    out_path = ARTIFACT_DIR / "DC01_GateA_9Card_DarkFeed_320x180.jpg"
    canvas.convert("RGB").save(out_path, quality=94)
    (PROJ_THUMBS / "DC01_GateA_9Card_DarkFeed_320x180.jpg").write_bytes(out_path.read_bytes())
    (PROJ_THUMBS / "gate_a_slot_key.json").write_text(json.dumps(slot_key, indent=2), encoding="utf-8")
    print("GATE_A_BUILT_OK")
    print(json.dumps(slot_key, indent=2))


if __name__ == "__main__":
    ta = build_thumb_a()
    tb = build_thumb_b()
    tc = build_thumb_c()
    build_9card_dark_feed(ta, tb, tc)
