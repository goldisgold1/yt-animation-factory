"""Blind click test for a title and thumbnail against the REAL competition on the same topic.

Why (DC-02 Gate A, 2026-12-17): the first Gate A check put all three of our candidates in one feed with unrelated
winners (AI, a monorail) and asked one judge; that tells little about the market. Here:
- the competition is the real long videos on the same topic (from a search pull with views and each channel's
  median, so every real video has an outlier score = views / its channel's median);
- each candidate is tested ALONE in a feed of the same N real videos, at a random slot, by several fresh judges;
- channel names and view counts are hidden on every card, so only packaging is compared;
- the test checks itself: for the real videos, does the judges' click order agree with how they really did
  (Spearman correlation of judge rank against outlier score)? If it doesn't, the judges are not a usable proxy
  for clicks on this topic and the candidate ranks mean little.
A judge's ranking is a model's opinion, not viewer data; the owner picks (kich-ban stage 1, Gate A).

First run (DC-02 Mercury, 2026-12-17): the validity check FAILED (mean Spearman +0.10). Gemini put The Space
Race's 0.34x video first in all 12 runs and Astrum's 4.1x video near last: it rewards polish, not what viewers
click. Treat a failed check as "this test cannot decide"; decide packaging from the real outlier table instead.

Usage:
  python feed_click_test.py --market mercury_videos.json --cand A=thumbA.png::"Title A" --cand B=... \
      --out DIR [--real 8] [--judges 3] [--seed 7]
Writes DIR/<cand>_j<k>/feed.png (the only file a judge sees), DIR/RESULTS.json and prints a summary.
Needs: scripts/gemini_bridge.py (ask-fresh). Thumbnails of the real videos are fetched from i.ytimg.com.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import os
import random
import re
import statistics
import subprocess
import sys
import urllib.request

from PIL import Image, ImageDraw, ImageFont

BRIDGE = os.environ.get("GEMINI_BRIDGE", os.path.join(os.path.dirname(__file__), "..", "..", "..", "scripts", "gemini_bridge.py"))
CARD_W, THUMB_H, TEXT_H, GAP = 480, 270, 78, 22
BG = (15, 15, 15)

PROMPT = """You are a casual space fan scrolling YouTube on your phone in the evening. The image feed.png in your
working folder shows {n} video cards (numbered 1 to {n}, thumbnail and title). Channel names and view counts are
hidden on purpose.

Rank ALL {n} cards by how likely you would click each one right now (1 = the one you click first). Judge only what
you see: the thumbnail and the title together. Be honest; do not favour any card for being different.

