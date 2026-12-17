# Security policy

## Reporting vulnerabilities

Report suspected vulnerabilities privately to the repository
maintainer. Use GitHub private vulnerability reporting when enabled.

Do not publish credentials, customer traces, personal information
or sensitive application data in public issues.

## Security principles

- Treat imported traces as untrusted data.
- Never execute commands supplied by trace payloads.
- Restrict application adapters to trusted configurations.
- Redact sensitive inputs before persistence.
- Never commit secrets or raw production traces.
- Apply explicit execution timeouts and resource limits.
- Keep dependency security checks enabled.
- Review dependency changes before merging.
- Validate data formats and paths before use. Reject unsafe deserialisation
  and prevent trace fields from selecting executable programs or arbitrary files.
- Use synthetic or sanitised fixtures. Keep identifiers and raw inputs out
  of error messages, CI logs and reports.
- Keep workflow permissions read-only unless a specific job requires more.
  Review changes to hooks and workflows before executing untrusted contributions.

## Supported versions

The project is currently under development.
No stable release has been published.
