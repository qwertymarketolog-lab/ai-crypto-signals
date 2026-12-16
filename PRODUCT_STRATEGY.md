# Product Strategy — Verified Trading Intelligence

## Product thesis

AI Crypto Signals is a **Verified Trading Intelligence** product: a research-first system for making trading decisions inspectable, testing whether strategy results are credible, and preserving a verifiable record of decisions. It is not positioned as another signal-volume bot, grid/DCA executor, or no-code strategy marketplace.

The initial research scope remains one market, one symbol, and one timeframe: Binance BTCUSDT 4H. Expanding that scope requires evidence that the current strategy and validation process are reliable.

## Three product promises

1. **Every decision is explainable and reproducible.** A signal carries its strategy version, configuration hash, source candle, evidence, and risk decision.
2. **Every strategy is independently challenged.** Backtest integrity checks and a separate Risk Engine can block a strategy or proposed trade; the strategy cannot waive those controls.
3. **The record is inspectable.** Approved, rejected, held, superseded, and completed decisions remain represented in an append-only history. Public performance claims must be traceable to the underlying records and assumptions.

These are product requirements, not claims that the current repository already implements them.

## Product principles

- Evidence before confidence; missing or contradictory inputs fail closed.
- A signal, risk decision, order intent, order acknowledgement, fill, and position are distinct facts.
- The Risk Engine is a separate technical boundary and receives portfolio state from a trusted provider.
- Historical records are not rewritten. Corrections and lifecycle changes are new linked records/events.
- A critical integrity failure cannot be compensated for by a high aggregate score.
- Publish rejection and hold reasons alongside approvals; do not cherry-pick successful signals.
- Paper trading is simulation, not proof of live execution quality.
- No guaranteed returns, personalized investment advice, or autonomous LLM authorization.
- Live trading, additional exchanges, more symbols/timeframes, ML/LLM trading logic, and execution bots remain out of scope until explicitly approved.

## MVP sequence

1. **Backtest Integrity** — leakage, recursive stability, intrabar model, OOS, fee and slippage stress, parameter sensitivity, and trade-count adequacy.
2. **Independent Risk Engine** — APPROVE / REJECT / HOLD, trusted portfolio state, limits snapshots, kill-switch, and immutable decisions.
3. **Signal DNA** — immutable decision-time record with strategy/config provenance and evidence.
4. **Paper Trading** — simulated order/position lifecycle recorded as events, without exchange order placement.
5. **Public Track Record** — publish a verifiable, append-only history after the event and integrity contracts are implemented.
6. **Strategy Health** — monitor drift and compare expected behavior with paper/live observations only when comparable data exists.

The ordering is intentional: public presentation must not precede reliable measurement and provenance.

## Initial product surfaces

### Verified Signals

A narrowly scoped feed of BTCUSDT 4H decisions, including APPROVE, REJECT, and HOLD; each record links to its evidence, risk verdict, strategy version, and subsequent event history. Subscription packaging and pricing are hypotheses, not validated decisions.

### Strategy Health

An audit and monitoring workflow for third-party systematic traders, potentially including users of Freqtrade and similar tools. Candidate outputs include backtest-vs-observation drift, execution-cost deviations, signal-frequency changes, drawdown context, and data/strategy version provenance. The initial target user and willingness to pay are unvalidated.

## Demand hypotheses and validation before expensive UI

### Hypotheses

- Traders may pay for independent evidence that a backtest is not obviously compromised by leakage, unstable recursive indicators, optimistic fills, or weak out-of-sample design.
- Systematic traders may pay to detect when observed strategy behavior diverges from the tested baseline.
- A public, complete signal history may increase trust in a signal product.
- A single BTCUSDT 4H strategy may produce too few opportunities to support a compelling standalone real-time subscription.
- Users may prefer reports and integrations over a new dashboard.

None of these hypotheses is established by competitor feature matrices or documentation alone.

### Low-cost validation plan

1. Conduct problem interviews with systematic traders and discretionary signal subscribers. Ask for recent examples of failed backtests, unexpected live drift, and existing audit workflows; do not pitch a solution first.
2. Offer a manually delivered sample integrity report using a small number of volunteer strategies and explicit data/assumption limitations.
3. Test a Strategy Health report with Freqtrade users: compare a pinned backtest artifact/config/version with a supplied dry-run or paper-trade export.
4. Publish a transparent BTCUSDT 4H paper research log only after event provenance and integrity checks work end to end.
5. Measure concrete behavior: report requests, repeat usage, data-sharing consent, pilot conversion, willingness to pay, and the workflow users would replace.
6. Do not build a costly UI until repeated use and a credible paid pilot indicate a real workflow and buyer.

No market size, conversion rate, price point, or demand level is asserted here.

## Competitive posture

Cryptohopper, Bitsgap, Coinrule, and Freqtrade already offer meaningful combinations of strategy tooling, automation, backtesting, paper/dry-run modes, integrations, and/or APIs. Freqtrade in particular documents look-ahead analysis, recursive analysis, protections, and optimization. Those individual technical checks are not unique differentiators.

The intended differentiation is the integrated workflow: explicit integrity gates, an independent risk boundary, reproducible decision records, and a public verification format. Competitor gaps remain hypotheses unless confirmed by current primary-source evidence.

## Non-goals for this milestone

- Grid/DCA execution bots, exchange order placement, multi-exchange execution, copy trading, and no-code strategy builders.
- Expanding beyond BTCUSDT 4H or enabling shorts.
- ML/LLM-generated trade commands or uncalibrated quality/probability scores.
- React, Telegram, or a full dashboard before product validation.
- Claims of profitability, safety, or regulatory status unsupported by evidence.

## Success criteria for this product phase

- The integrity report is deterministic and blocks on every critical failure or missing critical check.
- Risk decisions can be reproduced from immutable proposal, limits, and portfolio-state provenance.
- Signal DNA and lifecycle events are separately stored and independently verifiable.
- Paper outcomes are derived from events rather than mutable signal fields.
- The team can run a small external pilot and collect evidence of repeat usage and willingness to pay before investing in a polished UI.
