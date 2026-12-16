PYTHON ?= python3.12
VENV := .venv
VENV_PYTHON := $(VENV)/bin/python
VENV_PIP := $(VENV_PYTHON) -m pip

.PHONY: all venv resolve-requirements tests test-rls supabase-start run-dev stop-dev reset-dev-db release clean

# The default target prepares the project and runs its test suite.
all: tests

venv:
	@if [ ! -x "$(VENV_PYTHON)" ] || ! "$(VENV_PYTHON)" -c 'import sys; sys.exit(sys.version_info < (3, 9))'; then rm -rf "$(VENV)"; $(PYTHON) -m venv "$(VENV)"; fi

# Install runtime and development dependencies listed in requirements.txt.
resolve-requirements: venv requirements.txt pyproject.toml
	$(VENV_PIP) install --disable-pip-version-check -r requirements.txt
	npm ci

tests: venv resolve-requirements
	$(VENV_PYTHON) -m unittest discover -s tests -v

# Start local Supabase with optional OAuth credentials kept in an ignored file.
supabase-start: venv resolve-requirements
	./scripts/supabase.sh start

# Run the ownership-policy tests against a started local Supabase stack.
test-rls: venv resolve-requirements supabase-start
	./scripts/supabase.sh migration up --local
	./scripts/supabase.sh test db

# Local Supabase keeps PostgreSQL and Auth data in Docker-managed local volumes.
run-dev: venv resolve-requirements supabase-start
	./scripts/supabase.sh migration up --local
	./scripts/supabase.sh status --output-format json | $(VENV_PYTHON) scripts/export-local-supabase-env.py > .env.local
	@set -a; . ./.env.local; set +a; SUPABASE_OAUTH_PROVIDERS="$$($(VENV_PYTHON) scripts/read-oauth-provider-list.py .env.oauth.local)"; export SUPABASE_OAUTH_PROVIDERS; RSI_COACH_ENV=development $(VENV_PYTHON) app.py

stop-dev: venv resolve-requirements
	./scripts/supabase.sh stop

# Destructive: discard local Postgres data and recreate it from migrations/seeds.
reset-dev-db: venv resolve-requirements supabase-start
	./scripts/supabase.sh db reset

# Production deploy requires successful unit and local RLS tests.
release: tests test-rls
	@test -n "$(SUPABASE_ACCESS_TOKEN)" || (echo "Set SUPABASE_ACCESS_TOKEN first"; exit 1)
	@test -n "$(SUPABASE_DB_PASSWORD)" || (echo "Set SUPABASE_DB_PASSWORD first"; exit 1)
	@test -n "$(VERCEL_ORG_ID)" || (echo "Set VERCEL_ORG_ID first"; exit 1)
	@test -n "$(VERCEL_PROJECT_ID)" || (echo "Set VERCEL_PROJECT_ID first"; exit 1)
	@test -n "$(SUPABASE_PROJECT_REF)" || (echo "Set SUPABASE_PROJECT_REF first"; exit 1)
	./scripts/supabase.sh link --project-ref "$(SUPABASE_PROJECT_REF)"
	./scripts/supabase.sh db push --remote
	vercel link --yes --scope "$(VERCEL_ORG_ID)" --project "$(VERCEL_PROJECT_ID)"
	vercel deploy --prod --yes

clean:
	rm -rf $(VENV) __pycache__ tests/__pycache__
