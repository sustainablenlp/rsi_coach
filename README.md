# RSI Coach

RSI Coach is a local-first workspace for turning interview preparation into an organized, reusable knowledge base. It brings two sides of the job search together: the material you are studying and the opportunities you are evaluating.

## The pitch

Interview prep is spread across saved links, scattered notes, and conversations that are hard to compare later. RSI Coach gives you one private workspace to capture what you are learning, track which topics need more review, and keep a structured record of each recruiting process. Search and sorting help turn those raw notes into the next useful action: revisit a low-confidence topic, follow up with a recruiter, or compare what matters across opportunities.

The product is intentionally personal and evidence-aware. Study confidence describes your own understanding. Recruiting area entries and conversation notes record what you have heard or observed; they are not presented as verified company facts.

## Product and workflow

The app has two primary sections:

### Study Library

- Save a title and link, then organize it with an open-text category and sub-category.
- Add personal study notes and rate confidence as `Low`, `Medium`, or `High`.
- Browse from an expandable category/sub-category tree beside the materials list; category selections combine with title/note search and confidence filters to narrow results. Sort low-confidence material first for review.
- Edit a saved material as your understanding changes.

### Recruiting

- Create one opportunity for each company and role, with a job link, status, and general notes.
- Add free-text notes for each job-search area: location, remote/hybrid and in-office policy, H-1B sponsorship, Green Card/EB-2 sponsorship, compensation, WLB, culture, benefits, layoffs/stability, red flags, interview process, role scope, team, and other details.
- Append a dated conversation entry after each recruiter or interviewer interaction. Contact, contact role, and notes are recorded separately so a later call does not replace earlier context.
- Search across opportunity, area, and conversation notes; filter by status or populated area; sort by recent activity, company, or a selected area's value.
- Expand an opportunity to review its area details and conversation history.

### A typical session

1. Add resources to the Study Library while researching or practicing.
2. Set confidence honestly and use the low-confidence sort to pick the next review item.
3. Add an opportunity when a role enters consideration.
4. Fill in job-specific area notes as you learn about the role and company.
5. Log each recruiter/interviewer conversation on its own date, then search or compare notes when deciding what to ask or do next.

## Environments and release

The project has two tiers. Both use PostgreSQL and the same Supabase migration history; the local tier runs on the developer's machine and the production tier uses hosted services.

| Tier | App | Database and identity | Purpose |
| --- | --- | --- | --- |
| Dev | Python HTTP server at `http://127.0.0.1:8000` | Local Supabase stack: PostgreSQL and Auth, persisted in local Docker volumes | Daily development, integration checks, and system/e2e testing against production-like services. |
| Prod | Vercel Python Function | Hosted Supabase PostgreSQL and Auth | Shared hosted app and persistent production data. |

`make run-dev` starts the local Supabase stack, applies pending committed migrations without discarding existing records, writes only the app's local URL, publishable key, and database URL to ignored `.env.local`, and runs the local app. Supabase's secret and service-role keys are not copied into the app environment. Docker (or another Docker-compatible runtime) must be running. `make stop-dev` stops the services; Docker volumes persist. `make reset-dev-db` is an explicit destructive reset that recreates the local schema and seed state. Local Supabase credentials and test users are separate from production.

If the status export reports missing connection settings, check that the local Supabase services are running and retry `make run-dev`. The launcher replaces `.env.local` only once it has all three settings.

### CI and releases

Dev runs on your machine through `make run-dev` with local Supabase Auth and PostgreSQL. [CI](.github/workflows/ci.yml) runs `make tests check-deployment` on pushes and pull requests using an isolated local Supabase stack on the runner. To see the result before merging, look for **CI / Unit, RLS, and deployment checks** in the PR checks. You can run `make check-deployment` locally with Docker running.

The deployment check applies local migrations, runs the RLS suite, and builds the static assets using `vercel.json`. It verifies that the Vercel Python handler rejects unauthenticated requests, then creates a temporary local Supabase Auth account and checks that authenticated Study and Recruiting reads return empty lists for that account. It deletes the temporary account afterward. PRs and feature branch pushes only run these local checks and never deploy to production. The production workflow accepts release tags from `main` or the automatic release after successful push CI on `main`. Both paths still require production approval before Vercel staging.

#### Automatic patch releases

Automatic patch releases are on by default. The release workflow only prepares a release after successful CI for a push to `main` in this repository. If `main` has moved on, the successful CI run for the newer commit takes over. To pause automatic release preparation, set the repository Actions variable `AUTO_PATCH_RELEASE` to `false` under **Settings → Secrets and variables → Actions → Variables**.

