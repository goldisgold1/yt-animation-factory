import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))

from check_take_text import diff, tokens  # noqa: E402


def test_spelled_and_digit_numbers_match():
    script = "heats up to about four hundred and thirty degrees Celsius".split()
    heard = "heats up to about 430 degrees Celsius.".split()
    assert diff(script, heard) == []


def test_percent_and_hyphenated_numbers_match():
    assert tokens(["eighty-five", "percent", "of"]) == tokens(["85%", "of"])


def test_lone_percent_sign_folds_into_the_number():
    assert diff("about eighty-five percent of".split(), "about 85 % of".split()) == []


def test_ordinals_possessives_and_split_names_match():
    script = "on the twenty-first of November BepiColombo like the other rocky planets' and a third as wide".split()
    heard = "on the 21st of November, Bepi Colombo like the other rocky planets and a third as wide".split()
    assert diff(script, heard) == []


def test_missing_word_is_reported():
    script = "the core reaches about eighty five percent of the way".split()
    heard = "the core reaches eighty five percent of the way".split()
    problems = diff(script, heard)
    assert len(problems) == 1 and "about" in problems[0]


def test_changed_name_is_reported():
    problems = diff("Europe's orbiter MPO and Japan's Mio".split(), "Europe's orbiter MPO and Japan's Neo".split())
    assert len(problems) == 1 and "mio" in problems[0] and "neo" in problems[0]
