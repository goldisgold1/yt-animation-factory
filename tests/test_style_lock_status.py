"""style_lock_status.py reports the next open box, unproven ticks and skipped steps (owner, 2026-12-19)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "recreate-animation-style" / "tools"))
import style_lock_status as S  # noqa: E402


def _w(tmp, body):
    p = tmp / "LOCK.md"; p.write_text(body, encoding="utf-8"); return str(p)


def test_next_open_box_is_reported(tmp_path):
    r = S.report(_w(tmp_path, "## Stage 1: Study\n- [x] a. Proof: x.md\n- [ ] b. Proof:\n## Stage 2: Sheet\n- [ ] c. Proof:\n"))
    assert r[0].startswith("STYLE LOCK: at Stage 1") and "next: b." in r[0]


def test_tick_without_proof_is_flagged(tmp_path):
    r = S.report(_w(tmp_path, "## Stage 1: Study\n- [x] a. Proof:\n"))
    assert any("no proof" in x for x in r)


def test_skipped_step_is_flagged(tmp_path):
    r = S.report(_w(tmp_path, "## Stage 1: Study\n- [ ] a. Proof:\n## Stage 3: Match\n- [x] still. Proof: s.png\n"))
    assert any("skipped step" in x for x in r)


def test_template_parses_and_starts_at_stage_1():
    t = Path(__file__).resolve().parents[1] / "skills" / "recreate-animation-style" / "templates" / "STYLE_LOCK_TEMPLATE.md"
    r = S.report(str(t))
    assert r[0].startswith("STYLE LOCK: at Stage 1") and "Reference set listed" in r[0]


def test_subsystem_sheet_from_youtube_os(tmp_path):
    body = "\n".join(["## Subsystem 0: Infra", "- [x] a. Proof: x", "## Subsystem 1b: Market set", "- [ ] b. Proof:", ""])
    r = S.report(_w(tmp_path, body))
    assert r[0].startswith("STYLE LOCK: at Subsystem 1b") and "next: b." in r[0]


def test_waiting_box_is_parked_not_next_and_not_a_skip(tmp_path):
    body = "\n".join(["## Stage 1: Study", "- [ ] sound. Waiting: Gemini quota. Proof:", "- [x] colour. Proof: c.md",
                      "- [ ] light. Proof:", "## Stage 2: Sheet", "- [ ] rows. Proof:", ""])
    r = S.report(_w(tmp_path, body))
    assert "next: light." in r[0] and any("parked" in x for x in r) and not any("skipped" in x for x in r)


def test_later_stage_never_starts_while_a_parked_box_is_open(tmp_path):
    body = "\n".join(["## Stage 1: Study", "- [ ] sound. Waiting: Gemini. Proof:", "## Stage 2: Sheet", "- [x] rows. Proof: r.md", ""])
    r = S.report(_w(tmp_path, body))
    assert any("skipped" in x for x in r)


def test_match_test_parts_run_in_parallel_but_steps_inside_a_part_do_not_skip(tmp_path):
    body = "\n".join(["## Stage 3: Match", "### Part: 3D", "- [x] step 1. Proof: a", "- [ ] step 2. Proof:",
                      "### Part: 2D", "- [x] step 1. Proof: b", "- [ ] step 2. Proof:", "- [x] step 3. Proof: c", ""])
    r = S.report(_w(tmp_path, body))
    skips = [x for x in r if "skipped" in x]
    assert len(skips) == 1 and "step 3" in skips[0]
