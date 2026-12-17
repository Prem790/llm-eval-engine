# Development handoff

M0 covered vendor documentation and proposed positioning. No user study or competitor benchmark has been completed.

M1 adds packaging, help/version, CLI smoke tests, CI and development docs. Check the latest Actions run before treating setup as verified. Local Windows setup and uv.lock are pending. Review the first generated lock and commit it before switching CI to locked sync. MIT is a proposal only.

Next milestone is M2. Specify case identity, incompatible baselines, severity rules, failure lineage, error semantics and adapter input/output before implementing the runner. Start with the [roadmap](ROADMAP.md). Do not store production payloads here.
