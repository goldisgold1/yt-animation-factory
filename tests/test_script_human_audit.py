"""Behaviour tests for skills/skill-script-humanizer/tools/script_human_audit.py."""
import importlib.util
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "skills" / "skill-script-humanizer" / "tools" / "script_human_audit.py"

spec = importlib.util.spec_from_file_location("script_human_audit", TOOL)
sha = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sha)

# A hook written for the ear: varied rhythm, short punches, no figures at all.
CURIOUS_HOOK = (
    "There is a moon out past Jupiter that should not have a magnetic field. "
    "It does. "
    "When a spacecraft flew past it years ago, the instruments on board started picking up something nobody had planned for, and the team spent weeks checking whether the readings were a mistake. "
    "They weren't. "
    "Something deep inside that frozen world is still moving, still warm, still working like the engine of a living planet. "
    "So why is it hiding under a shell of ice? "
    "And what else is down there? "
    "To answer that, we have to go back to the moment the signal first appeared, and follow it all the way down. "
    "It gets stranger. "
    "Much stranger."
)


def test_curious_hook_with_no_figures_passes(capsys):
    assert sha.audit_text(CURIOUS_HOOK) == 0
    out = capsys.readouterr().out
    assert "VERDICT: PASS" in out
    assert "/min" in out  # the number count is still reported, for information


def test_false_precision_read_aloud_fails(capsys):
    text = CURIOUS_HOOK + " Its orbit takes exactly 7.155 days, and the inner one takes 1.769 days."
    assert sha.audit_text(text) == 1
    out = capsys.readouterr().out
    assert "FALSE PRECISION" in out
    assert "7.155" in out


def test_one_decimal_place_is_not_false_precision(capsys):
    text = CURIOUS_HOOK + " That is about 5.2 times farther from the Sun than we are."
    assert sha.audit_text(text) == 0


def test_dashes_still_fail(capsys):
    text = CURIOUS_HOOK.replace("It does.", "It does " + chr(0x2014) + " really.")
    assert sha.audit_text(text) == 1
    assert "DASHES" in capsys.readouterr().out


def test_cliche_still_fails(capsys):
    text = "Buckle up. " + CURIOUS_HOOK
    assert sha.audit_text(text) == 1
    assert "CLICHES" in capsys.readouterr().out


# Written exactly as PDF section 5 asks: full sentences, mostly 6 to 25 words, varied length, no punchlines.
PDF_STYLE = (
    "Far beyond the asteroid belt, a frozen moon is hiding something that should have died billions of years ago. "
    "Scientists noticed it almost by accident. "
    "A spacecraft passing close by picked up a magnetic signal that only a living, churning core can make. "
    "That idea sounded impossible at first, because a world this cold and this far from the Sun should have gone quiet long ago. "
    "So the team checked their instruments again and again. "
    "The signal did not go away, and over the next few years other missions found the same thing. "
    "Something under the ice is still moving. "
    "To understand why, we have to follow that signal down through the crust and into the dark ocean below it."
)


def test_pdf_style_full_sentences_pass_and_rhythm_is_information_only(capsys):
    assert sha.audit_text(PDF_STYLE) == 0
    out = capsys.readouterr().out
    assert "technical" in out.lower() and "not a story verdict" in out.lower()


def test_digits_in_the_voice_are_flagged_but_do_not_fail(capsys):
    text = CURIOUS_HOOK + " It is 5,268 kilometers across, beating Mercury by 389 kilometers."
    assert sha.audit_text(text) == 0
    out = capsys.readouterr().out
    assert "WRITE NUMBERS AS SPOKEN" in out and "5,268" in out
