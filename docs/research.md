# M0 — Regression testing for AI applications

A developer needs to explain why a release failed even when its average score improved. Our hypothesis is that reviewed failures with provenance, Git-managed expectations and explicit per-case policies make this easier. The evidence below is a documentation review. It establishes overlap, not uniqueness or demand.

| Reference | Implication |
| --- | --- |
| [LangSmith](https://docs.langchain.com/langsmith/evaluation-types) | Distinguish production monitoring from offline evaluation. |
| [Langfuse](https://langfuse.com/resources/engineering/user-feedback-to-evaluation-datasets) | Feedback can already seed datasets. Require review before promotion. |
| [Braintrust](https://www.braintrust.dev/articles/llm-eval-pipeline-github-actions) | Compare baselines on PRs and explain release decisions. |
| [Phoenix](https://arize.com/docs/phoenix/) | Prefer interoperable trace imports to mandatory instrumentation. |
| [DeepEval](https://deepeval.com/docs/evaluation-unit-testing-in-ci-cd) | Make local checks usable in CI. |
| [Promptfoo](https://www.promptfoo.dev/docs/configuration/expected-outputs/) | Allow consumer-defined assertions. |
| [MLflow](https://mlflow.org/docs/latest/genai/eval-monitor/comparing-evaluation-runs) | Avoid strong statistical claims on small samples. |
| [Pydantic Evals](https://pydantic.dev/docs/ai/evals/evaluators/agentic/) | Intermediate tool calls may matter as much as final answers. |
| [EvalCore](https://github.com/eval-core/evalcore) | Local snapshots and CI checks already exist. |

Validate with a Schemata queue regression and an independent support example. Compare setup effort, report clarity and missing-result handling against existing tools before expanding into hosted services.