For an ordinary merge, the workflow bumps the patch version when the checked-in version is already tagged. If the merged revision contains a newer untagged version, the workflow publishes that version exactly. It uses the built-in `GITHUB_TOKEN` with `contents: write` for release preparation. Allow the release workflow's identity to fast-forward `main` and create `v*` tags under your branch and tag rules. Git pushes the branch and tag atomically when both need to change, and the workflow never force-pushes or replaces a tag.

The automatic release calls the deployment workflow directly. If deployment fails, rerun the original release workflow from its **Actions** page to reuse the version, tag, and saved build artifact. If a newer release has already gone live, review that before approving an older run. If the migration plan or its approval is no longer valid, rerun all jobs in that release run.

#### Prepare a minor or major release

1. On the release branch, run `make release` with Python 3.12. If `.venv` uses an older interpreter, run `make release VENV=.venv-release PYTHON=python3.12`. The command shows the current version, asks for a `minor` or `major` bump, then asks for a commit message. Press Enter at the message prompt to accept `chore(release): prepare v<version>`. The command updates `pyproject.toml`, creates a local commit containing only that file, and prints the proposed tag. Start with `pyproject.toml` free of local changes so it can be committed separately.
2. Review the release commit, include it in the pull request, and merge to `main` after CI passes. Wait for CI to pass on the merged revision. Use the commit on `main` that contains the intended release, including the version bump. If the pull request was squash merged, use the squash commit on `main`.
3. After CI passes on `main`, the workflow creates the matching tag on the merged revision and starts the production release.

The [release workflow](.github/workflows/deploy-application.yml) verifies the tag and reruns the checks with local Supabase on the runner. Prod is the only hosted environment.

1. In GitHub **Actions**, open the **Automatic patch release** run and choose **Review deployments** to approve `production`. The job builds the tagged revision once and stages it in Vercel without assigning the live domain. The staged app checks its own production Auth origin and opens a read-only connection to the Supabase project targeted by the workflow. [GitHub deployment review](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/review-deployments)
2. Read the migration plan in the run summary. App-only releases continue after the regular approval. If any migrations are pending, confirm a recoverable backup or restore point for this Supabase project before approving `production-migrations`. Enter the exact summary prefix, followed by the backup or restore-point reference, as the approval comment (`backup: <plan ID> <reference>`). The workflow requires an approval comment matching the run attempt and pending migrations, then rechecks the staged project before applying SQL. The reviewer is responsible for confirming that the reference is recoverable.
3. Before assigning traffic, the staged app must run the same Study and Recruiting read queries it serves in production, including the list, search, counts, categories, and recruiting details queries. These run in one read-only transaction under the production owner's row-level permissions. After promotion, open the live production domain and test Google and GitHub sign-in on the first release and whenever Auth configuration changes. The staged smoke check does not perform OAuth and does not require allowlisting the staged URL.

If the staged smoke check fails, GitHub Actions reports the HTTP method, endpoint, status, CLI exit code, and a fixed diagnostic category. In Vercel runtime logs look for `POST received: route=/api/release/check` and the authorization rejection booleans, if any. Missing POST entry logs suggest the request did not reach the Python handler; check the generated routing configuration and deployment protection. Raw response bodies, authorization values, and query strings are not printed by these diagnostics.

