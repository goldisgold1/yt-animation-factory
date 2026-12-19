"""Render a Blender job on a Colab GPU runtime, so the owner's PC is never used for rendering (owner's rule,
2026-12-17). The Blender counterpart of colab/remotion_render_job.py.

A job is a zip made by scripts/pack_blender_colab_job.py: job.json (shots, asset paths, Blender version, overrides),
the shot script (dc02_hero_shots.py) and assets/ (maps, star map, GLB).

In a Colab GPU notebook (A100 or L4; never settle for a T4 without saying so). No Google Drive: decline its dialog,
upload the zip and this script into /content (Files panel or files.upload()), then:
    !python /content/blender_render_job.py /content/dc02_hero_v1.zip /content/out --mode preview
        (the middle frame of every shot at 50 %: check the look first, a few minutes in all)
    !python /content/blender_render_job.py /content/dc02_hero_v1.zip /content/out --mode full
        (every frame, 16-bit PNG, then H.264 CRF 14 per shot)
    from google.colab import files; files.download('/content/out/dc02_hero_v1_full.zip')
    from google.colab import runtime; runtime.unassign()   # stop compute units burning when done
Options: --shots a,b (a subset), --res-pct N, --frames 1,96,192 (with --mode frames), --device OPTIX|CUDA|CPU,
--set param=value (passed to the shot script for every shot in this run), --allow-cpu (full renders without a GPU),
--dry-run (unpack and print the commands only; no Blender download).

Steps: unpack the job, print the GPU, install the pinned Blender (Linux x64 tarball from download.blender.org, kept in
/content between runs), run the shot script once per shot (a crash with OPTIX is retried once with CUDA), print the
progress as it goes, count flash frames in each MP4 (0 expected), copy MP4s or preview PNGs plus a log to OUT_DIR and
zip them for a single download.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile

BLENDER_VERSION = "4.3.2"  # used on Colab L4/A100 for the DC-01 Cycles shots; change only with a new test
BLENDER_URL = f"https://download.blender.org/release/Blender4.3/blender-{BLENDER_VERSION}-linux-x64.tar.xz"
WORK = "/content/blender_job"
# Libraries Blender's Linux build loads even in background mode. Ubuntu 24.04 renamed some ("t64"); each is tried
# alone so one missing name does not stop the rest (lesson 14 of the runbook). Only installed if Blender fails to start.
APT_PACKAGES = ["libx11-6", "libxext6", "libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libxkbcommon0",
                "libsm6", "libice6", "libgl1", "libegl1", "libglu1-mesa"]


def arg(name: str, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def args_all(name: str) -> list[str]:
    return [sys.argv[i + 1] for i, a in enumerate(sys.argv[:-1]) if a == name]


def sh(cmd: list[str] | str, log: list, check: bool = True) -> subprocess.CompletedProcess:
    shell = isinstance(cmd, str)
    print("$", cmd if shell else " ".join(cmd), flush=True)
    r = subprocess.run(cmd, shell=shell, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or "")[-3000:] + (r.stderr or "")[-3000:]
    if out.strip():
        print(out, flush=True)
    log.append({"cmd": cmd if shell else " ".join(cmd), "code": r.returncode, "tail": out[-1500:]})
    if check and r.returncode:
        raise SystemExit(f"failed ({r.returncode}): {cmd}")
    return r


def run_stream(cmd: list[str], every: int = 400) -> tuple[int, list[str]]:
    """Run Blender and print our own lines (">>> "), errors and tracebacks as they come; Cycles' own progress lines
    only every `every`th line (remotion_render_job.py lesson: a silent render for hours tells nobody anything)."""
    print("$", " ".join(cmd), flush=True)
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
                         encoding="utf-8", errors="replace")
    tail: list[str] = []
    n = 0
    for line in p.stdout:
        line = line.rstrip()
        tail = (tail + [line])[-80:]
        n += 1
        keep = line.startswith((">>>", "===", "Error", "ERROR", "Traceback", "Warning", "  File", "SystemExit")) \
            or "Error" in line or "Blender quit" in line or n % every == 0
        if keep:
            print(time.strftime("%H:%M:%S"), line, flush=True)
    return p.wait(), tail


def count_flashes(video: str, jump: float = 12.0, max_run: int = 3) -> int:
    """Runs of 1 to max_run frames whose mean luma differs from both neighbours by more than jump (the method of
    scripts/check_flash_frames.py)."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", video, "-vf",
                        "scale=320:-2,signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    y = [float(x) for x in re.findall(r"lavfi\.signalstats\.YAVG=([0-9.]+)", r.stdout + r.stderr)]
    runs, i = 0, 1
    while i < len(y) - 1:
        if abs(y[i] - y[i - 1]) > jump:
            for n in range(1, max_run + 1):
                j = i + n
                if j >= len(y):
                    break
                if all(abs(v - y[i - 1]) > jump and abs(v - y[j]) > jump for v in y[i:j]):
                    runs += 1
                    i = j - 1
                    break
        i += 1
    return runs


