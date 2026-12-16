"""Print the app release tag and validate an optional incoming tag."""

import re
import sys
import tomllib
from pathlib import Path


with (Path(__file__).resolve().parents[1] / "pyproject.toml").open("rb") as config:
    version = tomllib.load(config)["project"]["version"]
if not re.fullmatch(r"\d+\.\d+\.\d+", version):
    raise SystemExit(f"Expected a MAJOR.MINOR.PATCH release version, got {version!r}")

tag = f"v{version}"
if len(sys.argv) > 1 and sys.argv[1] != tag:
    raise SystemExit(f"Release tag {sys.argv[1]!r} does not match {tag!r}")
print(tag)
