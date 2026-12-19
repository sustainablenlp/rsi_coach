"""Prepare and tag the current CI-verified main revision."""

import os
import subprocess
import sys

from prepare_release import bump_version, git, replace_version, verify_version_file_clean, write_atomically
from release_version import PROJECT_ROOT, SEMVER, VERSION_FILE, read_version, release_tag


MAIN = "refs/heads/main"
ORIGIN_MAIN = "refs/remotes/origin/main"
BOT = "github-actions[bot]"
SOURCE_TRAILER = "Release-Source: "
RUN_TRAILER = "Release-Run: "


def git_output(*args: str) -> str:
    return git(*args, capture_output=True).stdout.decode().strip()


def tag_commit(tag: str) -> str:
    return git_output("rev-list", "-n", "1", f"refs/tags/{tag}")


def release_from_run(tested: str, run_id: str, tags: list[str], tip: str) -> tuple[str, str] | None:
    """Recover the tag recorded by this run even if main has since advanced."""
    tested_contents = git("show", f"{tested}:{VERSION_FILE}", capture_output=True).stdout
    tested_version = read_version(tested_contents)
    for version in (tested_version, bump_version(tested_version, "patch")):
        tag = release_tag(version)
        if tag not in tags:
            continue
        annotation = git_output("for-each-ref", "--format=%(contents:body)", f"refs/tags/{tag}").splitlines()
        if RUN_TRAILER + run_id not in annotation or SOURCE_TRAILER + tested not in annotation:
            continue
        commit = tag_commit(tag)
        git("merge-base", "--is-ancestor", commit, tip)
        return tag, commit
    return None


def prepare(tested: str) -> tuple[str, str] | None:
    """Publish the approved main version or create a single patch commit and tag."""
    git("fetch", "--tags", "origin", f"{MAIN}:{ORIGIN_MAIN}")
    tip = git_output("rev-parse", ORIGIN_MAIN)
    run_id = os.environ["GITHUB_RUN_ID"]
    tags = git_output("tag", "--list", "v*").splitlines()
    previous = release_from_run(tested, run_id, tags, tip)
    if previous:
        return previous
    path = PROJECT_ROOT / VERSION_FILE
    if git_output("rev-parse", "HEAD") != tip:
        print("Main advanced after checkout. Its CI run will handle the release.")
        return None
    original = path.read_bytes()
    version = read_version(original)
    tag = release_tag(version)
    if tip != tested:
        print("The tested commit is no longer the tip of main. Skipping release.")
        return None

    if tag in tags and tag_commit(tag) == tip:
        print(f"{tag} already points to this commit. Skipping release.")
        return None

    verify_version_file_clean()
    if tag in tags:
        version_before_bump = version
        version = bump_version(version, "patch")
        tag = release_tag(version)
    else:
        version_before_bump = None
    released = [tuple(map(int, name[1:].split("."))) for name in tags if SEMVER.fullmatch(name[1:])]
    if released and tuple(map(int, version.split("."))) <= max(released):
        raise ValueError(f"{tag} must be newer than every existing release tag")

    if version_before_bump:
        write_atomically(path, replace_version(original, version_before_bump, version))
        git("-c", f"user.name={BOT}", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
            "commit", "--only", "-m", f"chore(release): prepare {tag}", "-m", SOURCE_TRAILER + tested,
            "--", str(VERSION_FILE))
    release_commit = git_output("rev-parse", "HEAD")
    if release_tag(read_version(path.read_bytes())) != tag:
        raise ValueError("Release version does not match the proposed tag")

    if release_commit != tested and git_output("show", "-s", "--format=%P", release_commit) != tested:
        raise ValueError("Release commit is not a direct fast-forward from the tested revision")
    if git_output("ls-remote", "--exit-code", "origin", MAIN).split()[0] != tested:
        print("Main advanced during release preparation. Its CI run will handle the release.")
        return None
    git("-c", f"user.name={BOT}", "-c", "user.email=41898282+github-actions[bot]@users.noreply.github.com",
        "tag", "-a", tag, release_commit, "-m", f"Release {tag}",
        "-m", f"{RUN_TRAILER}{run_id}\n{SOURCE_TRAILER}{tested}")
    git("push", "--atomic", "origin", f"{release_commit}:{MAIN}", f"refs/tags/{tag}")
    return tag, release_commit


if __name__ == "__main__":
    try:
        result = prepare(os.environ["TESTED_SHA"])
        if result:
            with open(os.environ["GITHUB_OUTPUT"], "a") as output:
                print(f"tag={result[0]}\ncommit={result[1]}", file=output)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Automatic release preparation failed: {error}") from None
