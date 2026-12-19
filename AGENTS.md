# RSI Coach repository guide

- Use `make venv` and `make resolve-requirements` for Python and npm setup. Use `make tests` for Python unit tests, `make test-rls` for database policy checks, and `make run-dev` for local Supabase and the app.
- Keep `app.py` as the HTTP entry point and let the Study and Recruiting modules own validation, queries, and writes. `database/` owns PostgreSQL access and `auth/` owns server-side Supabase Auth.
- Put browser code in `frontend/`. Local HTTP routes and Vercel must expose the same asset paths. Keep the browser code framework-free and the API same-origin.
- Keep branch deployment checks local. When validating generated paths, resolve both the temporary directory and its output path before comparing them so macOS aliases such as `/var` and `/private/var` compare correctly.
- PRs and feature branch pushes run local deployment checks only. Production jobs must depend on the release verification gate, which accepts release tags or successful push CI on `main` from this repository.
- Default to owner-only auth. Enable password sign-in and open test enrollment only in explicit local Dev. Keep updates retry-safe and preserve fields that the UI could not load. For example, omit unavailable recruiting areas from a payload and send a blank string only to clear a specific area.
- Bind browser API requests to the account that owns the active view. Prevent concurrent submissions from one form and send only edited fields to preserve changes from other tabs. Protected-route smoke checks must make authenticated requests so they exercise dispatch and database reads. Production readiness uses the same read queries as the API so schema incompatibilities block traffic promotion.
- Make schema changes through `supabase/migrations/`. Dev runs local Supabase. Prod runs on Vercel and hosted Supabase. Keep credentials and local data out of Git.
- When consuming Supabase CLI output, verify flags and JSON shape on the pinned CLI and backend. For the local Docker backend use `status --output-format json`. Validate the complete allowlist before replacing a generated environment file.
- Record architecture and setup changes in `README.md` and session state in `status.md` and `claude_cur_progress.md`. Follow the installed `cookiecutter` skill for reusable Makefile, CI, release, and module conventions.
