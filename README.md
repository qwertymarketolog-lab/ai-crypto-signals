# AI Crypto Signals

A research-first platform for cryptocurrency market data, quantitative analysis, machine-learning research, explainable signals, backtesting, and paper trading.

> **Safety status:** research and paper-trading only. Live order execution is disabled and out of scope for the initial foundation.

## Project principles

- Evidence before confidence; missing or contradictory data produces `HOLD` / `INCONCLUSIVE`.
- No look-ahead leakage in datasets or backtests.
- A signal is not an order or a fill. Execution is recorded only after independent confirmation.
- LLMs explain and summarize evidence; they do not independently authorize trades or invent probabilities.
- Preserve signal events and auditable model/strategy versions.
- Exchange API credentials must never have withdrawal permissions.

## Initial scope

- Markets: Spot and Futures, with explicit market-type semantics.
- Initial exchange adapters: Binance, Bybit, OKX.
- Initial research universe: BTC/USDT, ETH/USDT, SOL/USDT.
- Initial timeframes: 5m, 15m, 1h, 4h, 1d.
- Interfaces planned: Web Dashboard and Telegram.
- Modes: analytics, historical backtesting, paper trading. Live trading remains disabled.

## Strategy research

- [BTCUSDT 4H SMA/Volume/ATR strategy specification](docs/strategies/BTCUSDT_4H_SMA_VOLUME_ATR.md)
- [BTCUSDT 4H strategy configuration](config/strategies/btcusdt_4h.json)
- [ADR 0003: Deterministic BTCUSDT 4H strategy semantics](docs/adr/0003-strategy-ambiguities.md)

The strategy is disabled by default. The document records unresolved interpretation choices that must be fixed before performance claims or production use.

## Architecture decisions

- [ADR 0001: Modular monolith](docs/adr/0001-modular-monolith.md)
- [ADR 0002: No live trading in MVP](docs/adr/0002-no-live-trading-mvp.md)
- [ADR 0003: Strategy ambiguities](docs/adr/0003-strategy-ambiguities.md)
- [ADR 0004: Independent Risk Engine](docs/adr/0004-independent-risk-engine.md)
- [ADR 0005: Backtest Integrity Gate](docs/adr/0005-backtest-integrity-gate.md)
- [ADR 0006: Event Log integrity and checkpoints](docs/adr/0006-event-log-integrity-and-checkpoints.md)

## Product

- [Product strategy](PRODUCT_STRATEGY.md)
- [Competitive intelligence follow-up](docs/product/competitive-intelligence-followup.md)
- [Signal DNA v1 specification](docs/specs/signal_dna_v1.md)
- [Data Integrity v1](docs/specs/data_integrity_v1.md)
- [Dataset Fingerprint and Backtest Identity v1](docs/specs/dataset_fingerprint_v1.md)

## Repository status

The project is being established incrementally. The foundation defines architecture, safety boundaries, a small domain core, and automated checks. It is not a profitable strategy, investment recommendation, or production trading system.

## Quick start

Requires Python 3.12+.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

## Documentation

- [Specification](docs/SPECIFICATION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Data policy](docs/DATA_POLICY.md)
- [Risk policy](docs/RISK_POLICY.md)
- [Signal lifecycle](docs/SIGNAL_LIFECYCLE.md)
- [Security](docs/SECURITY.md)
- [Contributing](CONTRIBUTING.md)

## License

No license has been selected. All rights reserved by default until a license is explicitly added.
