"""Install the test dependencies at the versions Home Assistant itself ships.

The `homeassistant` package on PyPI leaves most of what its integrations need
unpinned. Home Assistant pins those in its own `package_constraints.txt`, so a
real installation always runs one known set, but a plain `pip install` takes
the newest of each instead. Then a release of, say, habluetooth that Home
Assistant has not moved to yet breaks every test overnight, and hassil drifts
away from the version that reads the sentence files at home.

So this installs `requirements_test.txt` with the constraints of the Home
Assistant version pytest-homeassistant-custom-component pins. That version is
read from the package, so it follows along when Dependabot bumps it.

    python scripts/install_test_deps.py
"""

from __future__ import annotations

from importlib.metadata import requires
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS = ROOT / "requirements_test.txt"
PLUGIN = "pytest-homeassistant-custom-component"
CONSTRAINTS = (
    "https://raw.githubusercontent.com/home-assistant/core/"
    "{version}/homeassistant/package_constraints.txt"
)


def pip_install(*args: str) -> None:
    """Run pip install in the Python running this script."""
    subprocess.run([sys.executable, "-m", "pip", "install", *args], check=True)


def plugin_requirement() -> str:
    """Return the line of requirements_test.txt that pins the plugin."""
    for line in REQUIREMENTS.read_text("utf-8").splitlines():
        if line.startswith(f"{PLUGIN}=="):
            return line.strip()
    raise SystemExit(f"{REQUIREMENTS.name} does not pin {PLUGIN}")


def home_assistant_version() -> str:
    """Return the Home Assistant version the installed plugin pins."""
    for requirement in requires(PLUGIN) or []:
        if match := re.fullmatch(r"homeassistant==(\S+)", requirement.strip()):
            return match.group(1)
    raise SystemExit(f"{PLUGIN} does not pin homeassistant")


def main() -> None:
    """Install the plugin alone to learn its Home Assistant, then the rest."""
    pip_install("--no-deps", plugin_requirement())
    version = home_assistant_version()
    print(f"Installing against the constraints of Home Assistant {version}")
    pip_install("-r", str(REQUIREMENTS), "-c", CONSTRAINTS.format(version=version))


if __name__ == "__main__":
    main()
