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

    # Figures with 2+ decimal places read aloud ("7.155") sound like a spec sheet, not a person.
    # Round them in the voice and show exact figures on screen (Flodit PDF sections 5 and 7).
    false_precision = re.findall(r"\b\d+\.\d{2,}\b", clean)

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
    if false_precision:
        failures.append(
            f"FALSE PRECISION READ ALOUD ({len(false_precision)}): {false_precision[:8]} "
            "(round it in the voice, e.g. 'about seven days'; put exact figures on screen)"
        )
    # Number density is printed below for information only. It is never a pass or fail:
    # a hook stuffed with figures to meet a density floor is what failed Dizzy Cosmos DC-01.
    # Rhythm is craft, not a hard limit (DOCUMENTARY-ADDENDUM A5): reported as notes, never a fail.
    # Flodit PDF section 5: "full sentences, usually 6 to 25 words long ... vary the length".
    notes = []
    if std < 4.2 and len(sents) >= 8:
        notes.append(f"FLAT RHYTHM? sentence length spread {std:.2f} (vary the length; read it aloud)")
    digit_numbers = [d for d in re.findall(r"\b\d[\d,]*(?:\.\d)?\b", clean) if d not in false_precision]
    if digit_numbers:
        notes.append(
            f"WRITE NUMBERS AS SPOKEN ({len(digit_numbers)}): {digit_numbers[:8]} "
            "(PDF section 5: write them the way the narrator says them, round them, show exact digits on screen)"
        )

    print(
        f"Words: {wc} (~{est_min:.2f} min @ {int(target_wpm)} WPM) | Sents: {len(sents)} | Avg: {avg:.1f}w | "
        f"StdDev: {std:.2f} | <=5w: {short_pct:.1f}% | Numbers: {num_cnt} ({nums_per_min:.1f}/min) | Dashes: {em_dash_cnt + en_dash_cnt}"
    )
    for n in notes:
        print("  note:", n)
    if failures:
        print("VERDICT: FAIL (REWRITE REQUIRED)")
        for f in failures:
            print("  *", f)
        return 1
    print("VERDICT: PASS (technical text check only, not a story verdict: read it aloud and run the hook sound test)")
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python script_human_audit.py <script_file.txt>")
        sys.exit(2)
    txt = open(sys.argv[1], encoding="utf-8").read()
    sys.exit(audit_text(txt))
