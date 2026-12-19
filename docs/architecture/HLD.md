# High-level design • proposed v0.1

A local Python process composes six components. The consumer owns inputs, credentials, trusted programs and approval rights. The executable currently exposes help and version only.

```mermaid
flowchart LR
  CLI[CLI composition root] --> C[Configuration Manager]
  CLI --> D[Dataset Manager]
  CLI --> E[Execution Engine]
  D --> V[Evaluator Registry]
  E --> V
  E --> A[Application port]
  A --> Sources[Recorded / command / HTTP]
  E --> S[History and checkpoint port]
  S --> DB[(SQLite)]
  CLI --> R[Regression Engine]
  R --> P[Reporting Engine]
  CLI --> P
  CLI --> B[Baseline JSON store]
```

Arrows show calls or data flow. The CLI passes immutable inputs to domain functions. It supplies file, process, HTTP, clock and history implementations at construction. The regression engine receives snapshots and returns a decision. Reporting consumes that value without a dependency from domain code on rendering. The CLI returns the reported exit code. Separate ports are useful where sources or stores vary. Pure comparison rules need no service container.

| Component | Owns | Hand-off |
| --- | --- | --- |
| Configuration Manager | Defaults, precedence, limits, trust checks | Validated settings and identities |
| Dataset Manager | Staging, versioning, provenance and promotion | Frozen ordered plan |
| Execution Engine | Scheduling, adapter calls, retries, budget and recovery | Durable results |
| Evaluator Registry | Unique definitions, configuration and resolution | Built-in function or trusted process binding |
| Regression Engine | Compatibility, aggregation, metrics and policy | Decision plus reasons |
| Reporting Engine | Text, JSON, ordering and exit mapping | Sanitised output |

## Consumer workspace

The [trust registry and protected release bundle](THREAT_MODEL.md#external-trust-registry)
live outside this tree. Local baseline files and release settings cannot
override protected CI policy. Operator reconciliation records also remain
outside the workspace.

This example lives in an application repository. Only reviewed public-safe inputs and references belong in version control. Add `evals/.local/` to the consumer's ignore rules before use.

```text
evals/
  eval.config.yaml
  datasets/
    architecture.jsonl
    regressions.jsonl
  baselines/
    approved.json
    versions/
  evaluators/
    consistency.py
  .local/
    history.db
    traces/
    reports/
```

## Trace lifecycle

```mermaid
flowchart LR
  T[Untrusted trace] --> Q[Validate and sanitise]
  Q --> L[Private local staging]
  L --> H{Human review}
  H -->|reject| X[Discard]
  H -->|approve edited case| D[Versioned JSONL]
  D --> R[Run and evaluate]
  R --> F[Observe failure or fix]
  F --> N[Compare subsequent run for recurrence]
```

Manual cases start at D. Stable source references survive deletion of raw evidence. [Models](DATA_MODELS.md) define lineage. [Execution](LLD.md) owns crash boundaries. [Security](THREAT_MODEL.md) governs every external call. The [decision records](decisions/001-local.md) explain the deployment choice.
