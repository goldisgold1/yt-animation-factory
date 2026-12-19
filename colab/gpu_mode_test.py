"""Find a GPU render setup on Colab that draws frames correctly (and how fast), by matching against software.

Why (DC-02, 2026-12-17): on a Colab L4, Chrome's angle-egl GPU path wrote corrupted (tiled mosaic) frames, about 1 in 8,
and the angle path could not create a WebGL context, so the 9 minute episode rendered on the CPU for 5 hours.
This test renders the same frames in several GPU setups and compares each frame with the software (swangle) render,
which is correct. A setup passes only if every frame matches (PSNR >= MIN_PSNR); the fastest passing one should
become the job default (put its "gl", "chrome_mode" and "concurrency" in job.json or pass them to the job script).

In Colab (a GPU runtime, separate from any runtime that is rendering), with this file, remotion_render_job.py and a
job zip in /content:
    !python /content/gpu_mode_test.py /content/<job>.zip [frames]      # frames default 0-239
Prints one line per setup: name, seconds, worst-frame PSNR, PASS or FAIL; and a JSON summary at the end.
"""
from __future__ import annotations

import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import remotion_render_job as rj  # noqa: E402

CFT = "--chrome-mode=chrome-for-testing"
ENSURE_CFT = "npx remotion browser ensure --chrome-mode=chrome-for-testing"
ENSURE = "npx remotion browser ensure"

# Remotion adds --disable-gpu-rasterization only inside its AWS Lambda, to "prevent duplicated horizontal strips"
# (Remotion issue 11428): the same symptom as our mosaic frames. The Lambda switch changes nothing else except the
# wording of one out-of-memory error (checked in Remotion 4.0.549: open-browser.js, screenshot-task.js), so setting
# it turns that fix on: page tiles are drawn on the CPU while WebGL stays on the GPU.
NO_GPU_RASTER = "__RESERVED_IS_INSIDE_REMOTION_LAMBDA=true "

# name, flags, browser setup, concurrency, command prefix (environment)
SETUPS = [
    ("angle-egl cft x6 no-gpu-raster", f"--gl=angle-egl {CFT}", ENSURE_CFT, 6, NO_GPU_RASTER),  # most likely fix
    ("angle-egl cft x12 no-gpu-raster", f"--gl=angle-egl {CFT}", ENSURE_CFT, 12, NO_GPU_RASTER),
    ("vulkan cft x6 no-gpu-raster", f"--gl=vulkan {CFT}", ENSURE_CFT, 6, NO_GPU_RASTER),
    ("angle-egl cft x6", f"--gl=angle-egl {CFT}", ENSURE_CFT, 6, ""),     # the one that corrupted on DC-02
    ("angle-egl cft x2", f"--gl=angle-egl {CFT}", ENSURE_CFT, 2, ""),     # fewer tabs sharing the GPU
    ("angle-egl cft x1", f"--gl=angle-egl {CFT}", ENSURE_CFT, 1, ""),
    ("angle-egl shell x6", "--gl=angle-egl", ENSURE, 6, ""),               # default headless shell instead of CfT
    ("angle cft x6", f"--gl=angle {CFT}", ENSURE_CFT, 6, ""),
    ("vulkan cft x6", f"--gl=vulkan {CFT}", ENSURE_CFT, 6, ""),
    ("vulkan shell x6", "--gl=vulkan", ENSURE, 6, ""),
    ("egl cft x6", f"--gl=egl {CFT}", ENSURE_CFT, 6, ""),
]


def main() -> int:
    zip_path = sys.argv[1]
    frames = sys.argv[2] if len(sys.argv) > 2 else "0-239"
    log: list = []
    job = rj.prepare(zip_path, log)
    comp, crf = job["composition"], job.get("crf", 16)
    props = f" --props={job['props']}" if job.get("props") else ""
    timeout_ms = int(job.get("timeout_ms", 180000))
    cpus = os.cpu_count() or 4

    def render(flags: str, ensure: str, conc: int, out: str, prefix: str = "") -> float | None:
        if rj.sh(ensure, check=False, log=log).returncode:
            return None
        t0 = time.time()
        r = rj.sh(f"{prefix}npx remotion render bundle {comp} {out} {flags}{props} --frames={frames} --concurrency={conc} "
                  f"--timeout={timeout_ms} --muted --crf={crf}", check=False, log=log)
        return time.time() - t0 if r.returncode == 0 and os.path.exists(os.path.join(rj.WORK, out)) else None

    t_ref = render("--gl=swangle", ENSURE, max(2, cpus), "ref.mp4")
    if t_ref is None:
        print("software reference failed; see the output above", flush=True)
        return 1
    print(f"RESULT software (swangle x{max(2, cpus)}): {t_ref:.1f} s for frames {frames}", flush=True)
    results = [{"setup": f"swangle x{max(2, cpus)}", "seconds": round(t_ref, 1), "min_psnr": 99.0, "pass": True}]
    for name, flags, ensure, conc, prefix in SETUPS:
        out = "t_" + name.replace(" ", "_") + ".mp4"
        t = render(flags, ensure, conc, out, prefix)
        if t is None:
            print(f"RESULT {name}: did not render", flush=True)
            results.append({"setup": name, "seconds": None, "min_psnr": None, "pass": False})
            continue
        worst = rj.min_psnr(os.path.join(rj.WORK, out), os.path.join(rj.WORK, "ref.mp4"))
        ok = worst >= rj.MIN_PSNR
        print(f"RESULT {name}: {t:.1f} s, worst frame PSNR {worst:.1f} dB, {'PASS' if ok else 'FAIL'}", flush=True)
        results.append({"setup": name, "flags": flags, "env": prefix.strip(), "concurrency": conc, "seconds": round(t, 1),
                        "min_psnr": round(worst, 1), "pass": ok})
    passing = [r for r in results[1:] if r["pass"]]
    best = min(passing, key=lambda r: r["seconds"]) if passing else None
    print("SUMMARY " + json.dumps({"frames": frames, "results": results, "fastest_passing": best}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
