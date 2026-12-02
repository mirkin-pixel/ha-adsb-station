"""Tests for naming the translators in the draft of the next release."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).parent.parent / "scripts" / "thank_translators.py"


def _script() -> ModuleType:
    """Load the script the way the workflow runs it."""
    spec = importlib.util.spec_from_file_location("thank_translators", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _commits(*commits: tuple[str, str]) -> str:
    """Return commits as the GitHub CLI prints them, one a line."""
    return "".join(f"{json.dumps(commit)}\n" for commit in commits)


def test_the_names_are_written_as_a_list() -> None:
    """Test that one, two and three names read the way English lists them."""
    script = _script()
    assert script.listed(["Ann"]) == "Ann"
    assert script.listed(["Ann", "Bo"]) == "Ann and Bo"
    assert script.listed(["Ann", "Bo", "Cy"]) == "Ann, Bo and Cy"


def test_only_people_other_than_the_owner_are_thanked(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Test that Weblate itself, anonymous changes and the owner are left out."""
    script = _script()
    answers = {
        "pr": json.dumps([{"number": 1}, {"number": 2}]),
        "pulls/1/": _commits(
            ("Hosted Weblate", "Co-authored-by: Daniel Nylander <d@weblate>"),
            ("mirkin-pixel", "Fix a typo"),
        ),
        "pulls/2/": _commits(
            ("Ann", "Translate"),
            (
                "Hosted Weblate",
                "chore(l10n): update\n\n"
                "Co-authored-by: Anonymous <a@weblate>\n"
                "Co-authored-by: Lajos Gáspár <l@weblate>",
            ),
        ),
    }

    def gh(*args: str) -> str:
        if args[0] == "pr":
            return answers["pr"]
        return next(text for key, text in answers.items() if key in args[1])

    monkeypatch.setattr(script, "_gh", gh)
    assert script.translators("2026-11-21", "mirkin-pixel") == [
        "Ann",
        "Daniel Nylander",
        "Lajos Gáspár",
    ]
