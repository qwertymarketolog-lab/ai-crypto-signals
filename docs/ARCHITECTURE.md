# Architecture

## Style
Begin as a modular monolith. Keep bounded domains explicit; extract services only when measured scaling or isolation needs justify it.

## Modules
- market_data: exchange adapters, collectors, normalization, validation, raw payload capture.
- indicators and quantitative: deterministic indicators, features, statistical baselines.
- ai_engine: training, inference, model registry, optional evidence-grounded LLM explanations.
- signal_engine: deterministic decision policy, signal validation and lifecycle.
- risk: exposure limits, sizing constraints, drawdown guards, kill switch.
- backtesting and paper_trading: simulation, costs, orders, positions, simulated fills.
- storage, api, frontend, telegram_bot: persistence and delivery interfaces.

## Data flow
Exchange REST/WebSocket -> raw capture -> normalization -> validation -> canonical market data -> features -> model/quantitative evidence -> deterministic decision policy -> risk gate -> append-only signal events -> dashboard/Telegram.

Invalid or incomplete inputs stop at validation. Do not fabricate candles or confident signals.

## Infrastructure direction
PostgreSQL/TimescaleDB for durable storage; Redis Streams for transient events; FastAPI backend; React + TypeScript dashboard; Lightweight Charts; aiogram; CCXT as an adapter option, backed by exchange-specific contract tests.

An analytical signal, paper order, exchange order, and confirmed fill are distinct entities.
