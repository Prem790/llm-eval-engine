# llm-eval-engine

LLM Eval Engine aims to turn reviewed AI failures into repeatable regression tests. This development build exposes CLI help and version reporting. Trace import, evaluation and release gates are planned.

## Try the checkout

Use Python 3.11 and uv from the repository root. These commands require
`uv.lock`. If it is missing or stale, see [lockfile maintenance](WORKFLOWS.md#lockfile-maintenance).

```sh
uv sync --locked --python 3.11
uv run --locked llm-eval --help
uv run --locked llm-eval --version
uv run --locked pytest
```

Expected version output is `llm-eval 0.1.0.dev0`. The first sync needs network access. No model key or database is needed. This package has not been published.

Explore the [proposed v0.1 design](docs/README.md), including a [critical regression example](docs/testing/ACCEPTANCE_CRITERIA.md). The evaluation commands described there are planned.

See the [code map](CODEBASE.md), [developer workflows](WORKFLOWS.md) and [contribution guide](CONTRIBUTING.md).

## Licence

Licensed under the [MIT License](LICENSE). Copyright (c) 2026 Prem Jadwani.