def install_blender(job: dict, log: list) -> str:
    ver = (job.get("blender") or {}).get("version", BLENDER_VERSION)
    url = (job.get("blender") or {}).get("url", BLENDER_URL)
    home = f"/content/blender-{ver}-linux-x64"
    exe = os.path.join(home, "blender")
    if not os.path.exists(exe):
        tb = f"/content/blender-{ver}-linux-x64.tar.xz"
        sh(["curl", "-fL", "-s", "-o", tb, url], log)
        sh(["tar", "-xf", tb, "-C", "/content"], log)
        os.remove(tb)
    r = sh([exe, "--version"], log, check=False)
    if r.returncode or ver not in (r.stdout or ""):
        print("Blender did not start; installing its system libraries", flush=True)
        sh("apt-get -qq update", log, check=False)
        for pkg in APT_PACKAGES:
            if sh(f"apt-get -qq install -y {pkg}", log, check=False).returncode:
                sh(f"apt-get -qq install -y {pkg}t64", log, check=False)
        r = sh([exe, "--version"], log, check=False)
        if r.returncode:
            raise SystemExit("Blender still does not start; see the log above")
    print(f"Blender: {(r.stdout or '').splitlines()[0] if r.stdout else ver}", flush=True)
    return exe


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    zip_path, out_dir = sys.argv[1], sys.argv[2]
    mode = arg("--mode", "preview")
    dry = "--dry-run" in sys.argv
    os.makedirs(out_dir, exist_ok=True)
    log: list = []
    work = WORK if not dry else os.path.join(out_dir, "_dry_job")
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    zipfile.ZipFile(zip_path).extractall(work)
    job = json.load(open(os.path.join(work, "job.json"), encoding="utf-8"))
    name = job.get("name", "blender_job")
    shots = [s for s in (arg("--shots", "") or "").split(",") if s] or job["shots"]
    script = os.path.join(work, job.get("script", "dc02_hero_shots.py"))
    device = arg("--device", job.get("device", "auto"))
    gpu = ""
    if not dry:
        r = sh("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader", log, check=False)
        gpu = (r.stdout or "").strip() if r.returncode == 0 else ""
        if not gpu:
            print("NO NVIDIA GPU on this runtime (Runtime > Change runtime type > L4 or A100).", flush=True)
            if mode == "full" and "--allow-cpu" not in sys.argv:
                raise SystemExit("refusing a full render on the CPU (hours); add --allow-cpu to force it")
            device = "CPU"
        elif "T4" in gpu:
            print("WARNING: a T4. Renders work but run slower; ask for an L4 or A100 if one is available.", flush=True)
    exe = "blender" if dry else install_blender(job, log)
    render_out = os.path.join(work, "render")
    summary = []
    for shot in shots:
        base = [exe, "-b", "--factory-startup", "-noaudio", "--python-exit-code", "1", "-P", script, "--",
                "--job", os.path.join(work, "job.json"), "--shot", shot, "--mode", mode, "--out", render_out]
        if arg("--res-pct"):
            base += ["--res-pct", arg("--res-pct")]
        if arg("--frames"):
            base += ["--frames", arg("--frames")]
        for kv in args_all("--set"):
            base += ["--set", kv]
        attempts = [device] + (["CUDA"] if device in ("auto", "OPTIX") else [])
        if dry:
            print("would run:", " ".join(base + ["--device", attempts[0]]), flush=True)
            continue
        entry = {"shot": shot, "mode": mode, "gpu": gpu}
        res_file = os.path.join(render_out, shot, f"{shot}_result.json")
        for dev in attempts:
            t0 = time.time()
            code, tail = run_stream(base + ["--device", dev])
            entry.update({"device_asked": dev, "code": code, "wall_s": round(time.time() - t0, 1), "tail": tail[-40:]})
            if code == 0:
                break
            failed_light = os.path.exists(res_file) and any(
                (c or {}).get("status") == "FAIL" for c in json.load(open(res_file, encoding="utf-8")).get("light_check") or [])
            if failed_light:
                print(f"{shot}: LIGHT CHECK FAILED (lit ground renders black); not retrying", flush=True)
                break
            print(f"{shot}: Blender exited with {code} on {dev}" + ("; retrying with CUDA" if dev != attempts[-1] else ""), flush=True)
        if os.path.exists(res_file):
            res = json.load(open(res_file, encoding="utf-8"))
            entry.update({k: res.get(k) for k in ("device", "samples", "res_pct", "build_s", "render_s", "s_per_frame",
                                                  "still_s", "probe_s", "full_estimate_min", "light_check", "checks",
                                                  "craft_qa", "blender")})
            for p in res.get("stills") or []:
                if os.path.exists(p):
                    shutil.copy(p, out_dir)
            mp4 = res.get("mp4")
            if mp4 and os.path.exists(mp4):
                entry["flash_runs"] = count_flashes(mp4)
                entry["mp4_mb"] = round(os.path.getsize(mp4) / 1e6, 1)
                shutil.copy(mp4, out_dir)
                if "--keep-frames" not in sys.argv:
                    shutil.rmtree(res.get("frames_dir") or "", ignore_errors=True)
            shutil.copy(res_file, out_dir)
        summary.append(entry)
        json.dump({"job": name, "log": log, "shots": summary}, open(os.path.join(out_dir, f"{name}_{mode}_log.json"), "w"),
                  indent=1, default=str)
    if dry:
        print(f"dry run: job {name}, shots {shots}, script {os.path.basename(script)}, assets "
              f"{sorted(os.listdir(os.path.join(work, 'assets')))}", flush=True)
        return 0
    print("\n=== summary ===", flush=True)
    for e in summary:
        line = f"{e['shot']}: exit {e['code']}, wall {e['wall_s'] / 60:.1f} min, device {(e.get('device') or {}).get('device')}"
        if e.get("render_s"):
            line += f", render {e['render_s'] / 60:.1f} min ({e.get('s_per_frame')} s a frame), {e.get('mp4_mb')} MB, flash runs {e.get('flash_runs')}"
        if e.get("still_s"):
            line += f", preview frame {e['still_s']} s"
        if e.get("full_estimate_min"):
            line += f", rough full render about {e['full_estimate_min']:.0f} min"
        if e.get("probe_s"):
            line += f", full-size probe frame {e['probe_s']} s"
        for lc in e.get("light_check") or []:
            line += f", LIGHT CHECK {lc.get('status')} (lit ground mean {lc.get('lit_mean')})"
        print(line, flush=True)
        for c in e.get("checks") or []:
            if c.startswith("WARNING"):
                print("   ", c, flush=True)
    bundle = os.path.join(out_dir, f"{name}_{mode}.zip")
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_STORED) as z:
        for f in sorted(os.listdir(out_dir)):
            p = os.path.join(out_dir, f)
            if os.path.isfile(p) and not f.endswith(".zip"):
                z.write(p, f)
    print(f"DONE: {bundle} ({os.path.getsize(bundle) / 1e6:.1f} MB). Download it, then runtime.unassign().", flush=True)
    bad_light = [e["shot"] for e in summary if any((c or {}).get("status") == "FAIL" for c in e.get("light_check") or [])]
    if bad_light:
        print(f"LIGHT CHECK FAILED: {', '.join(bad_light)}. The lit ground rendered black; rerun those shots with "
              f"--set debug_light_only=1 --mode preview and send the PNGs back.", flush=True)
    return 0 if all(e["code"] == 0 for e in summary) and not bad_light else 1


if __name__ == "__main__":
    raise SystemExit(main())
