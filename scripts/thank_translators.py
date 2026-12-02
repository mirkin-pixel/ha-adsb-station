"""Name the translators of the next release in its draft.

Weblate squashes its changes into one commit of its own, so the translators
are only in the Co-authored-by lines of the commits in its pull requests. This finds the
ones merged since the last release and writes their names into the thanks
line of the draft that Release Drafter just made.

    python scripts/thank_translators.py <release id>
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys

WEBLATE = "https://hosted.weblate.org/engage/ads-b-station/"
PLACEHOLDER = f"the translators on [Weblate]({WEBLATE})."
NOT_A_PERSON = {"Hosted Weblate", "Anonymous"}
CO_AUTHOR = re.compile(r"^Co-authored-by: (.+?) <", re.MULTILINE)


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
            ".[].commit | [.author.name, .message]",
        )
        for line in commits.splitlines():
            author, message = json.loads(line)
            names.add(author)
            names.update(CO_AUTHOR.findall(message))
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