Keep routine migrations compatible with the previous app. Add schema first, switch traffic, and remove obsolete schema in a later release. A failure before traffic assignment leaves the previous Vercel deployment live. If migrations already ran, investigate with that schema in place. If the fault appears after promotion, use [Vercel Instant Rollback](https://vercel.com/docs/instant-rollback) in the production project to restore the previous deployment and verify it. Database recovery is a separate decision. Re-run the entire workflow if the migration plan changed or the approval comment was missing, so the reviewer receives a fresh plan and comment prefix.

#### One-time production setup

1. Create or select the hosted Supabase **production** project. Record its project ref, standard project URL (`https://<project-ref>.supabase.co`), and publishable key from the project dashboard. Under **Connect**, copy the shared **Transaction pooler** connection string. Replace the password placeholder with the URL-encoded database password and keep the explicit `/postgres` suffix. Keep the plain database password separately for the migration job. Complete the owner and OAuth setup below. [Supabase connection setup](https://supabase.com/docs/guides/database/connecting-to-postgres)
2. In GitHub, create `production` and `production-migrations` with required reviewers. Allow `main` in both environments because the automatic workflow calls the deployment job in that branch context. Confirm your GitHub plan supports required reviewers for the repository's visibility before adding credentials. Protect `main` and limit creation of release tags to the release workflow and authorized operators.
3. Create or select the Vercel project under the team that will own Prod. Use the repository root, where `vercel.json` defines the build and output directory. Record the project ID from **Settings → General** and the owning team ID from team settings. Alternatively, link the local checkout to the existing project and read `projectId` and `orgId` from `.vercel/project.json`. Pick the stable production domain and configure the Vercel **Production** environment variables listed below. [Vercel project settings](https://vercel.com/docs/project-configuration/project-settings), [Vercel project linking](https://vercel.com/docs/cli/link)
4. Configure the GitHub environment variables and secrets from the table below. Keep automatic production deployments and migrations behind the workflow. `vercel.json` disables Vercel Git deployments. If Supabase Git integration is enabled, disable automatic production migrations there.

| Location | Variables and secrets |
| --- | --- |
| Vercel **Production** environment | `DATABASE_URL` from the Supabase transaction pooler, `SUPABASE_URL` from the standard project URL, `SUPABASE_PUBLISHABLE_KEY`, `RSI_COACH_OWNER_USER_ID` from Supabase Auth, `RSI_COACH_RELEASE_PROBE_TOKEN` |
| Both GitHub environments, **Variables** | `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID`, `SUPABASE_PROJECT_REF`, and `SUPABASE_URL`. Copy the same production IDs and Supabase URL into both environments. |
| Both GitHub environments, **Secrets** | `VERCEL_TOKEN` with permission to deploy, promote, and check the project's staged deployment, `SUPABASE_MIGRATIONS_READ_TOKEN` with `database_migrations_read`, and `RSI_COACH_RELEASE_PROBE_TOKEN`. Use the same dedicated random probe token in Vercel and GitHub. It must be at least 32 characters. |
| GitHub `production-migrations`, **Secrets** | `SUPABASE_ACCESS_TOKEN` for the CLI to access the production project, and `SUPABASE_DB_PASSWORD`, the plain database password. |

The readiness probe checks that the production Auth URL and the Vercel database connection point to the same Supabase project selected for migrations. Use the standard Supabase Auth origin and the dashboard connection string. A fresh database receives the repository migrations on the first approved release. For an existing database, reconcile its migration history with `supabase/migrations/` before the first tag. For any release with pending migrations, the approval requires a recoverable backup reference. Check the project's available [Supabase backup options](https://supabase.com/docs/guides/platform/backups) before tagging.

Vercel uses one file-based Python entry point per supported API depth: `api/[path].py`, `api/[path]/[item].py`, and `api/[path]/[item]/[action].py`. All delegate to the same HTTP handler. A Next.js-style catch-all filename does not match nested paths in this framework-free project. Local Dev and Vercel share the same API handler. Vercel's build copies the browser assets from `frontend/` into its static output, with the app page at `/`. Supabase migrations define the PostgreSQL schema in both environments. `make run-dev` supplies the local `DATABASE_URL`; set it explicitly when launching Python outside Make.

### Authentication and authorization

Dev supports email/password so developers can create separate test accounts and check data isolation. Confirmation emails are captured by local Mailpit. To try social sign-in locally, copy `.env.oauth.local.example` to ignored `.env.oauth.local`, configure the providers in local Supabase, and list them in `SUPABASE_OAUTH_PROVIDERS`. Use the local callback URL shown by Supabase Auth and allow the app origin in its redirect settings.

Prod starts as a private workspace with Google and GitHub sign-in. To onboard the owner before the first release:

1. In hosted Supabase Auth, turn off public signups and anonymous sign-ins. Disable the Email provider and keep Google and GitHub as the only enabled sign-in providers. Turn off the [Supabase Data API](https://supabase.com/docs/guides/api/securing-your-api#disable-the-data-api) for this project so all app data requests pass through the Python API. The app connects to PostgreSQL directly.
2. Reuse the existing owner user if present. Otherwise, as project admin, [create the owner](https://supabase.com/docs/reference/javascript/auth-admin-createuser) with the email you have verified on both providers. Confirm the email for the pre-created user. Copy that user's UUID from Supabase Auth.
3. Register the [Google](https://supabase.com/docs/guides/auth/social-sign-in/auth-google) and [GitHub](https://supabase.com/docs/guides/auth/social-sign-in/auth-github) OAuth apps with the hosted Supabase callback URL shown in their provider settings (`https://<project-ref>.supabase.co/auth/v1/callback` by default). Store the client IDs and secrets in hosted Supabase Auth. In **Supabase Auth → URL Configuration**, set **Site URL** to the stable Vercel production URL, and allow that origin in **Redirect URLs**. The OAuth provider callback and the final redirect into the app are separate URLs.
4. Configure Vercel's Production environment with `DATABASE_URL`, `SUPABASE_URL`, `SUPABASE_PUBLISHABLE_KEY`, and the owner's UUID as `RSI_COACH_OWNER_USER_ID`. Use the Supabase transaction pooler for the production database connection.
5. Sign in once with each provider and confirm both sessions show the same workspace and the same user UUID. [Supabase automatically links identities that share a verified email](https://supabase.com/docs/guides/auth/identities). Providers with different emails need an explicit linking flow.

The API defaults to owner-only access and fails closed when the owner UUID is missing or invalid, even when Vercel system variables are disabled. `make run-dev` explicitly sets `RSI_COACH_ENV=development` for local password sign-in. The API verifies each bearer token through Supabase Auth and requires the approved UUID in hosted environments. PostgreSQL runs application queries under the `authenticated` role with the verified user ID. Row-level policies enforce ownership on study materials, opportunities, details, and conversations, including parent ownership for recruiting children. The app uses a publishable key for sign-in and keeps database credentials server-side. Broader enrollment can be introduced separately from the row ownership model.

The stylesheet imports Google Fonts; local system font fallbacks are used when those fonts cannot load.

The interface takes visual cues from Dafolle's [Miakito AI Agent Dashboard](https://dribbble.com/shots/27870051-AI-Agent-Dashboard-and-Product-Design-Miakito): a cool near-white canvas, botanical green accents, rounded white panels, and compact status details. Those cues are adapted for study materials and recruiting notes rather than reproducing the reference layout.

## Architecture

```mermaid
flowchart LR
    Browser[Browser UI\nHTML + CSS + JavaScript]
    Server[Python HTTP server\nJSON API + request handling]
    Data[database package\nPostgreSQL connection]
    DB[(Supabase PostgreSQL)]

    Browser <-->|Same-origin HTTP / JSON| Server
    Server --> Data
    Data --> DB
```

### Systems and choices

| System | Role | Why it fits this stage |
| --- | --- | --- |
| Python standard library + psycopg2 | Local HTTP server, request handling, and PostgreSQL connections | Shares one API and SQL schema across local and hosted PostgreSQL. |
| Supabase PostgreSQL | Local and hosted relational database | PostgreSQL constraints, transactions, and indexes; local migrations reproduce the hosted schema. |
| `database/` Python package | Connection configuration and schema initialization | Keeps persistence setup separate from request handling and gives tests/tools a direct database entry point. |
| `app.py` + `api/[path].py` | Local HTTP server and Vercel Python Function entry point | Reuses the same JSON routes in local Dev and the hosted Vercel Function. |
| `frontend/` | Browser interface HTML, CSS, and JavaScript | Groups presentation assets away from API/domain handlers while keeping the app framework-free. |
| `auth/` and `frontend/auth/` | Server authentication and browser sign-in | Separates identity and session handling from Study and Recruiting. |
| Make + `pyproject.toml` + `requirements.txt` | Environment, metadata, dependency setup, test, and run commands | Gives contributors repeatable commands and a conventional place to add project metadata and pinned packages later. |

The API and the schema are designed around each workflow. A study material is a single record. A recruiting opportunity is the parent record for area/value details and multiple dated conversation records. Area values are normalized into their own table so they can be searched and sorted without packing all recruiting data into an opaque JSON column. Foreign keys connect the child rows to their opportunity.

### Data model

| Table | Purpose | Important fields |
| --- | --- | --- |
| `study_materials` | One resource to study | Owner user ID, title, URL, category, sub-category, notes, confidence, created/updated timestamps |
| `recruiting_opportunities` | One company/role opportunity | Owner user ID, company, role, job URL, status, general notes, timestamps |
| `recruiting_details` | One free-text area value per opportunity | Owner user ID, opportunity ID, area name, value; unique by opportunity and area |
| `recruiting_conversations` | One recruiter/interviewer interaction | Owner user ID, opportunity ID, date, contact, contact role, notes |

The schema is tracked in [`supabase/migrations/`](supabase/migrations/). Both environments use the PostgreSQL connection code in [`database/postgres.py`](database/postgres.py).

### Local API

`GET /api/config` is the only public API endpoint; it returns the Supabase URL and publishable key required to initialize sign-in. Every other API route requires `Authorization: Bearer <access_token>`. The server validates the token and uses owner-scoped RLS.

Study Library endpoints:

- `GET /api/materials` — list materials; optional `q`, `category`, `subcategory`, `confidence`, and `sort` (`updated`, `confidence`, `title`). Filters combine, so a category or sub-category selection further narrows search results.
- `GET /api/categories` and `GET /api/stats` — category/sub-category hierarchy with item counts and collection counts.
- `POST /api/materials` and `PUT /api/materials/{id}` — create and update a material. An update changes only submitted fields, preserving newer values from another tab for omitted fields.

Recruiting endpoints:

- `GET /api/recruiting` — list opportunities; optional `q`, `status`, `area`, and `sort` (`updated`, `company`, `area`). Search includes opportunity fields, area names/values, and conversation notes.
- `GET /api/recruiting/areas` — available recruiting area names.
- `GET /api/recruiting/{id}` — opportunity with its details and conversation history.
- `POST /api/recruiting` and `PUT /api/recruiting/{id}` — create and update an opportunity and its area notes. On update, supply only the core fields and area notes to change. Omitted fields and areas retain their current values, including when `details` is omitted or empty. An explicit blank string clears that area.
- `POST /api/recruiting/{id}/conversations` — append a dated conversation.

The HTTP entry point in `app.py` coordinates the Study and Recruiting modules, which own their validation, reads, and writes. Browser modules live in `frontend/`, server authentication in `auth/`, and PostgreSQL connection handling in `database/`.

Study and Recruiting `PUT` requests are idempotent. Resending the same edit without an intervening change leaves the record, its area note IDs, and `updated_at` unchanged.

## Developer setup

Requires Python 3.9 or newer (Make defaults to `python3.12`), Node.js/npm, GNU Make (or compatible `make`), and Docker Desktop/OrbStack or another Docker-compatible runtime for `make run-dev`. `requirements.txt` is the pip-resolved dependency list; `pyproject.toml` holds project metadata and supported Python version.

```sh
make venv                  # create .venv
make resolve-requirements  # install requirements.txt into .venv
make tests                 # run unit tests
make test-rls              # start local Supabase and test owner-scoped policies
make run                   # alias for make run-dev
make run-dev               # start local Supabase + the app
make stop-dev              # stop local Supabase services
make reset-dev-db          # destructive: reset local PostgreSQL data
make release               # choose a minor or major bump and commit it locally
make clean                 # remove .venv and Python caches (keeps the database)
```

Every Python target depends on environment creation and dependency resolution. `make run-dev` stays in the foreground; stop the app with Ctrl-C and stop Supabase with `make stop-dev`. Visit [http://127.0.0.1:8000](http://127.0.0.1:8000).

When adding dependencies, declare runtime dependencies in `pyproject.toml` and keep the installable `requirements.txt` in sync with the versions resolved for this workflow. Keep Python compatibility metadata in sync as well. Put application modules under the project root or a package, and add tests under `tests/` for `make tests` discovery.

### Vercel tools for Codex

The Supabase CLI and `@supabase/supabase-js` are pinned in `package.json` and `package-lock.json`. The release workflow pins the Vercel CLI. Local development uses Python 3.12 and Node.js 24 in CI. Keep the generated `.venv/` out of Git.

## Roadmap

- Use the app during interview prep and refine categories, recruiting areas, and review workflows from real use.
- Add export/backup and deletion or archive workflows before the local database grows into a long-term record.
- Add company-level aggregation across opportunities, including filtering and comparisons by area and date.
- **Planned: MCP-assisted Recruiting research.** A future UI may provide a text-input command line to a backend agent connected to the `mcp-job-insights` MCP server. The agent could answer company questions about sponsorship filings, compensation, remote policy, layoffs, culture, WLB, or red flags, then show sourced evidence and links beside personal notes. Keep this integration read-only initially and clearly distinguish external evidence from recruiter statements and the user's own notes. The MCP is not connected in the current app.
- Add browser/system end-to-end tests for account creation, sign-in, sign-out, and per-user data isolation.

See [`RECRUITING_PLAN.md`](RECRUITING_PLAN.md) for more detail on the MCP query flow and its data separation principles.
