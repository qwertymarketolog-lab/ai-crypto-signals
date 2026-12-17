# ADR 0004: Independent Risk Engine

- Status: Accepted with MVP boundary clarification — pending independent review
- Date: 2026-12-17
- Scope: research and paper-trading risk decisions; no exchange order placement

## Context

A strategy must not be the authority that evaluates its own risk. If risk limits, equity, drawdown, cooldown, or exposure are supplied by the strategy, a defective or compromised strategy can bypass controls.

## Decision

The Risk Engine is a logically independent domain boundary inside the MVP modular monolith, with a separate module/interface and no shared mutable state with the strategy. This is logical separation, not process or security isolation. Compromised code in the same Python process may bypass logical boundaries; MVP does not claim otherwise. Process/service isolation is deferred.

### Responsibility boundaries

- Strategy Engine proposes candidate facts only.
- Portfolio State Provider supplies an authoritative, timestamped, versioned snapshot.
- Risk Engine validates proposal/state, applies versioned limits, and returns APPROVE, REJECT, or HOLD.
- Event Log durably persists each decision and provenance.
- Paper workflow may consume approved paper intents only after separately implemented.

Risk Engine does not calculate indicators, interpret triggers, or modify strategy logic.

### Proposal and portfolio state

Proposal includes stable proposal/signal IDs, strategy identity/version, permitted side, entry/stop/optional target, signal time, and regime. It MUST NOT supply authoritative equity, peak equity, drawdown, open risk/positions, cooldown, or halted state.

Provider snapshot includes equity, peak equity, drawdown, open risk/exposure, open positions or canonical exposure summary, cooldown, halted, snapshot identity/version, and observation timestamp. Missing, stale, inconsistent, or unavailable state produces HOLD. Never substitute strategy-supplied values.

### Decision contract

APPROVE means proposal passes configured checks for the trusted snapshot. REJECT means invalid or violates a hard rule. HOLD means a safe decision cannot yet be made. Every result includes decision time, policy/limits version, exact limits snapshot, state snapshot hash, provider reference, and reason codes.

### Durable decision recording and atomicity

APPROVE is not externally observable until the corresponding RISK_DECIDED event is durably committed.

Decision persistence and the state transition that makes approval consumable must commit atomically, using one transaction where possible or a transactional outbox with idempotent dispatcher and a non-consumable pending state. If persistence fails, times out, or commit outcome is uncertain, the system MUST NOT return/expose APPROVE. Return HOLD or controlled failure and reconcile by idempotency key before retry. A process-local write followed by an unguarded return is insufficient.

### Idempotency and kill-switch

Identical canonical inputs with the same proposal identity reference the existing durable decision. Reuse of an idempotency key with different inputs is a conflict. A halted portfolio state can never produce APPROVE. Reset requires explicit external/operator authorization as a separate event and a fresh valid state snapshot. Strategy code cannot reset the switch.

### MVP isolation and stub status

MVP boundary: separate module/interface, no shared mutable state, trusted portfolio snapshot input, separate decision journal. This is not process isolation or a security sandbox.

Current src/crypto_signals/risk/gates.py is STUB_BLOCK_ALL: it denies every candidate because paper workflow is not implemented. It is not a functioning Risk Engine.

## Consequences

Risk can veto proposals at the domain-contract level; persistence failure cannot create a usable approval; provider freshness, consistency, idempotency, and durable-write behavior are mandatory tests; same-process compromise is outside MVP protection. APPROVE does not authorize live trading or exchange order placement.

## Out of scope

Exchange order placement, custody, withdrawals, liquidation, portfolio rebalancing, strategy signal generation, indicators, optimization, and production process isolation.
