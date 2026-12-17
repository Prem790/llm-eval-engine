# Delivery plan

- M0 — Product research. [Findings and limits](docs/research.md).
- M1 — Installable Python package, developer guide and automated quality checks. Exit when clean installs and checks pass on Windows and Linux, and the lockfile is reviewed.
- M2 — SRS, architecture, module contracts, baseline compatibility, error semantics and acceptance cases.
- M3 — CLI runner, reviewed trace import, recorded cases, deterministic and custom checks, baseline comparison and reports.
- M4 — Use a trusted command adapter in Schemata CI. Demonstrate a queue bypass with valid diagrams, a blocked release and a successful fix.

## First release evidence

Show five comparable cases. Raise the pass count from three to four while breaking one previously passing critical check. Block the candidate, identify the case and show the reason. A missing output must yield an incomplete run. A corrected five-pass candidate should pass. Repeat offline with a second domain.

Later work depends on demand for SDKs, trace imports, judges and hosted collaboration.
