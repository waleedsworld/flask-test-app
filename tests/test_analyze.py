"""Unit tests for the pure `analyze` text-statistics helper."""

import pytest

from app import WORDS_PER_MINUTE, analyze


def test_returns_all_expected_keys():
    result = analyze("Anything at all")
    assert set(result) == {
        "characters",
        "characters_no_spaces",
        "words",
        "sentences",
        "reading_seconds",
        "reversed",
    }


def test_empty_string_is_all_zeroes():
    result = analyze("")
    assert result["characters"] == 0
    assert result["characters_no_spaces"] == 0
    assert result["words"] == 0
    assert result["sentences"] == 0
    assert result["reading_seconds"] == 0
    assert result["reversed"] == ""


def test_whitespace_only_counts_no_words():
    result = analyze("   \n\t  ")
    assert result["words"] == 0
    assert result["sentences"] == 0
    assert result["characters_no_spaces"] == 0
    # Raw characters still count every whitespace glyph.
    assert result["characters"] == len("   \n\t  ")


def test_characters_include_spaces_but_no_spaces_excludes_all_whitespace():
    result = analyze("a b\tc\nd")
    assert result["characters"] == 7
    assert result["characters_no_spaces"] == 4


@pytest.mark.parametrize(
    "text, expected",
    [
        ("hello", 1),
        ("hello world", 2),
        ("one two three four", 4),
        ("don't stop", 2),
        ("well-known author", 2),
        ("year 2026 rocks", 3),
    ],
)
def test_word_count_variants(text, expected):
    assert analyze(text)["words"] == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("One sentence.", 1),
        ("One. Two! Three?", 3),
        ("Wait... really?", 2),
        ("No terminator here", 1),
        ("Mix. Of? Marks! Yes.", 4),
    ],
)
def test_sentence_count_variants(text, expected):
    assert analyze(text)["sentences"] == expected


def test_reversed_is_exact_mirror():
    assert analyze("abc123")["reversed"] == "321cba"


def test_reversed_preserves_unicode():
    text = "café 🚀 déjà"
    result = analyze(text)
    assert result["reversed"] == text[::-1]
    assert result["characters"] == len(text)


@pytest.mark.parametrize(
    "word_count, expected_seconds",
    [
        (WORDS_PER_MINUTE, 60),
        (WORDS_PER_MINUTE // 2, 30),
        (WORDS_PER_MINUTE * 2, 120),
    ],
)
def test_reading_time_scales_with_word_count(word_count, expected_seconds):
    text = " ".join(["word"] * word_count)
    assert analyze(text)["reading_seconds"] == expected_seconds


def test_leading_and_trailing_whitespace_does_not_change_word_count():
    assert analyze("  hello world  ")["words"] == analyze("hello world")["words"]
