# Contributing

1. Create a focused branch from `develop`.
2. Add tests for observable behavior and keep changes scoped.
3. Run `pytest` and `ruff check .`.
4. Open a pull request into `develop`; do not push feature work directly to `main`.
5. Describe evidence, limitations, data assumptions, and operational risks.

Preserve raw exchange payloads separately from normalized records. Use UTC and explicit exchange, symbol, market type, and timeframe. Attach strategy/model versions to predictions and signals. Never commit secrets or account data. Live execution requires a separate reviewed decision and explicit authorization.