Reply with exactly one line in this form, then up to three short lines on why your top three won:
RANKING: n,n,n,...  (all {n} card numbers, best first)
"""


def spearman(a: list[float], b: list[float]) -> float | None:
    if len(a) < 3:
        return None

    def ranks(x):
        order = sorted(range(len(x)), key=lambda i: x[i])
        r = [0.0] * len(x)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r

    ra, rb = ranks(a), ranks(b)
    ma, mb = statistics.mean(ra), statistics.mean(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return num / den if den else None


def fetch_thumb(vid: str, cache: str) -> str:
    os.makedirs(cache, exist_ok=True)
    path = os.path.join(cache, f"{vid}.jpg")
    if not os.path.exists(path):
        for name in ("maxresdefault", "sddefault", "hqdefault"):
            try:
                urllib.request.urlretrieve(f"https://i.ytimg.com/vi/{vid}/{name}.jpg", path)
                if os.path.getsize(path) > 3000:
                    break
            except Exception:  # noqa: BLE001 (try the next size)
                pass
    return path


def fit_thumb(path: str) -> Image.Image:
    im = Image.open(path).convert("RGB")
    w, h = im.size
    target = CARD_W / THUMB_H
    if w / h > target:  # crop sides
        nw = int(h * target)
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:  # crop letterbox bars (hqdefault is 4:3 with black bars)
        nh = int(w / target)
        im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    return im.resize((CARD_W, THUMB_H), Image.LANCZOS)


def wrap(draw: ImageDraw.ImageDraw, text: str, font, width: int, lines: int = 2) -> list[str]:
    words, out, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            out.append(cur)
            cur = w
    out.append(cur)
    if len(out) > lines:
        out = out[:lines]
        while draw.textlength(out[-1] + "...", font=font) > width and " " in out[-1]:
            out[-1] = out[-1].rsplit(" ", 1)[0]
        out[-1] += "..."
    return out


def make_feed(cards: list[tuple[str, str]], out_png: str, cols: int = 3) -> None:
    rows = (len(cards) + cols - 1) // cols
    W = cols * CARD_W + (cols + 1) * GAP
    H = rows * (THUMB_H + TEXT_H) + (rows + 1) * GAP
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arialbd.ttf", 22)
        num = ImageFont.truetype("arialbd.ttf", 26)
    except OSError:
        font = num = ImageFont.load_default()
    for i, (thumb, title) in enumerate(cards):
        r, c = divmod(i, cols)
        x = GAP + c * (CARD_W + GAP)
        y = GAP + r * (THUMB_H + TEXT_H + GAP)
        img.paste(fit_thumb(thumb), (x, y))
        d.rectangle((x, y, x + 40, y + 36), fill=(0, 0, 0))
        d.text((x + 10, y + 4), str(i + 1), fill=(255, 255, 255), font=num)
        for k, line in enumerate(wrap(d, title, font, CARD_W - 8)):
            d.text((x + 2, y + THUMB_H + 8 + k * 28), line, fill=(241, 241, 241), font=font)
    img.save(out_png)


def ask(workdir: str, n: int) -> str:
    r = subprocess.run([sys.executable, BRIDGE, "ask-fresh", "--text", PROMPT.format(n=n), "--workdir", workdir],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
    return r.stdout


def parse(reply: str, n: int) -> list[int] | None:
    m = re.search(r"RANKING:\s*([0-9 ,]+)", reply)
    if not m:
        return None
    nums = [int(x) for x in re.findall(r"\d+", m.group(1))]
    seen, order = set(), []
    for x in nums:
        if 1 <= x <= n and x not in seen:
            seen.add(x)
            order.append(x)
    return order if len(order) == n else None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--market", required=True)
    ap.add_argument("--cand", action="append", required=True, help='NAME=thumb.png::Title')
    ap.add_argument("--out", required=True)
    ap.add_argument("--real", type=int, default=8)
    ap.add_argument("--judges", type=int, default=3)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--min-views", type=int, default=20000)
    ap.add_argument("--ids", default="", help="comma list of real video ids to use (the direct competition, with a "
                    "spread of outlier scores so the validity check means something); default: the most viewed")
    a = ap.parse_args()
    market = [m for m in json.load(open(a.market, encoding="utf-8")) if m.get("outlier") and (m.get("views") or 0) >= a.min_views]
    market.sort(key=lambda m: -(m["views"] or 0))
    if a.ids:
        by_id = {m["id"]: m for m in market}
        real = [by_id[i] for i in a.ids.split(",") if i in by_id]
        a.real = len(real)
    else:
        real = market[: a.real]
    cache = os.path.join(a.out, "_thumbs")
    for m in real:
        m["thumb"] = fetch_thumb(m["id"], cache)
    cands = {}
    for c in a.cand:
        name, rest = c.split("=", 1)
        thumb, title = rest.split("::", 1)
        cands[name] = (thumb, title)
    rng = random.Random(a.seed)
    jobs = []
    for name, (thumb, title) in cands.items():
        for j in range(a.judges):
            slot = rng.randrange(a.real + 1)
            order = real[:]
            rng.shuffle(order)
            cards = [(m["thumb"], m["title"]) for m in order]
            cards.insert(slot, (thumb, title))
            ids = [m["id"] for m in order]
            ids.insert(slot, "OURS")
            d = os.path.join(a.out, f"{name}_j{j + 1}")
            os.makedirs(d, exist_ok=True)
            make_feed(cards, os.path.join(d, "feed.png"))
            jobs.append({"cand": name, "judge": j + 1, "dir": d, "ids": ids, "slot": slot + 1})
    # key outside the judges' folders
    json.dump([{k: v for k, v in jb.items()} for jb in jobs], open(os.path.join(a.out, "KEY_DO_NOT_GIVE_TO_CHECKER.json"), "w"), indent=1)
    n = a.real + 1
    with cf.ThreadPoolExecutor(max_workers=3) as ex:
        replies = list(ex.map(lambda jb: ask(jb["dir"], n), jobs))
    outlier = {m["id"]: m["outlier"] for m in real}
    results = []
    for jb, rep in zip(jobs, replies):
        open(os.path.join(a.out, f"{jb['cand']}_j{jb['judge']}_reply.txt"), "w", encoding="utf-8").write(rep)
        order = parse(rep, n)
        row = {"cand": jb["cand"], "judge": jb["judge"], "slot": jb["slot"], "parsed": bool(order)}
        if order:
            rank_of = {card: k + 1 for k, card in enumerate(order)}
            row["ours_rank"] = rank_of[jb["slot"]]
            pairs = [(rank_of[i + 1], outlier[vid]) for i, vid in enumerate(jb["ids"]) if vid != "OURS"]
            # rank 1 = best click, so a good proxy gives a NEGATIVE correlation between rank and outlier
            row["validity_rho"] = spearman([p[0] for p in pairs], [p[1] for p in pairs])
        results.append(row)
    summary = {}
    for name in cands:
        rs = [r["ours_rank"] for r in results if r["cand"] == name and "ours_rank" in r]
        summary[name] = {"ranks": rs, "median_rank": statistics.median(rs) if rs else None, "of": n}
    rhos = [r["validity_rho"] for r in results if r.get("validity_rho") is not None]
    out = {"real_videos": [{k: m[k] for k in ("id", "title", "channel", "views", "outlier")} for m in real],
           "results": results, "summary": summary,
           "validity_mean_rho": statistics.mean(rhos) if rhos else None,
           "note": "validity rho < 0 means the judges' clicks agree with real outliers (rank 1 = best)."}
    json.dump(out, open(os.path.join(a.out, "RESULTS.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    for name, s in summary.items():
        print(f"{name}: ranks {s['ranks']} -> median {s['median_rank']} of {n}")
    print("validity (mean Spearman of judge rank vs real outlier, negative = agrees):", out["validity_mean_rho"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
