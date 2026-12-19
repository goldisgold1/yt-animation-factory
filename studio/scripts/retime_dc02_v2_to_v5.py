"""Re-time the DC-02 picture v2 shot list to the expressive re-voice (soundtrack v5).

Why (2026-12-18): the v2 cue spec names words as the v2 take's Whisper heard them. The re-voiced take is heard
slightly differently in a few places ("half way" became "halfway"), so a few cues need the new spelling or count.
This applies those patches to a copy of the spec and runs make_shot_cues.py on the v5 words and length.

Usage (repo root): python studio/scripts/retime_dc02_v2_to_v5.py [--shots studio/props/dc02_episode_v2.shots.json]
Exits with make_shot_cues' error if a cue is still not found; add the fix to PATCH and run again."""
import argparse
import json
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SPEC = os.path.join(REPO, "studio", "props", "dc02_episode_v2_cues.txt")
SPEC_V5 = os.path.join(REPO, "studio", "props", "dc02_episode_v2_cues_v5.txt")
WORDS = os.path.join(REPO, "studio", "props", "dc02_episode_v5_words.json")
PARTS = r"C:\Users\Administrator\Videos\spacerace_study\dc02_mix\v5\parts.json"

# cue name -> new right-hand side (only cues whose word is heard differently in the v5 take)
PATCH = {
    "halfway": "halfway#1",
    # Whisper spells its / it's differently between the takes, so these counts land on other occurrences
    "b713": "it's#8",     # "Its crust buckled into"
    "b1282": "its#6",     # "its magnetic field pulled"
    "b1438": "it's#13",   # "It's only the second mission"
    "b1467": "its#8",     # "Its radio experiment and"
}
# Check after any re-voice: scratch compare of the next three words at every cue in both takes (DC-02: 271 cues,
# 4 wrong occurrences of its / it's, all fixed above).

ap = argparse.ArgumentParser()
ap.add_argument("--shots", default=os.path.join(REPO, "studio", "props", "dc02_episode_v2.shots.json"))
a = ap.parse_args()

lines = []
for line in open(SPEC, encoding="utf-8").read().splitlines():
    m = re.match(r"^(\S+)(\s*=\s*)(.*)$", line)
    if m and not line.lstrip().startswith("#") and m.group(1) in PATCH:
        line = f"{m.group(1)}{m.group(2)}{PATCH[m.group(1)]}"
    lines.append(line)
open(SPEC_V5, "w", encoding="utf-8").write("\n".join(lines) + "\n")

parts = json.load(open(PARTS, encoding="utf-8"))["parts"]
duration = round(parts["body_05"][1] + 5.0, 2)  # the v5 mix ends 5 s after the last word (music_plan_v5 "end")
r = subprocess.run([sys.executable, os.path.join(REPO, "scripts", "make_shot_cues.py"), "--words", WORDS,
                    "--spec", SPEC_V5, "--shots", a.shots, "--duration", str(duration)], cwd=REPO)
print("duration", duration)
sys.exit(r.returncode)
