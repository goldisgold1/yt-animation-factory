"""Render a Remotion job on a Colab GPU runtime, so the owner's PC is not used for rendering (owner, 2026-12-17:
the owner's rule, 2026-12-17: render on his Colab, never on his PC).

A job is a zip made by scripts/pack_remotion_colab_job.py: bundle/ (a `remotion bundle` with only the assets the
composition uses), job.json (composition id, output name, crf, optional props file), package.json (pinned Remotion
versions), optionally props.json (input props, e.g. a DC-Episode shot list) and audio.wav (the final mix, muxed
after the silent render so the sound stays bit-exact).

In Colab (GPU runtime, A100 or L4 preferred; T4 works but is slower):
    from google.colab import drive; drive.mount('/content/drive')
    !python /content/drive/MyDrive/DizzyCosmos/colab/remotion_render_job.py \
        /content/drive/MyDrive/DizzyCosmos/colab_jobs/<job>.zip /content/drive/MyDrive/DizzyCosmos/colab_jobs/out
    from google.colab import runtime; runtime.unassign()   # stop compute units burning when done

Steps: install Node 20 and Chrome's libraries, npm install the pinned Remotion, render 120 test frames in software
(swangle) as the reference and in the GPU modes, keep the fastest mode whose every test frame matches the reference
(a GPU mode wrote corrupted mosaic frames on DC-02 round 4b), render the whole composition, count flash frames in the
result, mux the audio, copy the result and a log to OUT_DIR. Force a mode with a third argument: --gl swangle.
Without Google Drive (the default since DC-02): upload the zip and this script into /content and use /content/out.
Render part of it with --range A-B (frames A to B inclusive; the audio is trimmed to match, at --fps, default 24):
a preview of a changed stretch when the PC has no room for a whole episode (DC-02 v3.5 hook, 2026-12-18).
"""
from __future__ import annotations

import json
import re
import os
import shutil
import subprocess
import sys
import time
import zipfile

WORK = "/content/remotion_job"
# Chrome's libraries. Ubuntu 24.04 (Colab from late 2026) renamed several to "...t64"; a single apt-get line with one
# missing name installs nothing, so each package is tried alone, first the 24.04 name, then the older one
# (first Colab run, 2026-12-17: the old one-line list failed silently and Gemini had to install them by hand).
APT_PACKAGES = [
    "libnss3", "libdbus-1-3", ("libatk1.0-0t64", "libatk1.0-0"), ("libatk-bridge2.0-0t64", "libatk-bridge2.0-0"),
    ("libcups2t64", "libcups2"), ("libasound2t64", "libasound2"), "libgbm1", "libdrm2", "libxkbcommon0", "libxrandr2",
    "libxfixes3", "libxcomposite1", "libxdamage1", "libpango-1.0-0", "libcairo2", "libegl1", "libgles2", "libvulkan1",
]


TEST_FRAMES = 120
MIN_PSNR = 38.0  # DC-02 v8 (2026-12-18): angle-egl-shell passed at 30.6 dB and still speckled some globe shots


