PYTHON ?= python3.12
VENV ?= .venv
VENV_PYTHON ?= $(VENV)/bin/python
VENV_PIP := $(VENV_PYTHON) -m pip

.PHONY: all venv resolve-requirements tests test-rls check-deployment supabase-start run run-dev stop-dev reset-dev-db migrate-remote release clean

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

# Exercise the production build configuration and function wiring in local Dev.
check-deployment: venv resolve-requirements test-rls
	"$(VENV_PYTHON)" scripts/check-deployment.py

# Local Supabase keeps PostgreSQL and Auth data in Docker-managed local volumes.
run: venv resolve-requirements run-dev

run-dev: venv resolve-requirements supabase-start
	./scripts/supabase.sh migration up --local
	@set -e; status_json=$$(./scripts/supabase.sh status --output-format json); \
	  tmp=$$(mktemp .env.local.XXXXXX); trap 'rm -f "$$tmp"' 0; \
	  printf '%s\n' "$$status_json" | "$(VENV_PYTHON)" scripts/export-local-supabase-env.py > "$$tmp"; \
	  mv -f "$$tmp" .env.local
	@set -e; set -a; . ./.env.local; set +a; SUPABASE_OAUTH_PROVIDERS="$$($(VENV_PYTHON) scripts/read-oauth-provider-list.py .env.oauth.local)"; export SUPABASE_OAUTH_PROVIDERS; RSI_COACH_ENV=development $(VENV_PYTHON) app.py

stop-dev: venv resolve-requirements
	./scripts/supabase.sh stop

# Destructive: discard local Postgres data and recreate it from migrations/seeds.
reset-dev-db: venv resolve-requirements supabase-start
	./scripts/supabase.sh db reset

# Apply migrations to the explicit environment selected by the deployment job.
migrate-remote: venv resolve-requirements
	@: "$${SUPABASE_ACCESS_TOKEN:?Set SUPABASE_ACCESS_TOKEN first}" "$${SUPABASE_DB_PASSWORD:?Set SUPABASE_DB_PASSWORD first}" "$${SUPABASE_PROJECT_REF:?Set SUPABASE_PROJECT_REF first}"
	@./scripts/supabase.sh db push --remote="$$SUPABASE_PROJECT_REF" --skip-vault --yes

# Prepare a local release commit. Publishing starts when the reviewed tag is pushed.
release: venv resolve-requirements
	@"$(VENV_PYTHON)" scripts/prepare_release.py

clean:
	rm -rf $(VENV) __pycache__ tests/__pycache__
