# Dataset Fingerprint and Backtest Identity v1

- Status: Specification
- Version: 1.0
- Scope: deterministic identity contracts only; no Backtester implementation

## 1. Dataset identity

The identity binds exact ordered OHLCV observations and their interpretation. Required metadata: symbol, timeframe, exchange, UTC start/end, candle_count, dataset_schema_version, numeric_representation_version, canonicalization (RFC8785), dataset_fingerprint (sha256:<64 lowercase hex>), and integrity_report_id.

The fingerprint payload includes normalized metadata and every candle row. It excludes integrity_report_id and report-generation timestamps because those are provenance references, not intrinsic dataset content. The integrity report independently references the resulting fingerprint.

## 2. Candle payload and ordering

Each row contains timestamp and OHLCV. Rows are sorted by the declared timestamp instant before hashing. Duplicate timestamps are rejected, never deduplicated. Different source order with the same valid rows yields the same fingerprint after canonical ordering.

The payload includes symbol, exchange, timeframe, timestamp convention, dataset schema version, numeric representation version, and every normalized timestamp/OHLCV value. Any included field change changes the fingerprint.

## 3. Decimal canonicalization and JCS

RFC 8785 defines canonical JSON and IEEE-754 number semantics. It must not be assumed to preserve arbitrary Python Decimal values as JSON numbers exactly.

Financial decimal values are represented as normalized decimal strings before JCS serialization. The numeric representation version defines accepted syntax, scale/precision per field, trailing-zero policy, negative-zero normalization, and rejection of NaN/Infinity. No implicit rounding is allowed. Precision outside the declared contract is rejected or requires a new representation version.

Canonical JSON bytes are produced using RFC 8785 JCS over the JSON-compatible payload. Fingerprint is SHA-256 over exact UTF-8 bytes, stored with the sha256: prefix. Do not substitute json.dumps(sort_keys=True) and call it JCS.

No JCS dependency may be added until package/version, Python compatibility, maintenance, and license are reviewed and explicitly approved.

## 4. Backtest identity

Deterministic identity includes at least dataset_fingerprint, strategy_id, strategy_version, config_hash, and commit_sha. It additionally pins execution-model version, backtest schema version, and any runtime/dependency fingerprint that can materially alter results. These are explicit extensions to the approved minimum.

backtest_id = SHA256(JCS(canonical_backtest_identity))

Identity schema/version is included in the hashed payload. Identical canonical inputs produce the same ID. Any changed input produces a different ID, subject to SHA-256 collision assumptions.

A Gate-eligible report includes backtest_id, dataset_fingerprint, integrity_report_id, strategy ID/version, config_hash, commit_sha, execution-model version, and report schema version. Missing or mismatched references invalidate the report for Gate evaluation.

## 5. Example envelope (illustrative)

```json
{
  "dataset_fingerprint": "sha256:<64-hex>",
  "symbol": "BTCUSDT",
  "timeframe": "4H",
  "exchange": "binance",
  "start": "2023-01-01T00:00:00Z",
  "end": "2026-12-31T00:00:00Z",
  "candle_count": 8760,
  "integrity_report_id": "<uuid>",
  "canonicalization": "RFC8785"
}
```

## 6. Acceptance criteria

Payload and metadata fully specified; deterministic timestamp ordering; duplicate rejection; explicit versioned decimal representation; JCS distinguished from key sorting; approved minimum identity inputs included; execution-model/schema versions pinned; Gate rejects missing/mismatched references. No Backtester, simulator, or metric engine is included.
