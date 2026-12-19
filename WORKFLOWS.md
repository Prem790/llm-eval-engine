# Development workflow

Use Git Bash at the repository root with uv and Python 3.11. Windows and
Linux CI target Python 3.11. The package declares Python 3.11 or newer.
Use one command at a time and stop on unexpected failures.

## Lockfile maintenance

Use the existing `uv.lock` for normal setup. After intentional dependency
edits, run `uv lock --python 3.11`. Review the changes for expected
sources, hashes, versions, platform markers and transitive changes. Include
the reviewed file with the dependency changes when submitting them.
Never regenerate a missing lock in CI. A missing or stale lock on a normal
checkout requires investigation. See [uv locking](https://docs.astral.sh/uv/concepts/projects/sync/).

## Local verification

```bash
uv --version
uv lock --check
uv sync --locked --python 3.11
uv run --locked llm-eval --help
uv run --locked llm-eval --version
uv run --locked pre-commit validate-config
uv run --locked pre-commit run --all-files
```

Expect help with --version, version 0.1.0.dev0 and successful hooks.
The optional command `uv run --locked pre-commit install` modifies local Git
hooks. Review any existing hooks before installing. The all-files run
uses Git's tracked file list. The standalone checks below also cover
untracked source and tests. Local hooks use uv on PATH and the project
environment. Run them before switching to a non-editable install.

## CI parity

```bash
uv sync --locked --python 3.11 --no-editable --reinstall-package llm-eval-engine
uv run --no-sync pre-commit validate-config
uv run --no-sync ruff format --check .
uv run --no-sync ruff check .
uv run --no-sync mypy
uv run --no-sync pytest --cov=llm_eval --cov-report=term-missing
uv build
uv export --locked --no-emit-project --format requirements-txt --output-file .local-deps.txt
uv run --no-sync pip-audit --no-deps --disable-pip -r .local-deps.txt
```

Expect clean formatting, lint and type output, four passing CLI tests,
a coverage summary, a source archive and wheel under dist/, and no known
vulnerabilities reported for the exported dependencies. Coverage is
informational. Subprocess execution may be absent from the coverage report.
Setup, isolated builds and advisory lookups may require network access.
The tests themselves need no network, credentials, database or inference.

CI starts on fresh runners. Locally, reinstall after source edits to avoid
testing stale installed code. Keep --no-sync for these steps so uv does
not switch back to editable mode. Restore development mode afterwards
with `uv sync --locked --python 3.11`.

## Troubleshooting and review

For changes to the [proposed specifications](docs/README.md), preview Markdown
and Mermaid diagrams, follow relative links and trace each requirement to
an acceptance scenario or planned test. Compare the sample fields, decision
matrix and CLI outcomes together. Treat future command examples as design
material until their implementation is available.

- For interpreter problems run `uv run --no-sync python --version`.
  For missing commands inspect project.scripts and repeat the installation.
- Isolate a test failure with `uv run --no-sync pytest -x -vv`.
  To deliberately reformat, run `uv run --no-sync ruff format .` and review edits.
- Treat network or audit service errors as incomplete verification. For
  findings, review the dependency chain and update deliberately. The
  [audit](https://github.com/pypa/pip-audit) covers exported dependencies.
  Isolated build tools and the CI bootstrap environment are outside that scope.
- Record platform, versions, outcomes, skipped steps and sanitised errors.
  Follow CONTRIBUTING.md and SECURITY.md. CI builds locally only. Publication
  requires explicit approval, confirmation that both archives include LICENSE,
  package ownership review, a clean wheel installation and a rollback plan.
