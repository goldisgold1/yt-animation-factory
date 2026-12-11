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

SPOKEN_NUMBER_RE = re.compile(
    r"\b(?:(?:one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|"
    r"thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
    r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|"
    r"hundred|thousand|million|billion|trillion|zero|half|quarter|"
    r"first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)"
    r"(?:[\s-]+(?:and\s+)?(?:one|two|three|four|five|six|seven|eight|nine|ten|"
    r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen|"
    r"twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety|"
    r"hundred|thousand|million|billion|trillion))*)\b",
    re.IGNORECASE,
)

CONCRETE_NUMBER_UNITS = re.compile(
    r"\b(degrees|celsius|fahrenheit|kelvin|kilometers|meters|centimeters|millimeters|"
    r"miles|feet|inches|seconds|minutes|hours|days|weeks|months|years|centuries|"
    r"percent|grams|kilograms|pounds|tons|watts|volts|joules|nanometers|hertz|"
    r"dollars|thousand|million|billion|trillion|hundred|times|levels|rules|laws)\b",
    re.IGNORECASE,
)

def count_concrete_numbers(clean: str) -> int:
    digit_hits = re.findall(r"\b\d[\d,\.%:]*\b", clean)
    spoken_hits = []
    for m in SPOKEN_NUMBER_RE.finditer(clean):
        phrase = m.group(0).strip()
        after = clean[m.end():m.end() + 40]
        if (" " in phrase or "-" in phrase or
            re.search(r"\b(hundred|thousand|million|billion|trillion)\b", phrase, re.I) or
            CONCRETE_NUMBER_UNITS.search(after)):
            spoken_hits.append(phrase)
    return len(digit_hits) + len(spoken_hits)

def audit_text(text: str, target_wpm: float = 160.0):
    em_dash_cnt = text.count("\u2014")
    en_dash_cnt = text.count("\u2013")
    dbl_dash_cnt = text.count(" -- ")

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
    num_cnt = count_concrete_numbers(clean)
    nums_per_min = num_cnt / max(0.25, est_min)

    found_cliches = [c for c in BANNED_AI_CLICHES if c in low]
    found_kids = [k for k in KID_WORDS if k in low]
    not_just_cnt = len(re.findall(r"\b(isn't|is not|not) just\b", low))

    failures = []
    if em_dash_cnt > 0 or en_dash_cnt > 0 or dbl_dash_cnt > 0:
        failures.append(
            f"BANNED LLM DASHES (em_dash={em_dash_cnt}, en_dash={en_dash_cnt}, double_dash={dbl_dash_cnt}; replace with periods, commas, or stacked lines)"
        )
    if found_cliches:
        failures.append(f"BANNED AI CLICHES ({len(found_cliches)}): {found_cliches}")
    if found_kids:
        failures.append(f"KIDDIE WORDS ({len(found_kids)}): {found_kids}")
    if not_just_cnt > 1:
        failures.append(f"TOO MANY 'not just X, it's Y' AI crutches ({not_just_cnt} > 1)")
    if nums_per_min < 2.5:
        failures.append(f"LOW CONCRETE NUMBER DENSITY ({nums_per_min:.1f}/min < 2.5/min; add real data/times/studies)")
    if std < 4.2 and len(sents) >= 8:
        failures.append(f"FLAT ROBOTIC SENTENCE RHYTHM (std={std:.2f} < 4.2; mix long vivid setups with 2-4w punchlines)")
    if len(sents) >= 8 and not (12.0 <= short_pct <= 45.0):
        failures.append(f"OFF-BALANCE SHORT PUNCHLINES ({short_pct:.1f}% <=5w; target 15-38%)")

    print(
        f"Words: {wc} (~{est_min:.2f} min @ {int(target_wpm)} WPM) | Sents: {len(sents)} | Avg: {avg:.1f}w | "
        f"StdDev: {std:.2f} | <=5w: {short_pct:.1f}% | Numbers: {num_cnt} ({nums_per_min:.1f}/min) | Dashes: {em_dash_cnt + en_dash_cnt}"
    )
    if failures:
        print("VERDICT: FAIL (REWRITE REQUIRED)")
        for f in failures:
            print("  *", f)
        return 1
    print("VERDICT: PASS (HUMAN-GRADE SCRIPT)")
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python script_human_audit.py <script_file.txt>")
        sys.exit(2)
    txt = open(sys.argv[1], encoding="utf-8").read()
    sys.exit(audit_text(txt))
