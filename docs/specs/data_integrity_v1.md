# Data Integrity v1

- Status: Specification
- Version: 1.0
- Scope: deterministic validation of complete OHLCV time series before fingerprinting or Gate evaluation
- Non-goal: repairing or synthesizing market data

## 1. Contract

The validator accepts a complete dataset and explicit validation context and returns an immutable report. Validation is series-level. Existing validate_ohlcv() remains a single-candle validator and may be reused for row-level invariants; it does not satisfy this contract alone.

Required context: symbol, exchange, timeframe, declared timestamp convention (candle-open or candle-close), fixed UTC as_of, configured close_lag, configured freshness_threshold, validation_version, dataset schema version, and numeric representation version.

The validator must not read wall-clock time internally. Identical input, context, and validator version produce identical check outcomes.

## 2. Required checks

| Check | Required condition | Failure semantics |
|---|---|---|
| Timestamp monotonicity | Strictly increasing | FAIL |
| Timestamp uniqueness | No duplicates | FAIL |
| Timeframe alignment | Every timestamp aligned to declared timeframe/calendar rule | FAIL |
| Interval continuity | Every expected adjacent interval exists | FAIL unless explicit versioned exception applies |
| Future candle | No candle later than latest fully closed candle implied by as_of and close_lag | FAIL |
| Staleness | Latest eligible candle within configured threshold | WARN or FAIL by versioned policy; never silently PASS |
| OHLC invariants | low <= open, low <= close, open <= high, close <= high, low <= high | FAIL |
| Volume | volume >= 0 | FAIL |
| Numeric validity | No NaN or Infinity | FAIL |
| Decimal precision | Values conform to declared source/normalization precision | WARN or FAIL by explicit policy |

Every check returns status and evidence. Missing execution is NOT_RUN; exceptions are ERROR. Any non-PASS Data Integrity result blocks the critical Gate check.

## 3. Timestamp semantics

The dataset must declare whether timestamps identify candle opening or closing instants. The validator must not infer this. For candle-open timestamps, a candle is eligible only after its scheduled close plus close_lag. For candle-close timestamps, eligibility uses the declared close instant. Exchange calendar/timezone rules are part of the timeframe definition.

All boundary timestamps must be timezone-aware UTC. Naive timestamps are invalid. Latest eligible candle is computed only from fixed as_of, declared convention, timeframe calendar, and close_lag. Later/incomplete candles are rejected.

## 4. Alignment, gaps, and exceptions

For fixed-duration crypto intervals, alignment is relative to the declared UTC epoch boundary and interval duration. Calendar intervals use an explicit calendar rule, not an assumed seconds count.

For continuously traded markets, unexpected missing intervals fail integrity. Exchange maintenance, listing/delisting, known outages, or intentionally partial datasets require explicit, versioned exception metadata with source evidence. Exceptions are never inferred or silently inserted.

The validator must not forward-fill, interpolate, duplicate, or synthesize candles. A corrected source candle is changed data and therefore a different fingerprint.

## 5. Staleness

Staleness is evaluated relative to fixed as_of, not process execution time. The report records latest eligible candle, computed age, freshness threshold, policy version, and status. Threshold is configuration, not a hidden constant. For Gate-critical admission, any non-PASS result blocks.

## 6. OHLCV and numeric representation

```text
low <= open
low <= close
open <= high
close <= high
low <= high
volume >= 0
```

Every numeric value must be finite; booleans are not numeric market values. Parsing rejects malformed strings and locale-dependent formats. Prices and volume preserve declared decimal semantics. No rounding is allowed to make invalid data pass. Precision inconsistency is surfaced according to a documented, versioned policy.

## 7. Report identity

Every report includes integrity_report_id (UUID), dataset_fingerprint, symbol/exchange/timeframe, start/end/candle_count, as_of/close_lag/freshness_threshold, timestamp convention/timeframe calendar version, validation_version, all check IDs/statuses/parameters/evidence/explanations, and overall result.

Report IDs are unique record identifiers, not fingerprint inputs. The same dataset and fixed context must yield the same check outcomes.

## 8. Acceptance criteria

- Full series validation, not only isolated candles.
- Strict monotonicity and uniqueness checked independently.
- Alignment and missing intervals checked.
- Future/incomplete candles rejected using fixed as_of and close_lag.
- Staleness configurable and reproducible.
- OHLC invariants, volume, finite numbers, and precision checked.
- No silent repair or synthesis.
- Exceptions require explicit versioned evidence.
- Every result traceable to validator version and input context.
- Any non-PASS critical Data Integrity result blocks Gate admission.

## 9. Non-goals

Backtesting, strategy/order simulation, performance metrics, automatic gap filling, and claims that structurally valid exchange data is truthful.
