# Work status

## Current state

- Corrected the framework-free Vercel API route depths after inspecting the failed release artifact. Verified a local Vercel CLI 69.2.0 build produces all three route depths; all 30 unit tests passed. Added safe smoke HTTP status/error diagnostics and POST-entry logging without logging credentials or raw request targets.

- Added an explicit production event gate. PRs and feature branch pushes remain limited to local, secret-free CI checks.
- Addressed the release review. Study edits preserve untouched fields from other tabs, and PR deployment checks authenticate a disposable local account and verify real Study and Recruiting reads.
- CI now runs a local deployment smoke check on pull requests and pushes. Tagged releases rerun the same checks before contacting production.
- Expanded the production release runbook with Vercel and Supabase project setup, a runtime and release credential map, and the manual OAuth check on the live domain.
- Fixed local startup for Supabase CLI status responses with a flat variable map. The Dev launcher reads the pinned CLI's JSON status output and replaces `.env.local` only after validating all required settings.
- Addressed the branch review: bound outgoing browser requests to the active account, guarded concurrent form submissions, preserved omitted opportunity fields on repeatable edits, and made release readiness execute the application's database reads.
- The release now checks the staged app's production database connection, lists pending migrations, requires a plan-bound backup approval for schema changes, and verifies owner-scoped database reads before assigning traffic.

- Aligned Make and GitHub Actions with the installed `cookiecutter` skill. `make run` aliases local Dev. `make release` prepares a local version commit interactively. After successful main CI, the opt-in release workflow bumps the patch or honors a prepared minor/major version, pushes the matching tag, and calls the existing gated production workflow. Manual tag pushes remain available. GitHub Actions verifies the release with local Supabase on the runner, then builds and stages once in Vercel Prod after approval. It applies hosted Supabase migrations before promoting that deployment.
- Addressed review findings: Auth defaults to owner-only, Study and Recruiting ignore superseded list responses, and `PUT` updates avoid writes when the submitted values already match. Recruiting updates preserve omitted area notes and clear only explicitly blank areas.
- Study Library and Recruiting UI/API run on a shared Supabase PostgreSQL schema in Dev and Prod.
- Dev supports Supabase email/password signup and optional configured social providers. Hosted sign-in uses Google and GitHub and requires the configured owner's Supabase user UUID. The browser auth code lives in `frontend/auth/` and token verification lives in `auth/server.py`.
- Study and Recruiting own their backend logic in `study/` and `recruiting/`. Their browser code lives in separate modules under `frontend/`. `app.py` coordinates HTTP requests. Dev and Prod use native PostgreSQL exclusively and Supabase migrations own the schema.
- Updated the UI styling with Miakito-inspired cool neutrals, botanical green accents, and rounded card surfaces across Study and Recruiting.
- Moved browser assets into `frontend/`, updated server static routes and app module imports, and extended the cookiecutter modularization guidance.
- API routes require and server-validate Supabase bearer tokens. Database requests carry verified claims in a transaction and run under the `authenticated` PostgreSQL role.
- Added `user_id` ownership columns, explicit table/sequence grants, and RLS policies for all four tables. Recruiting child policies also enforce parent opportunity ownership.
- Added pgTAP coverage for cross-user visibility, forged owner inserts, and owner transfer attempts. The tag-triggered GitHub workflow runs unit and RLS checks before production migration and deployment.

## Active work / blockers

- Local PostgreSQL/RLS tests still need execution: Docker Desktop is installed but its daemon was stopped at last check.
- Production owner enrollment, provider credentials, Vercel variables, and Auth redirect URLs need configuration before release.
- CI/CD requires GitHub production environment credentials. Configure both production reviewer policies and the release probe secret before enabling release credentials. Workflow deployment is pending.
- Browser/system end-to-end tests remain to add.

## Verification

- All 25 unit tests passed after the review fixes. A loopback smoke with simulated Supabase confirmed authenticated dispatch, failure when an authenticated route is missing, and test account cleanup. Live Supabase remains unverified locally because Docker was stopped.
- The PR deployment smoke passed its static build and actual loopback HTTP checks with synthetic local configuration. The live Supabase portion was blocked locally by the missing Docker daemon socket.
- Automatic release checks passed against a temporary Git remote. They covered patch bumping, stale CI, honoring an explicit version, preserving existing tags, and retrying after main had advanced. Workflow YAML and shell syntax checks passed. Hosted GitHub and production deployment were not exercised.
- Confirmed that the pinned Supabase CLI returns flat settings on the running local stack. The fixed exporter produced the three required variables, and a read-only local PostgreSQL query succeeded with the exported configuration. All 24 unit tests passed.
- Interactive release checks passed in temporary Git repositories for all three bumps, cancellation, a dirty manifest, dependency setup failure, and a rejected commit. Checks also confirmed that unrelated edits are preserved and the prepared version matches the tag validator.
- All 21 unit tests passed, including partial opportunity retries and missing columns in the readiness probe. Targeted browser-module checks confirmed account binding and duplicate submission handling. Docker was unavailable for a live local Supabase run.
- `make VENV=.venv312 PYTHON=python3.12 tests` passed (13 tests), including hosted Auth without Vercel system variables and no-op or targeted area updates. JavaScript syntax and simulated out-of-order response checks passed locally.
- SQL RLS and browser sign-in changes still need validation against a running local Supabase stack. Docker Desktop could not be opened in this session, and `docker info` reports no daemon socket.
- No hosted production migration/deployment has been run.

## Next steps

1. Start Docker Desktop/OrbStack, run `make test-rls`, then run `make run-dev` and test signup/sign-in and the Study/Recruiting flows.
2. Add browser/system e2e coverage for sign-up, login, logout, and data isolation.
3. Configure production Supabase and Vercel variables, redirect URLs, and GitHub reviewer policies. Automatic patch releases are on by default and can be paused with `AUTO_PATCH_RELEASE=false`. Use `make release` for a deliberate minor or major bump.

## Key decisions

- Supabase Auth uses email/password in Dev and Google/GitHub in Prod. Both production provider identities should resolve to the same pre-enrolled owner UUID.
- The API validates access tokens with Supabase Auth and scopes each PostgreSQL transaction to `authenticated` with verified `auth.uid()` claims.
- Authorization is owner-per-row; no admin, shared records, or service-role application access.
- RLS protects parent and child recruiting records in local and hosted Supabase alike.