def min_psnr(test: str, ref: str) -> float:
    """Worst per-frame PSNR (dB) of test against ref (99 for identical frames); 0 if it cannot be measured."""
    r = subprocess.run(["ffmpeg", "-v", "info", "-nostats", "-i", test, "-i", ref, "-lavfi",
                        "[0:v][1:v]psnr,metadata=print:key=lavfi.psnr.psnr_avg", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    vals = [99.0 if v == "inf" else float(v) for v in re.findall(r"lavfi\.psnr\.psnr_avg=(inf|[0-9.]+)", r.stdout + r.stderr)]
    return min(vals) if vals else 0.0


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


def sh(cmd: str, check: bool = True, log: list | None = None) -> subprocess.CompletedProcess:
    print("$", cmd, flush=True)
    r = subprocess.run(cmd, shell=True, cwd=WORK if os.path.isdir(WORK) else None, capture_output=True, text=True)
    out = (r.stdout or "")[-3000:] + (r.stderr or "")[-3000:]
    print(out, flush=True)
    if log is not None:
        log.append({"cmd": cmd, "code": r.returncode, "tail": out[-1500:]})
    if check and r.returncode:
        raise SystemExit(f"failed ({r.returncode}): {cmd}")
    return r


def sh_stream(cmd: str, log: list, every: int = 50) -> None:
    """Run a long command and print its progress as it goes (DC-02 episode, 2026-12-17: the full render printed
    nothing for hours because sh() buffers output until the end, so nobody could tell how far it was).
    Prints every `every`th progress line and every line that is not a progress line."""
    print("$", cmd, flush=True)
    p = subprocess.Popen(cmd, shell=True, cwd=WORK, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         bufsize=1)
    tail: list[str] = []
    n = 0
    for line in p.stdout:
        line = line.rstrip()
        tail = (tail + [line])[-40:]
        progress = "Rendered" in line or "Encoded" in line or "%" in line
        n += progress
        if not progress or n % every == 0:
            print(time.strftime("%H:%M:%S"), line, flush=True)
    code = p.wait()
    log.append({"cmd": cmd, "code": code, "tail": "\n".join(tail)[-1500:]})
    if code:
        raise SystemExit(f"failed ({code}): {cmd}")


def prepare(zip_path: str, log: list) -> dict:
    """Unpack a job into WORK and install Node, Chrome's libraries and the pinned Remotion. Returns job.json."""
    shutil.rmtree(WORK, ignore_errors=True)
    os.makedirs(WORK)
    zipfile.ZipFile(zip_path).extractall(WORK)
    job = json.load(open(os.path.join(WORK, "job.json")))
    sh("nvidia-smi --query-gpu=name,memory.total --format=csv", check=False, log=log)
    sh("nproc", check=False, log=log)
    if shutil.which("node") is None or not subprocess.run("node --version", shell=True, capture_output=True, text=True).stdout.startswith("v2"):
        sh("curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y nodejs", log=log)
    sh("apt-get -qq update", check=False, log=log)
    for pkg in APT_PACKAGES:
        for name in (pkg if isinstance(pkg, tuple) else (pkg,)):
            if sh(f"apt-get -qq install -y {name}", check=False, log=log).returncode == 0:
                break
    sh("npm install --no-audit --no-fund", log=log)
    return job


def main() -> int:
    zip_path, out_dir = sys.argv[1], sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    log: list = []
    job = prepare(zip_path, log)
    cpus = os.cpu_count() or 4
    # DC-02 round 3 (2026-12-17): 11 tabs on one A100 timed out at frame 1185 waiting for a textured 3D scene
    # (default 30 s delayRender timeout). Fewer GPU tabs and a 3 minute timeout; a job.json may still override both.
    gpu_conc = job.get("concurrency") or max(2, min(6, cpus - 1))
    cpu_conc = job.get("cpu_concurrency") or max(2, cpus)
    timeout_ms = int(job.get("timeout_ms", 180000))
    comp, crf = job["composition"], job.get("crf", 16)
    props = f" --props={job['props']}" if job.get("props") else ""
    # name: render flags, browser setup, concurrency, command prefix (environment)
    # Remotion adds --disable-gpu-rasterization only inside its AWS Lambda, to "prevent duplicated horizontal strips"
    # (Remotion issue 11428), the same symptom as the DC-02 mosaic frames. Its Lambda switch changes nothing else but
    # one error message's wording (Remotion 4.0.549), so "-nr" modes set it: page tiles on the CPU, WebGL on the GPU.
    nr = "__RESERVED_IS_INSIDE_REMOTION_LAMBDA=true "
    cft = "--chrome-mode=chrome-for-testing"
    ensure_cft = "npx remotion browser ensure --chrome-mode=chrome-for-testing"
    modes = {
        "swangle": ("--gl=swangle", "npx remotion browser ensure", cpu_conc, ""),
        # DC-02 GPU test (2026-12-17, Colab L4, 240 pilot frames): angle-egl on Remotion's default headless shell
        # matched software at every frame (worst 37.9 dB) and ran 2.9x faster (79 s vs 232 s); every angle-egl run on
        # Chrome for Testing was corrupted (9.9 to 27.4 dB), with or without the no-GPU-raster switch.
        "angle-egl-shell": ("--gl=angle-egl", "npx remotion browser ensure", gpu_conc, ""),
        "angle-egl-nr": (f"--gl=angle-egl {cft}", ensure_cft, gpu_conc, nr),
        "vulkan-nr": (f"--gl=vulkan {cft}", ensure_cft, gpu_conc, nr),
        "angle-egl": (f"--gl=angle-egl {cft}", ensure_cft, gpu_conc, ""),
        "angle": ("--gl=angle", "npx remotion browser ensure", gpu_conc, ""),
        # DC-02 episode (2026-12-17, Colab L4): angle-egl failed the match (worst frame 18.7 dB, corrupted) and angle
        # could not create a WebGL context, so 12,900 frames rendered in software for hours.
        "vulkan": ("--gl=vulkan", "npx remotion browser ensure", gpu_conc, ""),
        "egl": ("--gl=egl", "npx remotion browser ensure", gpu_conc, ""),
    }
    forced = sys.argv[sys.argv.index("--gl") + 1] if "--gl" in sys.argv else job.get("gl")
    # DC-02 round 4b (2026-12-17): angle-egl on a Colab L4 passed a 48-frame smoke test, then wrote 263 corrupted
    # frames (the picture tiled into a mosaic) across an 86 s render. So a GPU mode is used only if its frames match
    # a software (swangle) reference of the same TEST frames, every frame at PSNR >= MIN_PSNR.
    # Which frames to test (job.json "test_at", start frames written by the packer): DC-02 v3.2 to v5 tested only frames
    # 0 to 119, a Blender clip, so the globe shader was never compared and rendered as speckle on the L4 (2026-12-18).
    starts = [int(f) for f in job.get("test_at") or [0]]
    win = max(1, TEST_FRAMES // len(starts))
    tests = [f"--frames={a}-{a + win - 1}" for a in starts]

    def render_test(mode: str, out: str) -> float | None:
        flags, ensure, conc, prefix = modes[mode]
        if sh(ensure, check=False, log=log).returncode:
            return None
        t0 = time.time()
        for i, test in enumerate(tests):
            part = out.replace(".mp4", f"_{i}.mp4")
            r = sh(f"{prefix}npx remotion render bundle {comp} {part} {flags}{props} {test} --concurrency={conc} --timeout={timeout_ms} --muted --crf={crf}", check=False, log=log)
            if r.returncode or not os.path.exists(os.path.join(WORK, part)):
                return None
        return time.time() - t0

    def worst_psnr(test_out: str, ref_out: str) -> float:
        return min(min_psnr(os.path.join(WORK, test_out.replace(".mp4", f"_{i}.mp4")),
                            os.path.join(WORK, ref_out.replace(".mp4", f"_{i}.mp4"))) for i in range(len(tests)))

    if forced:
        best = forced
        print(f"using {forced} (forced)", flush=True)
    else:
        t_ref = render_test("swangle", "ref.mp4")
        if t_ref is None:
            json.dump(log, open(os.path.join(out_dir, "render_log.json"), "w"), indent=1)
            raise SystemExit("software rendering (swangle) failed; see render_log.json")
        best, best_t = "swangle", t_ref
        log.append({"mode": "swangle", "test_s": t_ref})
        print(f"mode swangle (software reference): {TEST_FRAMES} frames from {starts} in {t_ref:.1f} s", flush=True)
        for mode in ("angle-egl-shell", "angle-egl-nr", "vulkan-nr", "angle-egl", "angle", "vulkan", "egl"):
            t = render_test(mode, f"test_{mode}.mp4")
            if t is None:
                continue
            worst = worst_psnr(f"test_{mode}.mp4", "ref.mp4")
            print(f"mode {mode}: {TEST_FRAMES} frames in {t:.1f} s, worst frame PSNR vs software {worst:.1f} dB", flush=True)
            log.append({"mode": mode, "test_s": t, "min_psnr_vs_swangle": worst})
            if worst >= MIN_PSNR and t < best_t:
                best, best_t = mode, t
                break  # a GPU mode matched software; the candidates are in order of proven speed
        print(f"using {best}", flush=True)
        total = job.get("frames")
        if total:
            print(f"estimated render time: about {best_t / TEST_FRAMES * int(total) / 60:.0f} min for {total} frames "
                  f"(from the {TEST_FRAMES}-frame test; the opening frames may be lighter or heavier than average)", flush=True)
    flags, _, conc, prefix = modes[best]
    rng = sys.argv[sys.argv.index("--range") + 1] if "--range" in sys.argv else ""
    fps = float(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 24.0
    frames = f" --frames={rng}" if rng else ""
    t0 = time.time()
    sh_stream(f"{prefix}npx remotion render bundle {comp} silent.mp4 {flags}{props}{frames} --concurrency={conc} --timeout={timeout_ms} --muted --crf={crf}", log)
    render_s = time.time() - t0
    flashes = count_flashes(os.path.join(WORK, "silent.mp4"))
    print(f"flash-frame runs in the render: {flashes} (0 expected; any number means check the video)", flush=True)
    log.append({"flash_runs": flashes})
    final = "silent.mp4"
    if os.path.exists(os.path.join(WORK, "audio.wav")):
        trim = ""
        if rng:  # the audio for frames A to B only, so the part plays in sync
            a, b = (int(x) for x in rng.split("-"))
            trim = f"-ss {a / fps:.4f} -t {(b - a + 1) / fps:.4f} "
        sh(f"ffmpeg -v error -y -i silent.mp4 {trim}-i audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k final.mp4", log=log)
        final = "final.mp4"
    dst = os.path.join(out_dir, job["output"])
    shutil.copy(os.path.join(WORK, final), dst)
    log.append({"mode_used": best, "render_s": render_s, "output": dst, "bytes": os.path.getsize(dst)})
    json.dump(log, open(os.path.join(out_dir, job["output"] + ".log.json"), "w"), indent=1)
    print(f"DONE {dst} ({os.path.getsize(dst) / 1e6:.1f} MB) in {render_s / 60:.1f} min with {best}; "
          f"flash-frame runs: {flashes}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
