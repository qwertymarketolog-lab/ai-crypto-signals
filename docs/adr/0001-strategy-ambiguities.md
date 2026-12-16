# ADR 0001: Deterministic BTCUSDT 4H strategy semantics

- Status: Accepted for research/backtest implementation
- Date: 2026-12-17
- Scope: BTCUSDT 4H SMA/volume/ATR strategy
- Decision owners: project maintainers

## Context

The initial strategy description left material degrees of freedom in trend classification, pivot confirmation, stop selection, DCA sizing, and intrabar execution. Different interpretations can materially change trades and reported performance.

## Decisions

1. MA28 slope is the percentage change from MA28[t-3] to MA28[t]. Rising is strictly > +0.15%; falling is strictly < -0.15%; otherwise flat.
2. Pivot High/Low use strict 2-left/2-right extrema. A pivot is usable only after the second right-hand candle closes. Lower High requires the latest two confirmed pivot highs in the prior 30 bars to descend and at least one confirmed pivot low between them. BOS additionally requires close < MA28 and low < preceding 10-bar low.
3. Structural stop is Low_signal - 0.25*ATR when its entry distance is <=2*ATR; otherwise use Entry - 1.5*ATR. Reject any selected stop farther than 3% from entry.
4. Intrabar SL/TP collision resolves SL_FIRST. Close-based moving-average exits are evaluated only after intrabar protective orders. Gap-through stops use the worse executable price (open vs stop) before adverse slippage.
5. DCA uses one 1%-of-equity risk budget split 30/30/40. For each valid tranche q_i = (w_i*Risk_USD)/max(P_i-SL_final, 0.25*ATR). Skip P_i <= SL_final and cap aggregate notional using max_position_notional.

## Consequences

- Implementations and backtests must use these semantics and persist the full configuration/version with each run.
- Confirmed pivots are delayed; no retrospective signals may use a pivot before its confirmation close.
- DCA sizing is risk-budget based, not a fixed fraction of account balance.
- SL-first is intentionally conservative where 4h OHLCV cannot reveal intrabar ordering.
- These decisions define research behavior only; they do not authorize exchange execution.

## Known follow-up

Candle-pattern definitions, trailing-mode selection, simultaneous close-based partial-exit precedence, and venue-specific cost calibration remain separate research decisions.
