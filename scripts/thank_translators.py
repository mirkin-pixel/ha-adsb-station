"""Name the translators of the next release in its draft.

Weblate's pull requests are squashed into one commit by its bot, so the
translators are only in the commits of those pull requests. This finds the
ones merged since the last release and writes their names into the thanks
line of the draft that Release Drafter just made.

    python scripts/thank_translators.py <release id>
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

WEBLATE = "https://hosted.weblate.org/engage/ads-b-station/"
PLACEHOLDER = f"the translators on [Weblate]({WEBLATE})."
NOT_A_PERSON = {"Hosted Weblate", "Anonymous"}


def _gh(*args: str) -> str:
    """Return what the GitHub CLI prints."""
    return subprocess.run(
        ["gh", *args], check=True, capture_output=True, text=True
    ).stdout


def translators(since: str, owner: str) -> list[str]:
    """Return who translated in a Weblate pull request merged after since."""
    numbers = json.loads(
        _gh(
            "pr",
            "list",
            "--state",
            "merged",
            "--json",
            "number",
            "--search",
            f"author:app/hosted-weblate merged:>{since}",
        )
    )
    names: set[str] = set()
    for pull in numbers:
        commits = _gh(
            "api",
            f"repos/{{owner}}/{{repo}}/pulls/{pull['number']}/commits",
            "--paginate",
            "--jq",
            ".[].commit.author.name",
        )
        names.update(name for name in commits.splitlines() if name)
    return sorted(names - NOT_A_PERSON - {owner})


def listed(names: list[str]) -> str:
    """Return names as English writes a list of them."""
    return names[0] if len(names) == 1 else f"{', '.join(names[:-1])} and {names[-1]}"


def main() -> None:
    """Write the names into the draft, when there are any."""
    release = sys.argv[1]
    since = _gh(
        "release", "view", "--json", "publishedAt", "--jq", ".publishedAt"
    ).strip()
    names = translators(since, os.environ["OWNER"])
    body = _gh("api", f"repos/{{owner}}/{{repo}}/releases/{release}", "--jq", ".body")
    if not names or PLACEHOLDER not in body:
        return
    body = body.replace(PLACEHOLDER, f"{PLACEHOLDER[:-1]}: {listed(names)}.", 1)
    _gh(
        "api",
        "--method",
        "PATCH",
        f"repos/{{owner}}/{{repo}}/releases/{release}",
        "-f",
        f"body={body}",
    )


if __name__ == "__main__":
    main()
