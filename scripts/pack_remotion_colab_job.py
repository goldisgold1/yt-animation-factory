"""Pack a Remotion composition into a Colab render job (see colab/remotion_render_job.py).

Usage (from the repo root):
  python scripts/pack_remotion_colab_job.py --composition DC02-Pilot --assets <file under studio/public> ... \
      --audio <final mix .wav> --output DC02_pilot_r3.mp4 --zip <out.zip>
A shot-list episode (composition DC-Episode) also takes --props <studio/props/x.shots.json>; every file under
studio/public that the shot list names (maps, images, clips, textures) is added to the assets by itself.

It copies only the listed assets into a slim public folder, runs `remotion bundle` against it (a full bundle copies
all of studio/public), writes job.json and a package.json pinned to the studio's installed Remotion version, and
zips it. Upload the zip to Drive (MyDrive/DizzyCosmos/colab_jobs/) and run the notebook cell in the job script.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STUDIO = os.path.join(REPO, "studio")


DEFAULT_GLOBE_MAP = "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg"  # MercuryGlobe's default map


def props_assets(props_path: str) -> set[str]:
    """Every string in the props that names a file under studio/public, plus the default globe map if a globe or
    orbits shot leaves `map` out."""
    found: set[str] = set()
    props = json.load(open(props_path, encoding="utf-8"))

    def walk(v) -> None:
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, str) and "/" in v and os.path.isfile(os.path.join(STUDIO, "public", v)):
            found.add(v)

    walk(props)
    if any(s.get("type") in ("globe", "orbits") and not s.get("map") for s in props.get("shots", [])):
        found.add(DEFAULT_GLOBE_MAP)
    return found


def globe_test_frames(props_path: str, n: int = 12, fps: int = 24) -> list[int]:
    """Start frames, a second into up to n 3D shots (globe, orbits, fieldLines) spread over a DC-Episode list, for the
    Colab job's GPU-against-software test. Why (DC-02, 2026-12-18): the test used frames 0 to 119, a Blender clip, so
    a GPU mode that rendered the globe as speckle passed it four renders in a row."""
    doc = json.load(open(props_path, encoding="utf-8-sig"))
    cues = doc.get("cues", {})

    def t(v) -> float | None:
        if isinstance(v, (int, float)):
            return float(v)
        m = re.match(r"^([A-Za-z_][\w#]*?)(?:\.(end|start))?([+-][\d.]+)?$", str(v).strip())
        if not m or m.group(1) not in cues:
            return None
        c = cues[m.group(1)]
        return (c[1] if m.group(2) == "end" else c[0]) + (float(m.group(3)) if m.group(3) else 0.0)

    starts = [t(s.get("start")) for s in doc.get("shots", []) if s.get("type") in ("globe", "orbits", "fieldLines")]
    starts = [s for s in starts if s is not None]
    if not starts:
        return []
    pick = [starts[round(i * (len(starts) - 1) / max(1, n - 1))] for i in range(min(n, len(starts)))]
    return sorted({int((s + 1.0) * fps) for s in pick})


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--composition", required=True)
    ap.add_argument("--assets", nargs="*", default=[], help="paths relative to studio/public")
    ap.add_argument("--audio", default="")
    ap.add_argument("--output", required=True)
    ap.add_argument("--zip", required=True)
    ap.add_argument("--crf", type=int, default=16)
    ap.add_argument("--gl", default=None, help="force one render mode on Colab (e.g. swangle: software, slow, always clean)")
    ap.add_argument("--props", default="", help="input props JSON (DC-Episode: the shot list)")
    ap.add_argument("--test-at", nargs="*", type=int, default=None,
                    help="start frames the Colab job tests GPU against software on (default: up to 4 globe shots)")
    a = ap.parse_args()
    if a.props:
        a.assets = sorted(set(a.assets) | props_assets(a.props))
        print("assets:", ", ".join(a.assets))
    job_dir = os.path.join(STUDIO, "out", "colab_job_" + a.composition)
    pub = os.path.join(STUDIO, "out", "colab_public_" + a.composition)
    shutil.rmtree(job_dir, ignore_errors=True)
    shutil.rmtree(pub, ignore_errors=True)
    for rel in a.assets:
        src = os.path.join(STUDIO, "public", rel)
        dst = os.path.join(pub, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(src, dst)
    os.makedirs(pub, exist_ok=True)
    npx = "npx.cmd" if os.name == "nt" else "npx"
    subprocess.run([npx, "remotion", "bundle", "src/index.ts", f"--out-dir={os.path.join(job_dir, 'bundle')}", f"--public-dir={pub}"],
                   cwd=STUDIO, check=True)
    # the bundle holds its own copy of the assets: drop the slim folder now, before zipping (DC-02, 2026-12-18: with
    # three copies on disk at once a pack ran the PC out of space)
    shutil.rmtree(pub, ignore_errors=True)
    ver = json.load(open(os.path.join(STUDIO, "node_modules", "remotion", "package.json")))["version"]
    json.dump({"private": True, "dependencies": {"remotion": ver, "@remotion/cli": ver, "@remotion/renderer": ver}},
              open(os.path.join(job_dir, "package.json"), "w"), indent=1)
    job = {"composition": a.composition, "output": a.output, "crf": a.crf}
    if a.props:
        shutil.copy(a.props, os.path.join(job_dir, "props.json"))
        job["props"] = "props.json"
        dur = json.load(open(a.props, encoding="utf-8-sig")).get("durationS")
        if dur:  # lets the Colab job print a render-time estimate after its test (DC-Episode runs at 24 fps)
            job["frames"] = int(round(float(dur) * 24))
        test_at = a.test_at if a.test_at is not None else globe_test_frames(a.props)
        if test_at:
            job["test_at"] = test_at
            print("GPU test frames:", test_at)
    if a.gl:
        job["gl"] = a.gl
        print("render mode forced:", a.gl)
    json.dump(job, open(os.path.join(job_dir, "job.json"), "w"), indent=1)
    if a.audio:
        shutil.copy(a.audio, os.path.join(job_dir, "audio.wav"))
    os.makedirs(os.path.dirname(os.path.abspath(a.zip)), exist_ok=True)
    with zipfile.ZipFile(a.zip, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for root, _, files in os.walk(job_dir):
            for f in files:
                p = os.path.join(root, f)
                z.write(p, os.path.relpath(p, job_dir))
    print(f"job {a.zip} ({os.path.getsize(a.zip) / 1e6:.1f} MB), Remotion {ver}")
    shutil.rmtree(pub, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
