"""Pack the DC-02 hero shots into a Colab Blender job (see colab/blender_render_job.py and colab/dc02_hero_shots.py).

Usage (from the repo root):
  python scripts/pack_blender_colab_job.py --zip <job.zip> --shots hero_crescent_rise,hero_messenger_orbit
Options: --name, --shots a,b (default every shot in the script), --albedo, --dem (16-bit DEM PNG for the shader
bump), --dem-geom (16-bit DEM PNG for the planet mesh, saved as .npy), --stars, --glb (paths relative to studio/public or absolute), --overrides <json file>
({"<shot>": {"param": value}}), --device auto|OPTIX|CUDA.

Defaults: the USGS colour mosaic 8K (else 4K, else grey 4K, else the MESSENGER PIA17386 map), the USGS DEM 8K for
bump and 4K for the mesh, the NASA SVS 4851 star map, the NASA MESSENGER GLB (Draco-compressed, kept byte for byte).
It also writes the mosaic's mean colour (no-data pixels left out) into job.json, for the material's gap fill.
Before zipping it runs the shot script's plan checks (no Blender needed) and stops if a shot shows lit north-cap ground
or a Sun that should stay out of frame.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import time
import zipfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(REPO, "studio", "public")
SCRIPT = os.path.join(REPO, "colab", "dc02_hero_shots.py")
D = "spacerace_assets/dc02_mercury/"
DEFAULTS = {
    "albedo": [D + "usgs_mdis_global_color_665m_8k.jpg", D + "usgs_mdis_global_color_665m_4k.jpg",
               D + "usgs_mdis_global_665m_4k_grey.jpg", "spacerace_assets/textures/mercury_messenger_pia17386_orig.jpg"],
    "dem": [D + "usgs_mercury_dem_665m_v2_8k_16bit_lon0center.png", D + "usgs_mercury_dem_665m_v2_4k_16bit_lon0center.png"],
    "dem_geom": [D + "usgs_mercury_dem_665m_v2_4k_16bit_lon0center.png", D + "usgs_mercury_dem_665m_v2_8k_16bit_lon0center.png"],
    "stars": ["spacerace_assets/textures/nasa_svs4851_starmap_2020_4k_gal.jpg"],
    "glb": ["spacerace_assets/3d_models/nasa_3d_messenger_spacecraft.glb"],
}


def find(given: str, key: str) -> str | None:
    for c in ([given] if given else []) + DEFAULTS[key]:
        p = c if os.path.isabs(c) else os.path.join(PUB, c)
        if os.path.exists(p):
            return p
    return None


def mean_albedo(path: str) -> list[float]:
    """Mean colour of the map in linear light, no-data (black) pixels left out, at the material's saturation."""
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(path).convert("RGB")
    im.thumbnail((2048, 1024))
    a = np.asarray(im).astype(np.float32) / 255
    a = a[a.max(axis=2) > 4 / 255]
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4).mean(axis=0)
    grey = float(lin.mean())
    return [round(grey + 0.4 * (float(c) - grey), 4) for c in lin]


def dem_to_npy(png: str, npy: str, width: int = 4096) -> tuple[int, int]:
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(png)
    if im.size[0] != width:
        im = im.resize((width, width // 2), Image.Resampling.BILINEAR)
    a = np.asarray(im).astype(np.uint16)
    np.save(npy, a)
    return a.shape


def load_hero():
    spec = importlib.util.spec_from_file_location("dc02_hero_shots", SCRIPT)
    hero = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(hero)
    return hero


def plan_checks(shots: list[str], overrides: dict) -> list[str]:
    hero = load_hero()
    bad = []
    for s in shots:
        P = hero.params_for(s, {"overrides": overrides}, [])
        for ln in hero.check_plan(hero.make_plan(P)):
            print(f"  {s}: {ln}")
            if ln.startswith("WARNING"):
                bad.append(f"{s}: {ln}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--zip", required=True)
    ap.add_argument("--name", default="")
    ap.add_argument("--shots", default="", help="comma list; default every shot in the script")
    for k in DEFAULTS:
        ap.add_argument("--" + k.replace("_", "-"), dest=k, default="")
    ap.add_argument("--overrides", default="")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--force", action="store_true", help="zip even if a plan check warns")
    a = ap.parse_args()
    shots = [s for s in a.shots.split(",") if s] or list(load_hero().SHOTS)
    overrides = json.load(open(a.overrides, encoding="utf-8")) if a.overrides else {}
    name = a.name or os.path.splitext(os.path.basename(a.zip))[0]
    paths = {k: find(getattr(a, k), k) for k in DEFAULTS}
    for k in ("albedo", "stars"):
        if not paths[k]:
            raise SystemExit(f"missing {k}")
    needs_glb = any("messenger" in s for s in shots)
    if needs_glb and not paths["glb"]:
        raise SystemExit("the MESSENGER shots need the MESSENGER GLB (--glb)")
    print("plan checks:")
    bad = plan_checks(shots, overrides)
    if bad and not a.force:
        raise SystemExit("plan check warnings (fix the parameters or pass --force):\n" + "\n".join(bad))
    tmp = tempfile.mkdtemp(prefix="blender_job_")
    try:
        adir = os.path.join(tmp, "assets")
        os.makedirs(adir)
        assets = {}
        for key, jkey in (("albedo", "albedo"), ("dem", "dem_bump"), ("stars", "stars"), ("glb", "glb")):
            if paths[key] and (key != "glb" or needs_glb):
                shutil.copy(paths[key], os.path.join(adir, os.path.basename(paths[key])))
                assets[jkey] = "assets/" + os.path.basename(paths[key])
        if paths["dem_geom"]:
            shape = dem_to_npy(paths["dem_geom"], os.path.join(adir, "dem_geom_4k_u16.npy"))
            assets["dem_geom"] = "assets/dem_geom_4k_u16.npy"
            print(f"mesh DEM: {os.path.basename(paths['dem_geom'])} -> dem_geom_4k_u16.npy {shape}")
        shutil.copy(SCRIPT, os.path.join(tmp, os.path.basename(SCRIPT)))
        try:
            commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
        except OSError:
            commit = ""
        job = {
            "name": name,
            "blender": {"version": "4.3.2", "url": "https://download.blender.org/release/Blender4.3/blender-4.3.2-linux-x64.tar.xz"},
            "script": os.path.basename(SCRIPT),
            "shots": shots,
            "assets": assets,
            "albedo_mean_rgb": mean_albedo(paths["albedo"]),
            "overrides": overrides,
            "device": a.device,
            "packed": time.strftime("%Y-%m-%d %H:%M"),
            "repo_commit": commit + " (plus uncommitted changes)" if commit else "",
            "sources": {k: os.path.relpath(v, REPO) if v else None for k, v in paths.items()},
        }
        json.dump(job, open(os.path.join(tmp, "job.json"), "w", encoding="utf-8"), indent=1)
        os.makedirs(os.path.dirname(os.path.abspath(a.zip)), exist_ok=True)
        with zipfile.ZipFile(a.zip, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for root, _, files in os.walk(tmp):
                for f in files:
                    p = os.path.join(root, f)
                    z.write(p, os.path.relpath(p, tmp).replace(os.sep, "/"))
        print(f"job {a.zip} ({os.path.getsize(a.zip) / 1e6:.1f} MB): shots {', '.join(shots)}; assets {', '.join(sorted(assets))}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
