#!/usr/bin/env python3
"""
Pack any episode or render job folder into a clean, self-contained `rover_job.zip`
ready to upload & render on Google Colab GPU (`Rover_Colab_GPU_Renderer.ipynb`).
"""
import argparse, zipfile
from pathlib import Path

SKILL_TOOLS = Path(__file__).resolve().parent

def pack_job(job_dir: Path, entry_script: Path, out_zip: Path, extra_files=None):
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=3) as zf:
        zf.write(entry_script, arcname="run_colab_render.py")
        for tool_name in ("colab_cuda_compositor.py", "verify_rover_gates.py"):
            tp = SKILL_TOOLS / tool_name
            if tp.exists():
                zf.write(tp, arcname=tool_name)
        for p in sorted(job_dir.rglob("*")):
            if p.is_file() and p.suffix.lower() in (".png", ".jpg", ".wav", ".json", ".py", ".mp4"):
                if any(part.startswith(("_chunks", "stills")) for part in p.relative_to(job_dir).parts):
                    continue
                if p.resolve() == out_zip.resolve() or p.resolve() == entry_script.resolve():
                    continue
                zf.write(p, arcname=str(p.relative_to(job_dir).as_posix()))
        if extra_files:
            for src_p, arc_name in extra_files:
                zf.write(Path(src_p), arcname=arc_name)
    print(f"Packed Colab job: {out_zip} ({out_zip.stat().st_size / (1024*1024):.2f} MB)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--job-dir", required=True)
    ap.add_argument("--entry", required=True)
    ap.add_argument("--out-zip", required=True)
    args = ap.parse_args()
    pack_job(Path(args.job_dir), Path(args.entry), Path(args.out_zip))
