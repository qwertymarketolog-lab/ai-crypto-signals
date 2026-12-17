# ADR 0005: Backtest Integrity Gate

- Status: Proposed revision — pending independent review
- Date: 2026-12-17
- Scope: admission of an exact, versioned strategy/data artifact into paper research

## Context

The previous weighted admission rule made trade-count adequacy non-critical. A high score could therefore compensate for inadequate evidence. This contradicts the Gate's fail-closed purpose.

## Decision: two independent layers

The boolean Hard Gate is the only admission authority. Quality Score is diagnostic and comparative only.

### Status vocabulary

Every check has exactly one status:
- PASS: executed and all documented criteria passed.
- FAIL: executed and one or more criteria failed.
- WARN: executed with a documented concern. WARN on a critical check blocks admission.
- NOT_RUN: not executed.
- ERROR: execution/validation failed; no trustworthy result.
- INSUFFICIENT_EVIDENCE: evidence cannot support a reliable conclusion.

Missing results, unknown statuses, unsupported check versions, missing evidence, duplicate check IDs, or missing critical checks block admission.

### Critical checks

All eight checks are critical:
1. data_integrity
2. look_ahead
3. recursive_stability
4. intrabar_execution
5. oos_validation
6. fee_stress
7. slippage_stress
8. trade_count_adequacy

Only PASS satisfies a critical check. FAIL, WARN, NOT_RUN, ERROR, and INSUFFICIENT_EVIDENCE block admission.

### Layer 1 — boolean Hard Gate

The complete critical set must be present exactly once, supported, and backed by required evidence. Dataset fingerprint and integrity report ID must match the referenced Data Integrity report.

```text
admission = ALLOW_PAPER
  iff every required critical check is present exactly once
  and every critical check status == PASS
  and required evidence is present and valid
  and dataset_fingerprint is present
  and integrity_report_id is present and matches
otherwise BLOCK
```

No score, manual override, or non-critical result can change BLOCK into ALLOW_PAPER. There is no ALLOW_LIVE. ALLOW_PAPER applies only to the exact research artifact and does not authorize exchange order placement.

### Trade Count Adequacy

Gate configuration carries versioned parameters: min_trades_oos, min_oos_duration, and min_regime_coverage. Values must be calibrated from historical evidence and stored in Gate configuration, not invented or hardcoded in application code.

Regime coverage assesses BULL, BEAR, and NEUTRAL using a classifier that does not use future information. Proposed minimum coverage is at least two of three regimes; if coverage cannot be established reliably, return INSUFFICIENT_EVIDENCE.

If OOS trade count is below configured min_trades_oos, return INSUFFICIENT_EVIDENCE and BLOCK. OOS duration and regime coverage are evaluated separately. A 12-month duration is only a calibration candidate, not an approved fixed threshold.

### Layer 2 — Quality Score

Quality Score is diagnostic for reporting/comparing versions. It may include non-critical checks such as parameter_sensitivity and other documented robustness diagnostics.

The historical 0.80 threshold is not an admission threshold in MVP. Critical-check weights are not used for admission. Score never overrides Hard Gate. Any formula, weights, or normalization must be versioned and disclosed. If a comparable score cannot be computed, report it as unavailable.

### Check result envelope

Each result includes check_id, status, severity, evidence or explicit evidence reference, explanation, parameters, and check_version.

The Gate report includes gate_policy_version, dataset_fingerprint, integrity_report_id, strategy ID/version, config hash, commit SHA, backtest ID and execution-model version when applicable, all critical and non-critical results, optional Quality Score, final admission, and machine-readable block reasons.

### Illustrative outcomes

| Critical results | Quality Score | Admission |
|---|---:|---|
| All eight PASS | 0.45 | ALLOW_PAPER |
| Trade count INSUFFICIENT_EVIDENCE | 1.00 | BLOCK |
| data_integrity FAIL | 1.00 | BLOCK |
| oos_validation NOT_RUN | 0.99 | BLOCK |
| All critical PASS; parameter_sensitivity FAIL | 0.70 | ALLOW_PAPER; report quality concern |

These examples do not assert that any current strategy has passed.

## Consequences

Critical data/evidence failures cannot be compensated by aggregate metrics. Trade-count adequacy is mandatory. Admission is tied to exact data, strategy, config, code, and policy identity. The Gate remains a specification until implemented and independently tested.

## Implementation boundary

This ADR does not authorize Backtester implementation in this revision. Backtester work remains blocked until Hard Gate, Data Integrity, and dataset identity contracts are reviewed and explicitly accepted by the project owner.

## Out of scope

Profitability guarantees, personalized suitability, live trading, exchange order placement, or replacing statistical review with a scalar score.
