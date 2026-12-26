"""Install the test dependencies at the versions Home Assistant itself ships.

A plain pip install takes the newest of everything Home Assistant leaves
unpinned, so a new release of, say, habluetooth can break every test overnight.
This installs with Home Assistant's own package_constraints.txt instead, for
the version pytest-homeassistant pins.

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
PLUGIN = "pytest-homeassistant"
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
