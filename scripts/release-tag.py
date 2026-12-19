"""Print the app release tag and validate an optional incoming tag."""

import sys

from release_version import PROJECT_ROOT, VERSION_FILE, read_version, release_tag


try:
    tag = release_tag(read_version((PROJECT_ROOT / VERSION_FILE).read_bytes()))
except (OSError, ValueError) as error:
    raise SystemExit(str(error)) from None
if len(sys.argv) > 1 and sys.argv[1] != tag:
    raise SystemExit(f"Release tag {sys.argv[1]!r} does not match {tag!r}")
print(tag)
