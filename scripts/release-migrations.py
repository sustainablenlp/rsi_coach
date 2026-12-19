"""Plan production migrations and bind backup approval to that exact plan."""

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen


MIGRATIONS = Path(__file__).resolve().parents[1] / "supabase" / "migrations"
VERSION = re.compile(r"[0-9]{14}")
FILENAME = re.compile(r"([0-9]{14})_[A-Za-z0-9_-]+\.sql")
MIGRATION_ENVIRONMENT = "production-migrations"


def get_json(url, token):
    request = Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/json"})
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def pending_migrations(project_ref):
    if not re.fullmatch(r"[a-z0-9]{20}", project_ref):
        raise ValueError("Set SUPABASE_PROJECT_REF to the production project reference")
    files = {}
    for path in sorted(MIGRATIONS.glob("*.sql")):
        match = FILENAME.fullmatch(path.name)
        if not match or match[1] in files:
            raise ValueError(f"Unexpected or duplicate migration filename: {path.name}")
        files[match[1]] = path.name
    if not files:
        raise ValueError("No migration files found")
    history = get_json(
        f"https://api.supabase.com/v1/projects/{project_ref}/database/migrations",
        os.environ["SUPABASE_MIGRATIONS_READ_TOKEN"],
    )
    if not isinstance(history, list) or any(
        not isinstance(row, dict) or not isinstance(row.get("version"), str)
        or not VERSION.fullmatch(row["version"]) for row in history
    ):
        raise ValueError("Unexpected Supabase migration history response")
    applied = {row["version"] for row in history}
    if applied - files.keys():
        raise ValueError("Production contains migrations absent from this release")
    pending = sorted(files.keys() - applied)
    if applied and pending and pending[0] < max(applied):
        raise ValueError("Production migration history has a gap before its latest version")
    return [files[version] for version in pending]


def plan_id(project_ref, pending):
    identity = [os.environ[name] for name in ("GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "RELEASE_COMMIT")]
    return hashlib.sha256(json.dumps([project_ref, identity, pending]).encode()).hexdigest()[:20]


def require_backup_review(expected_plan):
    url = (f'{os.environ["GITHUB_API_URL"]}/repos/{os.environ["GITHUB_REPOSITORY"]}'
           f'/actions/runs/{os.environ["GITHUB_RUN_ID"]}/approvals')
    reviews = get_json(url, os.environ["GH_TOKEN"])
    pattern = re.compile(rf"backup: {re.escape(expected_plan)} \S.*")
    if not isinstance(reviews, list) or not any(
        review.get("state") == "approved"
        and any(env.get("name") == MIGRATION_ENVIRONMENT for env in review.get("environments", []))
        and any(pattern.fullmatch(line.strip()) for line in (review.get("comment") or "").splitlines())
        for review in reviews
    ):
        raise ValueError(f"Missing migration approval with a backup reference. Expected: backup: {expected_plan} <reference>")


def main(mode):
    project_ref = os.environ["SUPABASE_PROJECT_REF"]
    pending = pending_migrations(project_ref)
    if mode == "plan":
        identifier = plan_id(project_ref, pending)
        with open(os.environ["GITHUB_OUTPUT"], "a") as output:
            print(f"pending={'true' if pending else 'false'}", f"plan_id={identifier}", sep="\n", file=output)
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as summary:
            print("### Production migration plan", file=summary)
            if pending:
                for migration in pending:
                    print(f"- `{migration}`", file=summary)
                print(f"\nApprove in `{MIGRATION_ENVIRONMENT}` with the comment "
                      f"`backup: {identifier} <backup or restore point reference>`.", file=summary)
            else:
                print("\nNo pending migrations.", file=summary)
    elif mode == "confirm":
        expected = os.environ["EXPECTED_MIGRATION_PLAN_ID"]
        if not pending or plan_id(project_ref, pending) != expected:
            raise ValueError("Migration plan changed. Re-run the entire workflow to obtain a new approval.")
        require_backup_review(expected)
    elif mode == "verify":
        if pending:
            raise ValueError("Production still has pending migrations. Traffic was not switched.")
    else:
        raise ValueError("Expected plan, confirm, or verify")


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except (ValueError, KeyError, URLError, TimeoutError) as error:
        raise SystemExit(str(error)) from None
