import math, re, sys

BANNED_AI_CLICHES = [
    "have you ever wondered", "ever wondered", "picture this", "imagine this",
    "buckle up", "strap in", "let's dive in", "dive into", "what if i told you",
    "here's the twist", "here's the kicker", "here's the crazy part",
    "spoiler alert", "plot twist", "let's break it down", "mind-blowing", "mind blowing",
    "game-changer", "game changer", "not a tech startup", "tech startup",
    "trust the process", "january gym membership", "complaint with hr", "hr department",
    "rent-free", "rent free", "billionaire mode", "boss mode", "essential employee",
    "couch potatoes", "main character energy", "delve", "unlock", "unleash",
    "furthermore", "moreover", "in conclusion", "at the end of the day",
    "testament to", "tapestry", "symphony of", "like and subscribe", "hit that bell",
]

KID_WORDS = ["tummy ache", "boo-boo", "hooray", "yay!", "hey kids", "little kids", "for kids"]

def audit_text(text: str, target_wpm: float = 160.0):
    clean = re.sub(r"\s+", " ", text).strip()
    low = clean.lower()
    words = clean.split()
    wc = len(words)
    est_min = wc / target_wpm
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", clean) if len(s.strip()) > 1]
    lens = [len(s.split()) for s in sents]
    avg = sum(lens) / max(1, len(lens))
    var = sum((l - avg) ** 2 for l in lens) / max(1, len(lens))
    std = math.sqrt(var)
    short_pct = sum(1 for l in lens if l <= 5) / max(1, len(lens)) * 100.0
    nums = re.findall(r"\b\d[\d,\.%:]*\b", clean)
    nums_per_min = len(nums) / max(0.25, est_min)

    found_cliches = [c for c in BANNED_AI_CLICHES if c in low]
    found_kids = [k for k in KID_WORDS if k in low]
    not_just_cnt = len(re.findall(r"\b(isn't|is not|not) just\b", low))

    failures = []
    if found_cliches:
        failures.append(f"BANNED AI CLICHES ({len(found_cliches)}): {found_cliches}")
    if found_kids:
        failures.append(f"KIDDIE WORDS ({len(found_kids)}): {found_kids}")
    if not_just_cnt > 1:
        failures.append(f"TOO MANY 'not just X, it's Y' AI crutches ({not_just_cnt} > 1)")
    if nums_per_min < 2.5:
        failures.append(f"LOW CONCRETE NUMBER DENSITY ({nums_per_min:.1f}/min < 2.5/min — add real data/times/studies)")
    if std < 4.2 and len(sents) >= 8:
        failures.append(f"FLAT ROBOTIC SENTENCE RHYTHM (std={std:.2f} < 4.2 — mix long vivid setups with 2-4w punchlines)")
    if len(sents) >= 8 and not (12.0 <= short_pct <= 45.0):
        failures.append(f"OFF-BALANCE SHORT PUNCHLINES ({short_pct:.1f}% <=5w; target 15-38%)")

    print(f"Words: {wc} (~{est_min:.2f} min @ {int(target_wpm)} WPM) | Sents: {len(sents)} | Avg: {avg:.1f}w | StdDev: {std:.2f} | <=5w: {short_pct:.1f}% | Numbers: {len(nums)} ({nums_per_min:.1f}/min)")
    if failures:
        print("VERDICT: FAIL — REWRITE REQUIRED!")
        for f in failures:
            print("  -", f)
        return 1
    print("VERDICT: PASS — HUMAN-GRADE SCRIPT!")
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python script_human_audit.py <script_file.txt>")
        sys.exit(2)
    txt = open(sys.argv[1], encoding="utf-8").read()
    sys.exit(audit_text(txt))
