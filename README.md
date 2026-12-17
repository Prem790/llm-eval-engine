# llm-eval-engine

An open-source, local-first regression testing engine that turns reviewed AI application failures into reproducible behavioural tests and automatically enforces release quality through CI/CD.

**Stage: M1, engineering foundation.** Only CLI help and version reporting are implemented. Evaluation, trace imports and release rules are planned. The GitHub slug uses `evel`. The Python distribution uses `llm-eval-engine`, the import is `llm_eval`, and the command is `llm-eval`.

## Try the checkout

From the repository root with Python 3.11 and uv installed, run

```sh
uv sync
uv run llm-eval --help
uv run llm-eval --version
uv run pytest
```

Expected version output is `llm-eval 0.1.0.dev0`. The first sync needs network access. No model key or database is needed. This package has not been published.

Start with the [project brief](PROJECT.md), [code map](CODEBASE.md) and [developer workflows](WORKFLOWS.md). See the [roadmap](ROADMAP.md) for the first regression demo and [research notes](docs/research.md) for alternatives.

Proposed licence is MIT, pending owner selection. No licence grant has been added.
