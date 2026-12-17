# Product Strategy — Verified Trading Intelligence

## Product thesis

AI Crypto Signals is a **Verified Trading Intelligence** product: a research-first system for making decisions inspectable, testing whether strategy results are credible, and preserving a verifiable decision record. It is not another signal-volume bot, grid/DCA executor, or no-code strategy marketplace.

Initial research scope remains Binance BTCUSDT 4H. Expansion requires evidence that the strategy and validation process are reliable.

## Product promises

1. Every decision is explainable and reproducible.
2. Every strategy is independently challenged by data-integrity checks and a separate risk boundary.
3. The record is inspectable; corrections remain linked rather than rewriting history.

These are product requirements, not claims that the current repository already implements them.

## Principles

- Evidence before confidence; missing/contradictory inputs fail closed.
- Signal, risk decision, order intent, acknowledgement, fill, and position are distinct facts.
- Risk Engine is logically independent inside the MVP modular monolith, not process-isolated.
- A critical integrity failure cannot be compensated by a high score.
- Publish rejection/hold reasons alongside approvals.
- Paper trading is simulation, not proof of live execution quality.
- No guaranteed returns, personalized investment advice, or autonomous LLM authorization.
- Live trading remains prohibited unless separately approved.

## MVP roadmap

### MVP 0.1 — Trustworthy Backtesting

1. Data Integrity v1.
2. Dataset Fingerprint and Backtest Identity.
3. Deterministic Backtester.
4. Backtest Integrity Gate.

Backtester is blocked until Hard Gate, Data Integrity, and dataset identity contracts are reviewed and explicitly accepted. Required evidence: reproducible backtest identity and proof that critical failures block admission. No such capability is claimed implemented today.

### MVP 0.2 — Independent Decisions

1. Independent Risk Engine.
2. Signal DNA.
3. Event Log and verification.
4. Paper Trading.

Required evidence: every decision is explainable, reproducible from pinned inputs, durably recorded, and verifiable. Current Risk Engine code remains a block-all stub.

### MVP 1.0 — Continuous Verification

- Strategy Health.
- Verification Engine.
- Verified Track Record.

Required evidence: degradation is visible over time and decision history is independently verifiable. Public track-record claims require signed records and trusted checkpoints.

## Strategic direction: Verification Layer

Verification Layer remains the strategic direction: a verification workflow for strategy/data artifacts and decision provenance, including artifacts from existing ecosystems such as Freqtrade.

Do not build a standalone verification product and a separate signal platform simultaneously. Defer standalone-product decision until customer demand is validated.

## Demand validation

Demand for independent backtest integrity, strategy-health monitoring, and public verifiable histories remains unvalidated. Use problem interviews, manually delivered sample reports, and small pilots before a full dashboard. Measure repeat usage, data-sharing consent, pilot conversion, willingness to pay, and the existing workflow replaced.

Competitor feature gaps remain hypotheses unless confirmed by current primary-source evidence. Individual checks such as look-ahead or recursive analysis are not unique differentiators; intended differentiation is the integrated evidence workflow.

## Non-goals

Exchange order placement/live execution, copy trading, no-code strategy builders, expansion beyond BTCUSDT 4H before validation, ML/LLM trade commands, uncalibrated scores, costly UI before customer validation, and unsupported profitability/safety/regulatory claims.

## Implementation status discipline

ADRs and product docs are specifications, not implementation evidence. Use IMPLEMENTED, PARTIALLY_IMPLEMENTED, SPECIFIED, PLANNED, or UNKNOWN and attach tests/runtime evidence to implementation claims.
