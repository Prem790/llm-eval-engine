# Verification strategy • proposed v0.1

These are future suites and targets. The current [developer workflow](../../WORKFLOWS.md) exercises the CLI foundation. Use temporary workspaces, synthetic fixtures, injected clocks, controlled randomness, local stub servers and test executables. Default jobs prohibit paid inference and external application calls.

## Requirements to test traceability

Each row maps [requirements](../product/SRS.md) to a planned executable oracle. A-numbers refer to [acceptance scenarios](ACCEPTANCE_CRITERIA.md).

| IDs | Test ID and level | Fixture and expected evidence |
| --- | --- | --- |
| R01 | T01 unit | Conflicting file/env/flag limits resolve in order. Reject duplicate YAML keys before adapter spy runs. A8. |
| R02 | T02 integration | Import both formats, reject duplicate last line atomically, promote once, preserve trace reference across a fix and recurrence. |
| R03 | T03 contract | Feed identical JSON through recorded, command and HTTP stubs. Check normalized outputs, explicit null, absent key and oversized response. |
| R04 | T04 unit and contract | Both example outcomes for each kind, boundary values, invalid wire data, nonzero child and timeout. A3. |
| R05 | T05 integration | Fake time, transient 503 and unsafe POST. Assert caps across processes and HTTP, ledger totals, no retry for unsafe calls. A7. |
| R06, N05 | T06 recorded recovery | Interrupt local reads and commit acknowledgements. Verify unique results, frozen file identity and no network. A5. |
| R07 | T07 integration | Exercise competing approvals, stale replacement IDs, tampered evidence and loss of the active pointer. Verify immutable archive retention. [A14](ACCEPTANCE_CRITERIA.md#a14-baseline-approval). |
| R08 | T08 unit and property | Enumerate 16 status pairs and structural differences. Generate permutations, repeated samples, empty sets and zero denominators. A1–A4, A6. |
| R09, N04 | T09 end-to-end | Spawn installed CLI. Capture stdout, stderr and codes 0–4. Parse JSON alone. Snapshot text without colour or control characters. |
| R10 | T10 contract | Compare Node fixture response with Python fixture. Run independent refund example with no UML tooling. A2, A6. |
| N01 | T11 security | Canary secrets, prompt commands, path escapes, SQL text, unsafe redirects, hostile patterns, oversized stderr. Assert zero leakage, execution or unexpected egress. |
| N02, R08 | T12 property | For fixed evidence, randomise completion order and verify stable pair order, decisions and counts. Check canonical digest vectors across runtimes. With existing evidence fixed, adding passing candidate-only checks preserves paired pass rate, quality and regression counts. Cost and latency metrics can change or become undefined because resource comparisons exclude cases whose full check sets changed. See A10. |
| N03 | T13 performance and platform | Run the workload below on Windows, Linux and macOS. Probe Unicode paths, spaced argv, newline handling, process-tree cleanup and SQLite locking. |
| R11, N01 | T14 trust and CI | Deny writable, linked, expired, revoked or mismatched grants. Mutate PR policy, workflow, reference, severity and sampling. Verify pinned sources or refusal before spend. A11–A12. |
| R08, R12 | T15 policy | Add critical keys on existing and new cases. Toggle each guard independently. Assert counts, unchanged K, empty K, error priority and JSON reasons. A2, A10. |
| R05, R13 | T16 budget | Validate omitted, zero, negative, fractional and oversized ceilings. Test simultaneous reservations, billing overruns, retries and unknown charges. A7, A13. |
| R06, R13, N05 | T17 HTTP recovery | Use only an approved stub. Interrupt after send, reconcile receipts, replay duplicate decisions, expire deduplication and abandon. Assert ledger conservation and no unsafe dispatch. A9. |

Use small deterministic regressions on every defect. For generated cases retain minimal synthetic failing inputs and seed. Check policy monotonicity under tighter thresholds on fixed evidence. Test migration rollback, busy writers, corrupt checkpoints and retention with active approvals. Run cancellation and timeout tests with hard outer limits and child cleanup assertions.

## Proposed measurement protocol

Reference host: four logical CPUs, 8 GiB RAM, local SSD, Python 3.11. Record OS, versions, cold/warm cache and fixture hashes. After one warmup take the median of five trials, retaining peak memory and worst concurrency per trial. No measured results yet.

- Stream 10,000 recorded cases of 1 KiB each with one exact check, N=1, C=5. Target ≤120 s from planning through durable JSON report and ≤256 MiB peak parent RSS. Increase to 100,000 records and target ≤64 MiB additional peak RSS.
- Run 100 local 100 ms delayed calls with C=5. Target ≤6 s execution excluding setup, never over five simultaneous invocations. Mix slow evaluator children with application calls to test the shared cap.
- At 750 committed units in A5, target ≤5 s to resume dispatch on the reference host, zero repeated committed work. Require no orphaned controlled children after cancellation.

Proposed line coverage: regression 95%, policy 95%, execution 90%, built-ins 90%, CLI and adapters each 85%, overall 90%. Measure per module and total with subprocess collection validated separately. Behavioural oracles remain mandatory.

| Stage | Intended scope |
| --- | --- |
| Local hooks | Fast format, lint and types |
| Pull request | Offline unit, integration, contract, regression and small end-to-end fixtures on Windows and Linux |
| Scheduled | Larger property, performance, security, fault injection and macOS matrix |
| Pre-release | Clean wheel, full acceptance suite, archived evidence and manual approval review |
| Manual live experiment | Explicitly authorised isolated credentials, provider budget and sanitised reporting. Never required for default CI. |
