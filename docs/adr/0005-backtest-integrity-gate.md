# ADR 0005: Backtest Integrity Gate

- Status: Accepted
- Date: 2026-12-17
- Scope: admission of a versioned strategy/configuration into paper trading

## Context

A backtest performance metric is not sufficient evidence that a strategy result is credible. Look-ahead leakage, recursive indicator instability, unrealistic intrabar fills, weak out-of-sample validation, or optimistic costs can invalidate an otherwise attractive result. A weighted score must never conceal a critical defect or a missing critical test.

## Decision

Every backtest integrity report evaluates the complete, fixed check set below and applies a fail-closed admission gate. The report is tied to an immutable strategy version, config hash, commit SHA, environment, and dependency fingerprint.

### Status vocabulary

Each check has exactly one status:
- `PASS` — the check ran and met its documented acceptance criteria.
- `FAIL` — the check ran and violated its acceptance criteria.
- `WARN` — the check ran; a documented non-critical concern remains.
- `NOT_RUN` — the check was not executed or has no result.
- `ERROR` — the check could not produce a trustworthy result due to an execution or validation error.

A missing status is invalid and must be treated as `ERROR`. The report always includes every check, including checks not run.

### Critical checks

The following are critical:
1. `look_ahead`
2. `recursive_stability`
3. `intrabar_execution`
4. `oos_validation`
5. `fee_stress`
6. `slippage_stress`

For a critical check, only `PASS` is admissible. `FAIL`, `ERROR`, or `NOT_RUN` blocks admission. A critical `WARN` is also treated as non-passing and blocks admission until its acceptance criteria are resolved; a warning cannot silently weaken a critical gate.

### Non-critical checks

- `parameter_sensitivity`
- `trade_count_adequacy`

These checks affect the score but do not independently block admission. `WARN` and `FAIL` are scored as specified below. `NOT_RUN` and `ERROR` contribute zero points; the report must still expose their status and explanation.

### Score weights and points

Weights are fixed and sum to 1.00:

| Check | Weight | PASS points | WARN points | FAIL points |
|---|---:|---:|---:|---:|
| look_ahead | 0.20 | 1.0 | n/a | 0.0 |
| recursive_stability | 0.15 | 1.0 | n/a | 0.0 |
| intrabar_execution | 0.15 | 1.0 | n/a | 0.0 |
| oos_validation | 0.15 | 1.0 | n/a | 0.0 |
| fee_stress | 0.10 | 1.0 | n/a | 0.0 |
| slippage_stress | 0.10 | 1.0 | n/a | 0.0 |
| parameter_sensitivity | 0.10 | 1.0 | 0.5 | 0.0 |
| trade_count_adequacy | 0.05 | 1.0 | 0.5 | 0.0 |

Calculate the score as the unnormalized weighted sum:

`score = Σ(weight_i × points(status_i))`

For `NOT_RUN` or `ERROR`, `points(status)=0.0`. Do not renormalize the remaining weights: a non-critical check that was not run contributes zero, as required by this policy. Score is in [0, 1].

Critical `WARN` has no points mapping and is an admission-blocking non-pass. Reports may still calculate a diagnostic score by assigning zero points to it; admission remains BLOCK.

### Admission rule

```text
critical_fail = any(critical.status in {FAIL, ERROR})
critical_not_run = any(critical.status == NOT_RUN)
critical_non_pass = any(critical.status != PASS)

admission = ALLOW_PAPER
  only if critical_non_pass == false and score >= 0.80
otherwise BLOCK
```

The explicit `critical_non_pass` condition makes critical WARN fail closed as described above. `critical_fail` and `critical_not_run` remain separately reported booleans for diagnostics. A score at or above 0.80 never overrides a critical non-pass.

### Required report envelope

The report includes at minimum:
- `strategy`, `strategy_version`, `config_hash`, `commit_sha`;
- `environment`: Python version, OS/platform, dependency lock/fingerprint hash;
- report creation time and backtest/data references;
- every named check with status, evidence reference, and concise explanation;
- `critical_fail`, `critical_not_run`, `score`, `admission`;
- gate policy version and weights/threshold used.

Example shape (illustrative values only):

```json
{
  "strategy": "btcusdt_4h_sma_volume_atr",
  "strategy_version": "0.1.0",
  "config_hash": "sha256:<64-hex>",
  "commit_sha": "<git-commit-sha>",
  "environment": {
    "python": "3.12.x",
    "os": "<platform>",
    "deps_hash": "sha256:<64-hex>"
  },
  "checks": {
    "look_ahead": {"status": "PASS", "evidence_ref": "report://look-ahead"},
    "recursive_stability": {"status": "PASS", "evidence_ref": "report://recursive"},
    "intrabar_execution": {"status": "PASS", "evidence_ref": "report://intrabar"},
    "oos_validation": {"status": "PASS", "evidence_ref": "report://oos"},
    "fee_stress": {"status": "PASS", "evidence_ref": "report://fees"},
    "slippage_stress": {"status": "PASS", "evidence_ref": "report://slippage"},
    "parameter_sensitivity": {"status": "WARN", "evidence_ref": "report://sensitivity"},
    "trade_count_adequacy": {"status": "PASS", "evidence_ref": "report://trade-count"}
  },
  "critical_fail": false,
  "critical_not_run": false,
  "score": 0.95,
  "admission": "ALLOW_PAPER"
}
```

The example score is illustrative and is not a statement about the current strategy.

## Consequences

- A strategy cannot enter paper trading with any critical check missing, failed, errored, or warned.
- A high aggregate score cannot hide a critical defect.
- Non-critical warnings and missing checks reduce the score and remain visible.
- Every report is reproducible against its strategy/config/commit/environment identity.
- Admission applies only to the exact artifact tested; changing code, config, data assumptions, or gate policy requires a new report.

## Out of scope

- Declaring a strategy profitable or suitable for a particular person.
- Guaranteeing future performance from historical tests.
- Automatically enabling live trading or exchange order placement.
- Replacing statistical review with a single score.
