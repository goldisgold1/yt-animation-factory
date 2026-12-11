"""
Universal Channel-Agnostic Pre-Render Anti-Slop Linter for `recreate-animation-style`.
Detects STRUCTURAL LLM tells across ANY niche/channel (never relies on one channel's word list):
  1. Em-dashes (\u2014) or en-dashes (\u2013) in visible strings, scripts, or channel metadata
  2. Mid-word character typewriter slicing (`text.slice(0, ...)`)
  3. Dynamic self-branding watermarks (automatically reads channel name from `--channel-name` or `channel-os.json`)
  4. Bordered SaaS/HUD card helpers (`drawCard`, `cardFill`, `roundRect` text panels) unless `--allow-ui-boxes`
  5. ALL-CAPS sci-fi/corporate dashboard headers (3+ consecutive ALL-CAPS words inside fillText / JSX) unless `--allow-all-caps`
  6. Procedural `fbm(` noise used inside Earth/world-map shaders (flags fake amoeba continents; use real Natural Earth data!)
"""
import argparse, glob, json, os, re, sys


def strip_comments(src: str) -> str:
    no_block = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"//[^\n]*", "", no_block)


def extract_rendered_strings(code: str) -> list[str]:
    # Capture single/double-quoted literals passed to fillText, draw*Line, or JSX text nodes
    hits = re.findall(r"""['"]([^'"\n]{4,140})['"]""", code)
    return hits


def scan_file(path: str, channel_names: list[str], allow_ui_boxes: bool, allow_all_caps: bool) -> list[str]:
    raw = open(path, encoding="utf-8").read()
    is_code = path.endswith((".ts", ".tsx", ".js", ".jsx"))
    code = strip_comments(raw) if is_code else raw
    issues: list[str] = []

    # 1. Universal LLM dash ban
    em = code.count("\u2014")
    en = code.count("\u2013")
    if em > 0 or en > 0:
        issues.append(f"LLM em/en-dash detected (em={em}, en={en})")

    if not is_code:
        return issues

    # 2. Mid-word character slicing (excludes whole-word array `words.slice(0, ...)`!)
    if re.search(r"\b(?!words\b)\w+\.slice\(\s*0\s*,", code) and re.search(r"fillText", code):
        issues.append("Mid-word character typewriter slicing (`.slice(0, ...)` with `fillText`; use whole-word reveal)")

    # 3. Bordered SaaS/HUD card helpers (when competitor has 0 UI boxes)
    if not allow_ui_boxes:
        if re.search(r"\bdrawCard\s*\(|\bcardFill\b|P\.card\b", code):
            issues.append("Bordered SaaS/HUD card helper/token detected (forbidden when competitor uses 0 UI boxes)")

    # 4. Procedural FBM amoeba continents on Earth/planet shaders
    if re.search(r"\bEarth\b|continent|coast", code, re.I) and re.search(r"\bfbm\s*\(", code):
        issues.append("Procedural `fbm()` noise used for Earth/continents (causes AI amoeba blobs; use real Natural Earth geometry/texture)")

    # 5. Dynamic self-branding watermark & ALL-CAPS dashboard header scanner
    strings = extract_rendered_strings(code)
    caps_hits = []
    for s in strings:
        # Skip font specs, CSS, paths, URLs, GLSL
        if any(tok in s for tok in ["px ", "rgba(", "http", "/", ";", "vec3", "float ", "sans-serif", "monospace", "radial-gradient"]):
            continue
        up = s.upper()
        for cname in channel_names:
            if cname and cname.upper() in up:
                issues.append(f"Self-branding channel watermark inside video code: '{s}'")
        # Detect 3+ consecutive ALL-CAPS words (e.g. "FORCE-VECTOR TELEMETRY", "HISTORICAL ARCHIVE BRIEFING")
        if not allow_all_caps and re.search(r"\b[A-Z]{3,}(?:[- ][A-Z0-9]{2,}){2,}\b", s):
            # Ignore short pure thumbnail titles (<= 18 chars) inside *Thumb* files
            if not ("Thumb" in os.path.basename(path) and len(s.strip()) <= 20):
                caps_hits.append(s)

    if caps_hits:
        sample = caps_hits[:5]
        issues.append(f"ALL-CAPS dashboard/HUD strings ({len(caps_hits)} found, e.g. {sample}); match competitor sentence-case restraint")

    return issues


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="Directory of video source files (.ts/.tsx)")
    ap.add_argument("--channel-os", default="", help="Optional path to channel-os.json (reads channel name + scans metadata)")
    ap.add_argument("--channel-name", default="", help="Channel name to ban as an in-video watermark")
    ap.add_argument("--allow-ui-boxes", action="store_true", help="Only set if competitor Negative Style Spec allows UI boxes")
    ap.add_argument("--allow-all-caps", action="store_true", help="Only set if competitor Negative Style Spec uses ALL-CAPS UI")
    ap.add_argument("--skip-prefix", default="DizzyProof", help="Comma-separated filename prefixes of archival match tests to skip")
    args = ap.parse_args()

    channel_names = [args.channel_name] if args.channel_name else []
    files = (
        glob.glob(os.path.join(args.src, "**", "*.tsx"), recursive=True)
        + glob.glob(os.path.join(args.src, "**", "*.ts"), recursive=True)
    )
    if args.channel_os and os.path.exists(args.channel_os):
        files.append(args.channel_os)
        try:
            meta = json.load(open(args.channel_os, encoding="utf-8"))
            for k in ("channel", "name", "channelName", "brand"):
                if isinstance(meta.get(k), str):
                    channel_names.append(meta[k])
                elif isinstance(meta.get(k), dict) and isinstance(meta[k].get("name"), str):
                    channel_names.append(meta[k]["name"])
        except Exception:
            pass

    skips = [x.strip() for x in args.skip_prefix.split(",") if x.strip()]
    total = 0
    for p in sorted(set(files)):
        base = os.path.basename(p)
        if any(base.startswith(sk) for sk in skips):
            continue
        errs = scan_file(p, channel_names, args.allow_ui_boxes, args.allow_all_caps)
        if errs:
            total += len(errs)
            print(f"[FAIL] {p}")
            for e in errs:
                print(f"   * {e}")
        else:
            print(f"[PASS] {p}")

    if total > 0:
        print(f"\nUNIVERSAL ANTI-SLOP VERDICT: FAIL ({total} structural violations)")
        return 1
    print("\nUNIVERSAL ANTI-SLOP VERDICT: PASS (0 structural AI-slop tells)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
