# Developer workflows

Use Python 3.11 and [uv](https://docs.astral.sh/uv/getting-started/installation/) from the repository root. Commands work in PowerShell and Bash. Initial setup downloads tools. No environment file is needed.

```sh
uv sync
uv run llm-eval --version
uv run ruff format --check .
uv run ruff check .
uv run mypy
uv run pytest -q
uv build
```

For CI parity use `uv sync --no-editable` and `uv run --no-sync pytest`. Reinstall after changing source in this mode. Run the dependency check with

```sh
uv export --no-emit-project --format requirements-txt --output-file .local-deps.txt
uvx pip-audit --no-deps --disable-pip -r .local-deps.txt
```

Review findings and upgrade affected packages deliberately. The export covers resolved project and development dependencies. The audit needs network access.

## Debugging

Check `uv run python --version` when sync selects an unexpected interpreter. If the command is missing, check project.scripts in pyproject.toml and resync. Run `uv run pytest -x -vv` to inspect the first failure. Use sanitised fixtures for reproductions. Fix formatting with `uv run ruff format .` and review the diff.

## Contribution and release

Branch from main with feat/, fix/, docs/ or chore/. Use conventional commits such as `test(cli): verify installed entry point`. Include purpose, behaviour, changed files, checks and limitations in the PR. Disclose security concerns privately to the maintainer without including sensitive payloads in public issues.

CI builds local distributions only. No release or deployment runs. Before publishing, confirm package ownership and licence, review dependency pins, test a clean wheel install and document rollback.
