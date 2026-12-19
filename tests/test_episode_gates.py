"""episode_gates.py blocks voice when the script is under the 8-minute floor or a gate is missing (2026-12-18)."""
import json
import subprocess
import sys
from pathlib import Path

GATES = Path(__file__).resolve().parents[1] / "scripts" / "episode_gates.py"


def _episode(tmp: Path, words: int, gate1_pass=True, minutes_row=12.0):
    for f in ("a.md", "pack.md", "spine.md", "v1.txt", "v2.txt", "v3.txt", "r1.txt", "r2.txt", "audit.txt", "humour.md",
              "ft1.txt", "ft2.txt"):
        (tmp / f).write_text("x", encoding="utf-8")
    (tmp / "script.txt").write_text(" ".join(["word"] * words), encoding="utf-8")
    (tmp / "partA.json").write_text(json.dumps({"summary": {"minutes": {"min": 8.1, "max": 31.1, "ours": minutes_row}}}),
                                    encoding="utf-8")
    g = {"gate_a": {"title": "T", "thumbnail": "TH", "evidence": "a.md"}, "research": {"pack": "pack.md"},
         "gate0": {"evidence": "spine.md", "channels": ["a", "b", "c"]},
         "gate1": {"verdicts": ["v1.txt", "v2.txt", "v3.txt"], "channels": ["a", "b", "c"], "pass": gate1_pass},
         "gate2": {"script": "script.txt", "part_a": "partA.json", "rounds": [{"verdicts": ["r1.txt", "r2.txt"]}], "pass": True},
         "stage5": {"humanizer_audit": "audit.txt", "humanizer_pass": True, "humour_pass": "humour.md",
                    "fact_trace": ["ft1.txt", "ft2.txt"], "fact_trace_clean": True}}
    (tmp / "GATES.json").write_text(json.dumps(g), encoding="utf-8")


def _run(tmp, stage="voice"):
    return subprocess.run([sys.executable, str(GATES), str(tmp), "--before", stage], capture_output=True, text=True)


def test_passes_when_every_voice_gate_is_met(tmp_path):
    _episode(tmp_path, words=2000)
    r = _run(tmp_path)
    assert r.returncode == 0, r.stdout


def test_blocks_a_short_script(tmp_path):
    _episode(tmp_path, words=960, minutes_row=5.5)
    r = _run(tmp_path)
    assert r.returncode == 1 and "8-minute floor" in r.stdout


def test_blocks_without_the_hook_sound_gate(tmp_path):
    _episode(tmp_path, words=2000, gate1_pass=False)
    r = _run(tmp_path)
    assert r.returncode == 1 and "hook sound gate not passed" in r.stdout


def test_blocks_render_without_radio_cut_and_shot_list(tmp_path):
    _episode(tmp_path, words=2000)
    r = _run(tmp_path, "render")
    assert r.returncode == 1 and "Radio cut" in r.stdout and "Shot list" in r.stdout


def test_blocks_voice_without_a_clean_fact_trace(tmp_path):
    _episode(tmp_path, words=2000)
    g = json.loads((tmp_path / "GATES.json").read_text(encoding="utf-8"))
    g["stage5"]["fact_trace_clean"] = False
    (tmp_path / "GATES.json").write_text(json.dumps(g), encoding="utf-8")
    r = _run(tmp_path)
    assert r.returncode == 1 and "Fact trace" in r.stdout


# ---- SOP v2 (2026-12-18 audit) ----
sys.path.insert(0, str(GATES.parent))
import episode_gates as EG  # noqa: E402


def test_v2_reads_scores_from_a_table_verdict(tmp_path):
    (tmp_path / "v.txt").write_text("| **Main style** | **3** | **5** | why\n| **Picture quality** | **2 / 5** | **4 / 5** | 0:05 to 0:08\n"
                                    "| Movement and pace | 3 | 5 | x\n| **Story and sound** | **3** | **4** | y\n", encoding="utf-8")
    (tmp_path / "k.json").write_text(json.dumps({"order": {"A": "reference", "B": "ours"}}), encoding="utf-8")
    sc = EG.read_scores(str(tmp_path / "v.txt"), str(tmp_path / "k.json"))
    assert sc["Main style"] == (5, 3) and sc["Picture quality"] == (4, 2) and sc["Story and sound"] == (4, 3)


