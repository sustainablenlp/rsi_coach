---
name: cookiecutter
description: Use when adding a reusable Makefile workflow or organizing a Python repository into clear modules. Establishes a virtual environment, resolves requirements from the pyproject.toml and requirements.txt project structure, provides separate test and run targets, and guides modularization, abstraction, and separation of duties.
---

# Python Makefile bootstrap pattern

Use this skill when a Python repository needs a consistent local command interface for environment setup, dependency resolution, tests, and launching. Inspect the existing package and test commands first, then adapt target recipes without changing application behavior.

Also apply the modularization guidance when a concern such as authentication, database access, external integrations, or a domain workflow has grown large enough to obscure the main application flow. First understand current call sites and boundaries; then isolate that concern behind a small module API, keep the caller focused on orchestration, and update documentation and tests with the move.

## Files and conventions

- `pyproject.toml` is the source of project metadata, supported Python versions, build configuration, and tool settings.
- `requirements.txt` lists installable runtime/development requirements (pin versions according to the repository's policy). It may contain a comment when the project currently has no third-party dependencies.
- `Makefile` defines `venv`, `resolve-requirements`, `tests`, and `run` as separate targets.
- Keep the virtual environment in `.venv/` and invoke Python and pip through that environment for all project actions.
- Group related responsibilities in dedicated packages/directories (for example, `auth/` for identity/session adapters and `database/` for persistence). Keep each module cohesive and expose a small, explicit interface to the rest of the app.
- Keep browser presentation assets (HTML, CSS, and client-side JavaScript) together in a dedicated `frontend/` directory when they form a cohesive UI. Serve them through explicit static routes or the framework's static-file mechanism, and keep API/domain handling outside that directory.
- Separate duties: HTTP/domain handlers should orchestrate operations, not embed provider-specific auth, SQL connection policy, or unrelated presentation logic. Put provider registries/config parsing, token/session validation, and other independent concerns in their owning module.
- Prefer focused functions and dependency injection/callbacks at module boundaries over duplicating behavior or adding broad abstractions without a second concrete use case. Preserve existing behavior while moving code.
- After modularizing, trace imports, static-asset routes, deployment routing, tests, Make targets, and README references so no call site or documentation points at the old location.

## Dependency graph

1. `venv` creates `.venv` with the selected `PYTHON` executable when it does not already exist.
2. `resolve-requirements` depends on `venv` and installs `requirements.txt` through `.venv/bin/python -m pip`.
3. Every operational target, including tests and launch, depends on both `venv` and `resolve-requirements`.
4. Keep tests and launching separate: `make tests` runs the repository's test command, and `make run` starts the app's normal local entry point.
5. Make the default target useful and non-interactive, typically `all: tests`; do not make the default target start a long-running server.

## Implementation checklist

- Read the project README and existing config to identify the correct Python executable, supported Python range, test command, and app entry point.
- When moving frontend assets, preserve the public URL contract or update every HTML link, module import, static route, serverless/static deployment rule, browser test, and developer document that references it. Keep the browser bundle free of server-only modules and secrets.
- Preserve current project commands and target names when they already exist; add dependencies between targets rather than duplicate setup logic.
- Use Make variables such as `PYTHON`, `VENV`, and `VENV_PYTHON` so contributors can override the interpreter and environment path.
- Ensure dependency resolution always follows environment creation and all operational targets follow both setup steps.
- Document the Make commands and note that generated `.venv` contents should not be committed.
- If a target is added for tests, ensure the configured test discovery path exists and the target reports test failures through Make's exit status.
