# Security Policy

This repository currently supports research and paper-trading foundations only. Live order execution is disabled.

- Never commit credentials, account identifiers, or private trading data.
- Use runtime environment variables or a secret manager.
- Prefer read-only keys for market-data collection.
- Any future trading key must have withdrawals disabled and be isolated from ingestion credentials.
- Redact secrets from logs and error reports.
- Treat exchange responses as untrusted input.
- Future live execution requires an explicit enablement gate, independent risk limits, a kill switch, idempotent order handling, audit events, and a reviewed threat model.

Report vulnerabilities privately to the repository owner; do not publish exploitable details in public issues.
