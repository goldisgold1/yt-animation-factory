import glob, os, re, sys

BANNED_UI_STRINGS = [
    "DIZZY COSMOS",
    "LEVEL 00",
    "LEVEL 07",
    "FORCE-VECTOR TELEMETRY",
    "ACCELEROMETER READOUT",
    "GENERAL RELATIVITY VERDICT",
    "UPPER OPTICAL RESONATOR",
    "LOWER OPTICAL RESONATOR",
    "ZERO PULL",
    "SCHOOL BELIEF:",
]

BANNED_CODE_PATTERNS = [
    (r"text\.slice\(\s*0\s*,", "Mid-word character typewriter slicing (use whole-word fade reveal instead)"),
    (r"\bdrawCard\s*\(", "Bordered SaaS/HUD dashboard card helper (use borderless floating Inter typography on #000000)"),
    (r"\bcardFill\b", "Bordered SaaS/HUD card fill token (banned in minimalist physics cinema)"),
]


def strip_comments(src: str) -> str:
    no_block = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    return re.sub(r"//[^\n]*", "", no_block)


def scan_file(path: str) -> list[str]:
    raw = open(path, encoding="utf-8").read()
    code = strip_comments(raw) if path.endswith((".ts", ".tsx")) else raw
    issues: list[str] = []

    em = code.count("\u2014")
    en = code.count("\u2013")
    if em > 0 or en > 0:
        issues.append(f"Em/en-dash in rendered code/JSON (em={em}, en={en})")

    if path.endswith((".ts", ".tsx")):
        up = code.upper()
        for s in BANNED_UI_STRINGS:
            if s in up:
                issues.append(f"Banned HUD/watermark string '{s}'")
        for pat, reason in BANNED_CODE_PATTERNS:
            if re.search(pat, code):
                issues.append(reason)

    return issues


def main() -> int:
    repo = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
    targets = (
        glob.glob(os.path.join(repo, "studio", "src", "dizzy_cosmos_3d", "**", "*.tsx"), recursive=True)
        + glob.glob(os.path.join(repo, "studio", "src", "dizzy_cosmos_3d", "**", "*.ts"), recursive=True)
        + [
            os.path.join(repo, "niches", "dizzy-cosmos", "channel-os.json"),
            os.path.join(repo, "niches", "dizzy-cosmos", "projects", "DC-01-gravity", "01-SCRIPT-DC-01.txt"),
            os.path.join(repo, "niches", "dizzy-cosmos", "projects", "DC-01-gravity", "02-VOICE-DC-01.txt"),
            os.path.join(repo, "niches", "dizzy-cosmos", "projects", "DC-01-gravity", "05-PACKAGE-DC-01.md"),
        ]
    )

    total_issues = 0
    for p in sorted(set(targets)):
        if not os.path.exists(p):
            continue
        # Only gate active production DC-01+ components & channel data (skip legacy match-test archival files if any)
        base = os.path.basename(p)
        if base.startswith("DizzyProof"):
            continue
        errs = scan_file(p)
        rel = os.path.relpath(p, repo)
        if errs:
            total_issues += len(errs)
            print(f"[FAIL] {rel}")
            for e in errs:
                print(f"   * {e}")
        else:
            print(f"[PASS] {rel}")

    if total_issues > 0:
        print(f"\nVISUAL ANTI-SLOP VERDICT: FAIL ({total_issues} violations found)")
        return 1
    print("\nVISUAL ANTI-SLOP VERDICT: PASS (0 em-dashes, 0 HUD boxes, 0 watermarks, 0 mid-word slicing)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
