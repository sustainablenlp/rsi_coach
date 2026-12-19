"""Prepare and commit a local release version without publishing it."""

import os
import re
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

from release_version import PROJECT_ROOT, VERSION_FILE, read_version, release_tag


BUMP_INDEX = {"major": 0, "minor": 1, "patch": 2}
PROJECT_TABLE = re.compile(rb"^\[project\][ \t]*(?:#[^\r\n]*)?\r?$", re.MULTILINE)
TABLE_HEADER = re.compile(rb"^[ \t]*\[", re.MULTILINE)
VERSION_LINE = re.compile(rb"^([ \t]*version[ \t]*=[ \t]*)(['\"])([0-9.]+)\2(?=[ \t]*(?:#|\r?$))", re.MULTILINE)


def git(*args: str, capture_output: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=PROJECT_ROOT, check=True, capture_output=capture_output)


def verify_version_file_clean() -> None:
    git("ls-files", "--error-unmatch", "--", str(VERSION_FILE), capture_output=True)
    if git("status", "--porcelain", "--", str(VERSION_FILE), capture_output=True).stdout:
        raise ValueError("pyproject.toml has staged or unstaged changes. Review them before preparing a release.")


def bump_version(version: str, bump: str) -> str:
    index = BUMP_INDEX[bump]
    parts = list(map(int, version.split(".")))
    parts[index:] = [parts[index] + 1] + [0] * (len(parts) - index - 1)
    return ".".join(map(str, parts))


def replace_version(contents: bytes, current: str, updated: str) -> bytes:
    """Edit only the [project] version value and reparse the resulting TOML."""
    section = PROJECT_TABLE.search(contents)
    if section is None:
        raise ValueError("Could not locate the [project] section in pyproject.toml")
    next_table = TABLE_HEADER.search(contents, section.end())
    end_of_section = next_table.start() if next_table else len(contents)
    match = VERSION_LINE.search(contents, section.end(), end_of_section)
    if match is None or match[3].decode("ascii") != current:
        raise ValueError("Could not locate the project.version assignment in pyproject.toml")
    start, end = match.span(3)
    result = contents[:start] + updated.encode("ascii") + contents[end:]
    if read_version(result) != updated:
        raise ValueError("The prepared project version could not be verified")
    return result


def write_atomically(path: Path, contents: bytes) -> None:
    """Replace the manifest only after its complete new contents are written."""
    mode = path.stat().st_mode
    with NamedTemporaryFile(dir=path.parent, prefix=".release-", delete=False) as target:
        temporary = Path(target.name)
        try:
            target.write(contents)
            target.flush()
            temporary.chmod(mode)
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def main() -> int:
    path = PROJECT_ROOT / VERSION_FILE
    try:
        verify_version_file_clean()
        original = path.read_bytes()
        current = read_version(original)
        print(f"Current version: {current}")
        bump = input("Version bump (minor or major): ").strip().lower()
        if bump not in ("minor", "major"):
            raise ValueError("Choose minor or major. The workflow prepares patch releases.")
        updated = bump_version(current, bump)
        tag = release_tag(updated)
        prepared = replace_version(original, current, updated)
        print(f"{VERSION_FILE}: {current} -> {updated}\nProposed tag: {tag}")
        default_message = f"chore(release): prepare {tag}"
        message = input(f"Commit message [{default_message}]: ").strip() or default_message
        verify_version_file_clean()
        if path.read_bytes() != original:
            raise ValueError("pyproject.toml changed during release preparation. Start again.")
        write_atomically(path, prepared)
    except (EOFError, KeyboardInterrupt):
        print("\nRelease preparation cancelled.", file=sys.stderr)
        return 1
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"Release preparation failed: {error}", file=sys.stderr)
        return 1

    try:
        git("commit", "--only", "-m", message, "--", str(VERSION_FILE))
    except (OSError, subprocess.CalledProcessError):
        print("Git could not commit the release. The prepared pyproject.toml is available for review.", file=sys.stderr)
        return 1
    print(f"Review and merge the release commit. After CI passes on main, the release workflow will create {tag}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