def test_v2_blocks_voice_on_choppy_script(tmp_path):
    _episode(tmp_path, words=2000)
    (tmp_path / "script.txt").write_text(" ".join(["Short line here."] * 700), encoding="utf-8")   # 3 words a sentence
    g = json.loads((tmp_path / "GATES.json").read_text(encoding="utf-8"))
    g["sop_version"] = 2
    (tmp_path / "GATES.json").write_text(json.dumps(g), encoding="utf-8")
    r = _run(tmp_path)
    assert r.returncode == 1 and "words per pause point" in r.stdout and "voice sample" in r.stdout


def test_v2_blocks_render_with_a_flat_hook_and_no_preview(tmp_path):
    _episode(tmp_path, words=2000)
    shots = {"durationS": 600, "cues": {}, "shots": [{"id": "A", "type": "globe", "start": 0}, {"id": "B lava", "type": "scale", "start": 5},
                                                      {"id": "C", "type": "globe", "start": 60}]}
    (tmp_path / "shots.json").write_text(json.dumps(shots), encoding="utf-8")
    g = json.loads((tmp_path / "GATES.json").read_text(encoding="utf-8"))
    g.update({"v2_from": "render", "shot_list": {"path": "shots.json"}})
    (tmp_path / "GATES.json").write_text(json.dumps(g), encoding="utf-8")
    r = _run(tmp_path, "render")
    assert r.returncode == 1 and "flat or cartoon shot types" in r.stdout and "Preview render" in r.stdout


def test_read_scores_prefers_the_table_row_over_prose_with_a_bar(tmp_path):
    import json as _json
    rows = ["1. **Picture quality, unity** | `A 0:03` vs `B 0:04`", "", "| Category | Clip A | Clip B |", "|---|---|---|",
            "| **Main style** | **2** | **5** | x |", "| **Picture quality** | **2** | **4** | y |",
            "| **Movement and pace** | **2** | **4** | z |", "| **Story and sound** | **3** | **5** | w |"]
    v = tmp_path / "verdict.txt"
    v.write_text(chr(10).join(rows), encoding="utf-8")
    k = tmp_path / "key.json"
    k.write_text(_json.dumps({"order": {"A": "ours", "B": "reference"}}), encoding="utf-8")
    sc = EG.read_scores(str(v), str(k))
    assert sc == {"Main style": (2, 5), "Picture quality": (2, 4), "Movement and pace": (2, 4), "Story and sound": (3, 5)}


# ---- SOP v3 (2026-12-19 recheck) ----
def _v3(tmp_path, **extra):
    _episode(tmp_path, words=2000)
    g = json.loads((tmp_path / "GATES.json").read_text(encoding="utf-8"))
    g["sop_version"] = 3
    g.update(extra)
    (tmp_path / "GATES.json").write_text(json.dumps(g), encoding="utf-8")


def test_v3_blocks_voice_without_a_look_pilot(tmp_path):
    _v3(tmp_path)
    r = _run(tmp_path)
    assert r.returncode == 1 and "Look pilot" in r.stdout and "look pilot's hook" in r.stdout


def test_v3_render_blocks_hook_text_no_hero_bad_music_and_cuts_on_words(tmp_path):
    shots = {"durationS": 600, "cues": {}, "shots": [
        {"id": "A", "type": "globe", "start": 0, "labels": [{"text": "IRON"}]},
        {"id": "B", "type": "globe", "start": 5.5}, {"id": "C", "type": "globe", "start": 60}]}
    (tmp_path / "shots.json").write_text(json.dumps(shots), encoding="utf-8")
    (tmp_path / "words.json").write_text(json.dumps([[5.2, 5.9, "metal"]]), encoding="utf-8")
    (tmp_path / "music.json").write_text(json.dumps({"cues": [{"file": f"m{i}.wav"} for i in range(7)]}), encoding="utf-8")
    _v3(tmp_path, shot_list={"path": "shots.json"}, gate3={"words": "words.json"}, mix={"music_plan": "music.json"},
        preview={"owner_waiver": True})
    r = _run(tmp_path, "render")
    out = r.stdout
    assert r.returncode == 1
    assert "Text on screen in the hook" in out and "No hero render" in out and "7 music cues" in out
    assert "inside a spoken word" in out and "waiver is not accepted" in out and "note: text on screen" in out


