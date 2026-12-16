# ADR 0004: Independent Risk Engine

- Status: Accepted
- Date: 2026-12-17
- Scope: research and paper-trading risk decisions; no exchange order placement

## Context

A strategy must not be the authority that evaluates its own risk. If risk limits, account equity, drawdown, cooldown, or open exposure are supplied by the strategy, a defective or compromised strategy can bypass the controls. Risk decisions must be reproducible and auditable independently of signal generation.

## Decision

Implement the Risk Engine as a separate domain boundary. It evaluates a normalized proposal against versioned limits and a trusted Portfolio State Provider. The strategy does not know risk limits and does not calculate or submit portfolio state.

### Responsibility boundaries

- **Strategy Engine:** proposes a candidate and supplies only proposal facts.
- **Portfolio State Provider:** supplies an authoritative snapshot for the current execution mode.
- **Risk Engine:** validates proposal and state, applies limits, and returns APPROVE, REJECT, or HOLD.
- **Event Log:** persists each decision and its provenance as an append-only event.
- **Broker/Execution layer:** consumes approved paper intents only after this ADR's research scope; approval is not an order acknowledgement or fill.

The Risk Engine does not calculate indicators, interpret strategy triggers, or modify strategy logic.

### Proposal contract

The strategy-facing proposal contains:
- `proposal_id` and `signal_id` (stable identifiers);
- `strategy_id`, `strategy_version`;
- `side` (LONG/SHORT only when the market configuration permits it);
- `entry_price`, `stop_loss`, optional `take_profit`;
- `signal_time`, `regime`.

It MUST NOT contain authoritative `equity`, `peak_equity`, `drawdown_pct`, `open_risk_pct`, `open_positions`, `cooldown_until`, or `halted` fields. Such caller-supplied values are ignored or rejected, never trusted.

### Portfolio State Provider

The provider exposes a mode-neutral interface returning a timestamped, versioned snapshot:
- `equity`
- `peak_equity`
- `drawdown_pct`
- `open_risk_pct`
- `open_positions` (or a canonical exposure summary)
- `cooldown_until`
- `halted`
- snapshot identity/version and observation timestamp.

Provider implementations are selected outside the Risk Engine:
- Backtest: Backtest Broker state.
- Paper: Paper Broker state.
- Future live mode: exchange adapter/reconciled account state, only after separate authorization.

The Risk Engine consumes the interface, not provider-specific APIs. Missing, stale, internally inconsistent, or unavailable state produces HOLD (fail closed); it must never substitute values from the strategy proposal.

### Decision contract

The response is one of:

- **APPROVE** — proposal passes all configured checks for the supplied state snapshot.
- **REJECT** — proposal is invalid or violates a hard rule; return one or more stable reason codes.
- **HOLD** — decision cannot safely be made yet; include the condition or evidence needed to retry.

Every response includes decision time, policy/limits version, the exact `limits_snapshot`, `state_snapshot_hash`, provider snapshot reference, and reason codes. No response is an execution guarantee.

### Minimum policy behavior

- Validate positive finite prices, side/market compatibility, stop direction, and risk-distance constraints.
- Enforce maximum risk per trade, aggregate open risk/exposure, leverage/exposure limits, cooldown, and configured portfolio drawdown limits.
- Fail closed when proposal, configuration, provider state, or required limits are missing or invalid.
- Apply limits from a versioned policy snapshot; do not silently change thresholds between decisions.
- Duplicate `proposal_id`/decision requests must be idempotent: return/reference the existing decision or reject conflicting reuse, never create an ambiguous second authorization.

### Kill-switch

When `drawdown_pct >= 10.0` (percentage points, not a fraction), the provider/state controller sets `halted=true`. While halted, the Risk Engine MUST NOT return APPROVE. New proposals return REJECT with `KILL_SWITCH_HALTED` (or HOLD only if the halt state itself cannot be trusted). The system remains halted until an explicit manual confirmation is recorded as a separate operator event and a fresh valid state snapshot confirms the reset. A strategy cannot reset the switch.

The threshold is the currently approved project default; any future change requires a versioned policy decision. No automatic liquidation or conversion to USDT is implied.

### Audit and event persistence

Every risk evaluation appends a `RISK_DECIDED` event to the global Event Log, including:
- proposal and signal identifiers;
- decision, reason codes, decision timestamp;
- policy version and limits snapshot;
- Portfolio State Provider identity/version and `state_snapshot_hash`;
- references to the immutable Signal DNA, where present.

Event persistence must be append-only. A correction is a new linked event; prior decisions are not overwritten. The hash-chain and canonical serialization contract is defined in Signal DNA v1. Event persistence and decision handling must avoid returning APPROVE if the decision cannot be durably recorded.

## Consequences

- Risk can independently veto a strategy proposal.
- Backtest and paper modes share the same Risk Engine contract while using different trusted state providers.
- Decisions can be replayed/audited against exact limits and portfolio state.
- Provider freshness, consistency, idempotency, and durable-write behavior become explicit test requirements.
- APPROVE does not authorize live trading, exchange order placement, or any operation outside the configured research/paper mode.

## Out of scope

- Exchange order placement, custody, withdrawals, liquidation, or portfolio rebalancing.
- Strategy signal generation, indicator calculations, and optimization.
- A production distributed service; this is a modular-monolith boundary initially.
