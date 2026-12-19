# Progress

## Completed

- Corrected the framework-free Vercel API route depths after inspecting the failed release artifact. Verified a local Vercel CLI 69.2.0 build produces all three route depths; all 30 unit tests passed. Added safe smoke HTTP status/error diagnostics and POST-entry logging without logging credentials or raw request targets.

- Restricted production release verification to release tags and successful push CI on `main` from this repository. PR checks remain local.
- Fixed stale Study edits and added authenticated local API reads to the deployment smoke check.
- Added `make check-deployment` and wired it into PR, push, and tag verification. It checks Vercel static build output, function routing, and local PostgreSQL connectivity.
- Made automatic patch preparation the default and removed manual tagging steps from the README. Production staging requires a recorded environment approval.
- Audited the production release instructions against the workflow and documented project setup, environment variables, migration approvals, and post-promotion sign-in verification.
- Fixed the `make run-dev` status exporter to accept flat and nested Supabase CLI JSON, report missing settings, and preserve the previous local environment file when export fails.
- Updated `make release` to prepare an interactive local version commit. It prepares minor and major bumps. The opt-in automatic release workflow prepares patches after successful main CI, honors merged manual versions, and calls the shared production workflow.
- Fixed the four branch review findings covering cross-tab account races, duplicate form submissions, stale opportunity fields, and production database readiness.
- Added target verification, an approval tied to the pending migration plan, and a read-only database readiness gate before Vercel promotion. Documented app rollback and separate database recovery decisions.

- Added Make launcher alias, push/PR CI, and a version-tag release workflow that tests with local Supabase, then builds and promotes a single Vercel Prod deployment. Updated the setup and promotion runbook in the README.
- Fixed the owner-auth default, out-of-order list responses, and accidental recruiting note deletion. Study and Recruiting `PUT` requests now preserve timestamps on retries without intervening changes.
- Implemented Study Library and Recruiting UI/API.
- Added local Supabase Dev and hosted Supabase/Vercel Prod setup with versioned PostgreSQL migrations.
- Added email/password signup/sign-in, session persistence/refresh, and sign-out through Supabase Auth.
- Moved browser auth into `frontend/auth/` and kept server Auth under `auth/`. Dev supports email/password and optional configured providers. Hosted sign-in offers Google and GitHub and API access requires the approved owner UUID.
- Local app startup filters Supabase status output to URL, publishable key, and database URL; OAuth client secrets remain in the local Supabase startup process. Updated the cookiecutter skill with modularization, abstraction, and separation-of-duty guidance.
- Applied Miakito-inspired visual language (cool canvas, sage/forest palette, rounded dashboard panels) to both main app areas without changing workflow behavior.
- Moved the static browser app into `frontend/`; updated explicit route handling, import paths, README architecture, and cookiecutter guidance.
- Split backend and browser logic by feature. Removed the SQLite adapter and legacy schema test. Added Vercel static output configuration. Ten unit tests passed.
- Added server-side bearer-token validation and per-request PostgreSQL `authenticated` role/JWT claim scoping.
- Added owner IDs, explicit grants, RLS policies for study materials, opportunities, recruiting details, and conversations.
- Added pgTAP tests for cross-user reads, forged ownership, and owner reassignment. The tag-triggered workflow runs unit and RLS checks before staging production.

## Decisions

- Use the verified Supabase Auth user ID as the row owner. Never use user-editable metadata for access control.
- The browser receives only the Supabase publishable key. The Vercel `DATABASE_URL` stays server-side; every app transaction switches to the authenticated role so PostgreSQL RLS still applies.
- Child recruiting records must match both the caller's `user_id` and the parent opportunity owner.
- Auth redirect allow-lists are separate for localhost and the production domain.

## TODO

- Run SQL/RLS tests and manual Auth flow against local Supabase after Docker starts.
- Add browser/system e2e tests for signup, login, logout, and row isolation.
- Pre-enroll the owner and configure hosted Supabase Auth and Vercel as documented. Configure the production approval gates and opt in to automatic patches when ready. Verify both providers resolve to the same owner UUID.

## Notes

- Production migration/deployment has not been run.
