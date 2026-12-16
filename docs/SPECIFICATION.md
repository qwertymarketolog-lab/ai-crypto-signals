# Product specification

## Purpose
Build an auditable platform that collects cryptocurrency market data, computes quantitative features, evaluates model outputs, publishes explainable signals, and measures them through leakage-resistant backtests and paper trading.

## Initial scope
- Markets: Spot and Futures, with separate position semantics.
- Exchanges: Binance, Bybit, OKX.
- Initial symbols: BTC/USDT, ETH/USDT, SOL/USDT.
- Timeframes: 5m, 15m, 1h, 4h, 1d.
- Interfaces planned: web dashboard and Telegram.
- Modes: analytics, backtesting, paper trading. Live trading is excluded from the MVP.

## Signal contract
A signal should include a stable ID, exchange, symbol, market type, direction, timeframe, observation time, entry zone, invalidation/stop, targets, expiry, risk/reward, evidence references, strategy version, model version, and lifecycle events.

Allowed decisions: BUY, SELL, HOLD, INCONCLUSIVE. A Spot SELL means reduce/close an existing long; it does not open a short. Futures direction and position mode must be explicit.

## MVP acceptance
- At least two exchange market-data adapters with contract tests.
- Gap, duplicate, timestamp, and OHLCV validation.
- Reproducible feature generation and versioned definitions.
- Predictions/signals stored with provenance.
- Chronological backtests accounting for fees, slippage, and funding where applicable.
- Paper trading without exchange order submission.
- CI, tests, and reproducibility by signal ID.

No guaranteed returns, autonomous LLM trade instructions, custody, withdrawals, or live execution.
