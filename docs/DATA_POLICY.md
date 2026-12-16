# Data policy

- Store exchange, market type, symbol, timeframe, event time, ingestion time, and source identity explicitly.
- Use UTC internally; preserve source timestamps and raw payloads.
- Keep raw evidence immutable. Normalized and derived datasets retain source references and transformation versions.
- Detect missing intervals, duplicate candles, out-of-order events, impossible OHLC relationships, invalid volumes, and stale feeds.
- Never silently forward-fill missing observations for signal generation.
- Distinguish exchange-reported data from derived estimates.
- UNKNOWN or INCONCLUSIVE data quality blocks confident downstream decisions.
- Backtest datasets must be point-in-time correct; future information must not enter features.
