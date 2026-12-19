# Application adapters • proposed v0.1

An adapter accepts one planned case repetition and yields one ApplicationResult per attempt. The engine owns attempt numbering, retries, budgets and cancellation. Resolve mode, application_id and revision from [settings](../architecture/LLD.md). Reject unknown mode fields. A recorded source never invokes a live fallback.

## Common envelope

Example request to command or HTTP, with an opaque stable operation key derived from run, case and repetition. The engine correlates the response with its pending request. Keep expectations out of application input.

```json
{"schema_version":1,"run_id":"run_001","case_id":"late","repetition":1,"operation_id":"op1","input":{"days":45}}
```

```json
{"schema_version":1,"status":"OK","output":"deny","latency_ms":120,"cost_micro_usd":40}
```

Required version and status. OK requires output (any JSON including explicit null). Optional nonnegative integer measurements use [model units](../architecture/DATA_MODELS.md). ERROR and TIMEOUT require safe error_class and omit output. MISSING represents absent recorded evidence only. The engine assigns retryability from transport evidence. Untrusted results cannot request retries or override identity. Discard unknown fields by rejecting the envelope.

For live runs measure end-to-end application latency with a monotonic clock across all attempts including backoff, excluding initial queue time and evaluator work. Ignore any live self-reported latency for policy. Aggregate all reported attempt costs, including errors. An unknown amount makes the total unknown. No default zero. A declared nonbillable application must explicitly report zero. When budgeted, require an enforced ceiling per call via `max_attempt_micro_usd` and a billing contract covering unsuccessful calls.

The trusted application settings may declare a measurement_id (ID) to
identify the original sampling boundary, for example end_to_end_v1.
Recorded files inherit that declaration only after consumer review.
Use an internal unknown marker when omitted. Absolute limits can still
use a supplied measurement, but cross-run deltas require matching known IDs.

For command and HTTP bindings apply the [per-attempt ceiling](../architecture/LLD.md#settings-contract)
at `application.max_attempt_micro_usd`. Obtain authority from the
[external registry](../architecture/THREAT_MODEL.md#external-trust-registry).
Persist the operation ID and attempt number before dispatch so operators
can correlate external receipts without storing payloads. Unknown delivery
or billing follows [operator reconciliation](../architecture/LLD.md#operator-reconciliation).

## Recorded

Required `path` points to private UTF-8 JSONL. Index by (case_id, repetition) with unique keys. Validate application_id and revision against config. Reject duplicates or extra unplanned keys at validation. Require a distinct saved sample for each repetition. A missing key creates MISSING. Never duplicate one sample to inflate reliability. Recorded latency and cost refer to original execution and are optional.

```json
{"schema_version":1,"application_id":"support","revision":"a1","case_id":"late","repetition":1,"result":{"schema_version":1,"status":"OK","output":"deny","latency_ms":120,"cost_micro_usd":40}}
```

## Command

```yaml
application:
  application_id: support
  revision: a2
  mode: command
  argv: [python, adapters/support.py]
  cwd: .
  env_allow: []
  replay_safe: false
```

Require nonempty fixed string argv. Resolve the runtime to a trusted executable outside user-controlled PATH search. Resolve configured scripts relative to cwd under the workspace. Bind trust to reviewed program digests. Defaults for cwd, env_allow and replay_safe are shown. Send the request above on stdin and parse the common envelope from stdout. No automatic retry for nonzero exits, malformed output or timeout with uncertain effects. A replay-safe command may retry a transient launch resource failure before execution.

## Shared process protocol

Applies also to [custom checks](EVALUATION_SPEC.md). Start one process per invocation through an argument-vector API. Write exactly one UTF-8 JSON object then close stdin. Accept one UTF-8 object with optional trailing whitespace. Stream stdin, stdout and stderr concurrently. Limit input to 5 MB, stdout to max_response_bytes, stderr to 64 KiB. Account for JSON envelope overhead. On overflow stop, terminate and report size_limit. Never include raw stderr in reports.

Zero exit requires valid protocol output. Nonzero or signalled exit means process_error regardless of stdout. Malformed or extra text means protocol_error. Apply the configured deadline through exit and pipe drain. On expiry return TIMEOUT. Terminate the process group, wait up to one second, then force termination and reap. Require a managed process group on POSIX and a kill-on-close job on Windows. Refuse execution if required containment cannot be established. Use the [Windows-compatible asyncio subprocess loop](https://docs.python.org/3.11/library/asyncio-subprocess.html). Supply minimal reviewed platform variables and explicitly allowed names only. No shell or secret arguments. Process boundaries do not sandbox trusted code.

## HTTP

```yaml
application:
  application_id: support
  revision: a2
  mode: http
  url: https://support.example.test/evaluate
  token_env: SUPPORT_TOKEN
  replay_safe: false
```

Require a fixed trusted URL. POST the request object as application/json with Accept application/json, verified TLS and no redirects. Optional token_env names a required bearer credential when present. Otherwise omit Authorization. No URL credentials, dynamic destinations, ambient cookies or proxy configuration. Enforce [network controls](../architecture/THREAT_MODEL.md). Limit request to 5 MB and response to max_response_bytes. Require identity content encoding and reject unexpected compression. Bound DNS, connect, write and streaming read under one application deadline.

Accept 2xx only with a valid JSON response envelope. 204 or malformed JSON yields protocol_error. Redirects, auth errors and permanent client failures terminate. Only transient connect failures, timeout, 408, 429, 502, 503 or 504 qualify for bounded retries when replay_safe is explicitly true and the service honours the same Idempotency-Key (operation_id) for repeated submissions. Honour valid Retry-After within remaining time or stop. Default false follows [HTTP retry semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). Never use credentials or body text in errors.