def test_v3_hook_with_hero_clip_and_late_text_passes_those_checks(tmp_path):
    shots = {"durationS": 600, "cues": {}, "shots": [
        {"id": "A", "type": "clip", "hero": True, "start": 0},
        {"id": "B", "type": "globe", "start": 6.0, "labels": [{"text": "LATE", "at": 41}]}]}
    (tmp_path / "shots.json").write_text(json.dumps(shots), encoding="utf-8")
    (tmp_path / "words.json").write_text(json.dumps([[5.2, 5.9, "metal"]]), encoding="utf-8")
    (tmp_path / "music.json").write_text(json.dumps({"cues": [{"file": "a.wav"}, {"file": "b.wav"}, {"file": "c.wav"}]}), encoding="utf-8")
    _v3(tmp_path, shot_list={"path": "shots.json"}, gate3={"words": "words.json"}, mix={"music_plan": "music.json"})
    out = _run(tmp_path, "render").stdout
    for bad in ("Text on screen in the hook", "No hero render", "music cues, outside", "inside a spoken word"):
        assert bad not in out, bad


def _lock(tmp: Path, ticked: bool):
    box = "- [x]" if ticked else "- [ ]"
    lines = ["# lock", "## Stage 1: Study", f"{box} shot table", "## Stage 3: Match test", f"{box} rebuild",
             "## Stage 5 onward", "- [ ] story", ""]
    (tmp / "LOCK.md").write_text("\n".join(lines), encoding="utf-8")
    g = json.loads((tmp / "GATES.json").read_text(encoding="utf-8"))
    g["sop_version"] = 4
    g["style_lock"] = "LOCK.md"
    (tmp / "GATES.json").write_text(json.dumps(g), encoding="utf-8")


def test_v4_blocks_hook_until_pdf_match_test_is_done(tmp_path):
    _episode(tmp_path, words=2000)
    _lock(tmp_path, ticked=False)
    r = _run(tmp_path, "hook")
    assert r.returncode == 1 and "Locked work order stage 1" in r.stdout and "stage 3" in r.stdout


def test_v4_lock_passes_when_stages_1_to_4_ticked(tmp_path):
    _episode(tmp_path, words=2000)
    _lock(tmp_path, ticked=True)
    r = _run(tmp_path, "hook")
    assert "Locked work order" not in r.stdout, r.stdout


def test_v4_blocks_when_lock_file_missing(tmp_path):
    _episode(tmp_path, words=2000)
    g = json.loads((tmp_path / "GATES.json").read_text(encoding="utf-8"))
    g["sop_version"] = 4
    (tmp_path / "GATES.json").write_text(json.dumps(g), encoding="utf-8")
    r = _run(tmp_path, "hook")
    assert r.returncode == 1 and "Locked work order (Flodit PDF page 3): missing" in r.stdout


def test_v4_score_floor_is_4_even_when_reference_scores_low(tmp_path):
    (tmp_path / "v.txt").write_text("| Main style | 3 | 3 | x\n| Picture quality | 3 | 4 | x\n| Movement and pace | 4 | 4 | x\n"
                                    "| Story and sound | 4 | 4 | x\n", encoding="utf-8")
    (tmp_path / "k.json").write_text(json.dumps({"order": {"A": "reference", "B": "ours"}}), encoding="utf-8")
    pairs = [{"verdict": "v.txt", "key": "k.json", "channel": c, "moment": "hook"} for c in ("a", "b")]
    old = EG.Check(str(tmp_path), {"sop_version": 3})
    EG.check_pairs(old, pairs, "pilot", "sop", {"hook"})
    new = EG.Check(str(tmp_path), {"sop_version": 4})
    EG.check_pairs(new, pairs, "pilot", "sop", {"hook"})
    assert not any("Main style" in f for f in old.fails)          # v3 let 3 against 3 pass
    assert any("Main style 3 against 3" in f for f in new.fails)  # v4 follows PDF section 15 check 4
