"""Share the app's version format between release preparation and tag validation."""

import re
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:
    raise SystemExit("Release tooling needs Python 3.11 or newer. Try: make release VENV=.venv-release PYTHON=python3.12") from None


PROJECT_ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = Path("pyproject.toml")
SEMVER = re.compile(r"(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)")


def read_version(contents: bytes) -> str:
    """Read the canonical project version and require a plain SemVer release."""
    try:
        version = tomllib.loads(contents.decode("utf-8"))["project"]["version"]
    except KeyError as error:
        raise ValueError("Missing project.version in pyproject.toml") from error
    if not isinstance(version, str) or not SEMVER.fullmatch(version):
        raise ValueError(f"Expected a MAJOR.MINOR.PATCH release version, got {version!r}")
    return version


def release_tag(version: str) -> str:
    return f"v{version}"
