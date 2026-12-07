"""Tests that every language is a faithful copy of English, however far along.

English is the source, as it is for the rest of Home Assistant. Another
language may lack a text: Home Assistant shows the English one instead, and
so does the spoken side, so a contribution only has to be written in English
and the translations catch up after. What `scripts/translation_status.py`
reports is that lag, and nothing here fails on it.

What a translation may not do is be wrong rather than behind: carry a key
English no longer has, which is a text nobody will ever see, or fill in a
placeholder English does not, which fails the moment the text is shown. A
language with words but no way to write a number is wrong too, because the
number would come out in another language's notation. Whether the words are
good is a matter for review; whether they fit is a matter of counting.
"""

from __future__ import annotations

import json
from pathlib import Path
from string import Formatter
from typing import Any
from unittest.mock import patch

import pytest

from custom_components.adsb_station import speech
from custom_components.adsb_station.speech import (
    _DECIMAL,
    _THOUSANDS,
    ANSWERS,
    DEFAULT_LANGUAGE,
    PHRASES,
    SECTORS,
)

INTEGRATION = Path(__file__).parent.parent / "custom_components" / "adsb_station"
TRANSLATIONS = INTEGRATION / "translations"
CARD = INTEGRATION / "frontend" / "translations"


def _load(path: Path) -> dict[str, Any]:
    """Return one translation file."""
    return json.loads(path.read_text("utf-8"))


def _flatten(tree: dict[str, Any], prefix: str = "") -> dict[str, str]:
    """Return every text in a translation file by its dotted key."""
    texts: dict[str, str] = {}
    for key, value in tree.items():
        if isinstance(value, dict):
            texts |= _flatten(value, f"{prefix}{key}.")
        else:
            texts[f"{prefix}{key}"] = value
    return texts


def _placeholders(text: str) -> set[str]:
    """Return the names a text expects to be filled in."""
    return {name for _, name, _, _ in Formatter().parse(text) if name}


def _fits(english: dict[str, str], other: dict[str, str], where: str) -> None:
    """Assert that a translation has no key English lacks, and its placeholders."""
    extra = sorted(other.keys() - english.keys())
    assert not extra, f"{where} has keys English does not: {extra}"
    for key, text in other.items():
        assert _placeholders(text) == _placeholders(english[key]), (
            f"{where} {key} fills in {sorted(_placeholders(text))}, "
            f"English fills in {sorted(_placeholders(english[key]))}"
        )


def test_english_is_the_source() -> None:
    """Test that en.json is strings.json, word for word."""
    assert _load(TRANSLATIONS / "en.json") == _load(INTEGRATION / "strings.json")


@pytest.mark.parametrize(
    "path", sorted(TRANSLATIONS.glob("*.json")), ids=lambda path: path.stem
)
def test_every_translation_fits_english(path: Path) -> None:
    """Test that a translation file has only English's keys and placeholders."""
    _fits(
        _flatten(_load(INTEGRATION / "strings.json")),
        _flatten(_load(path)),
        path.name,
    )


@pytest.mark.parametrize(
    "path", sorted(ANSWERS.glob("*.json")), ids=lambda path: path.stem
)
def test_every_spoken_language_fits_english(path: Path) -> None:
    """Test that a spoken language has only English's parts, keys and placeholders.

    Every file, also one not spoken yet because it cannot write a number.
    """
    english = _load(ANSWERS / f"{DEFAULT_LANGUAGE}.json")
    table = _load(path)
    assert set(table) <= set(english), path.name
    for part, texts in table.items():
        _fits(english[part], texts, f"{path.name} {part}")


@pytest.mark.parametrize(
    "path", sorted(CARD.glob("*.json")), ids=lambda path: path.stem
)
def test_every_card_language_fits_english(path: Path) -> None:
    """Test that the card's words have only English's keys and placeholders."""
    _fits(_load(CARD / "en.json"), _load(path), f"card {path.name}")


def test_the_card_speaks_english_in_full() -> None:
    """Test that the card's English is whole, since every gap falls back on it."""
    english = _load(CARD / "en.json")
    assert english
    assert all(isinstance(text, str) and text.strip() for text in english.values())


def test_a_spoken_language_without_numbers_answers_in_english(
    tmp_path: Path,
) -> None:
    """Test that a file a translator has not given the separators is not spoken."""
    (tmp_path / "en.json").write_text(
        json.dumps({"phrases": {}, "numbers": {"thousands": ",", "decimal": "."}})
    )
    (tmp_path / "de.json").write_text(
        json.dumps({"phrases": {}, "numbers": {"thousands": "."}})
    )
    with patch.object(speech, "ANSWERS", tmp_path):
        assert set(speech._tables()) == {"en"}


def test_english_says_everything() -> None:
    """Test that the source itself is whole, since every gap falls back on it."""
    assert set(SECTORS[DEFAULT_LANGUAGE]) == {
        "n",
        "ne",
        "e",
        "se",
        "s",
        "sw",
        "w",
        "nw",
    }
    assert all(PHRASES[DEFAULT_LANGUAGE].values())


def test_every_spoken_language_can_write_a_number() -> None:
    """Test that the number tables cover the same languages as the phrases."""
    assert set(SECTORS) <= set(PHRASES)
    assert set(_THOUSANDS) == set(PHRASES)
    assert set(_DECIMAL) == set(PHRASES)


def test_every_spoken_language_is_one_home_assistant_can_hand_over() -> None:
    """Test that a spoken language is a base code, the only kind we match.

    `language_of` reads `pt-BR` as `pt`, so a table keyed `pt-BR` would never
    be spoken. The texts in Home Assistant can carry a region; the answers cannot.
    """
    for path in ANSWERS.glob("*.json"):
        assert path.stem.isalpha(), path.name
        assert path.stem == path.stem.lower(), path.name
