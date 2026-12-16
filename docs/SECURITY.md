# Security and operational controls

- Secrets are supplied at runtime and never committed.
- Market-data credentials should be read-only.
- Any future trading key must have withdrawals disabled and be isolated from ingestion credentials.
- Live trading defaults to disabled and requires a separate explicit approval gate.
- Logs must redact secrets and sensitive account data.
- Validate exchange responses and treat remote payloads as untrusted input.
- Review and audit dependencies; run secret scanning.
- Apply least privilege to CI and deployment identities.
- Record security-relevant configuration changes and operator actions.
