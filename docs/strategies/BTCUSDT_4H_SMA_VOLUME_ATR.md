# BTCUSDT 4H strategy specification

- Status: Research specification; not approved for live execution.
- Version: 0.1.0
- Market: BTCUSDT Spot; Futures/shorts are optional and disabled by default.
- Signal timeframe: 4h.
- Evaluation: only fully closed candles. All lookbacks exclude the current candle unless explicitly stated.
- Strategy inputs: SMA(7/14/28) on close; volume SMA(5/10); ATR(14); rolling high/low(10/20/30).

## Indicators

- MA7, MA14, MA28: simple moving averages of close.
- VolMA5, VolMA10: simple moving averages of volume.
- ATR14: true-range average; implementation method (Wilder/RMA vs SMA) must be fixed and versioned before backtest comparison.
- HighestHigh(N)/LowestLow(N): rolling extrema of the preceding N completed candles, excluding the signal candle.

## Regime state machine

Evaluate CAPITULATION before directional regimes so panic-reversal conditions are not masked by a trend label.

- BULL: close > MA28 and MA7 > MA14 and (MA28 rising over the configured comparison horizon OR MA14 > MA28).
- BEAR: close < MA28 and MA7 < MA14 and MA28 falling over the configured comparison horizon.
- CAPITULATION: drawdown from the highest high of the preceding 30 candles >= 25%, volume > 2.5 * VolMA10, and lower wick > 50% of candle range.
- NEUTRAL: otherwise. No new entries.

The precise MA28 slope horizon and wick denominator convention must be versioned in strategy config. A zero-range candle is invalid for wick-ratio calculations.

## Long entries

### A — Breakout
All conditions: BULL; close > preceding 10-candle high; volume > 1.8 * VolMA10; close > MA14; MA7 > MA14. Enter on close in simulation, or model a separately configured retest order. Initial stop is the tighter valid risk level selected by the strategy policy from entry - 1.5*ATR and signal-candle low; this selection must be explicit in implementation. Take 50% at +2R; trail remaining size on a closed 4h close below MA14.

### B — Trend pullback
All conditions: BULL; low <= MA28*1.01 and close > MA28; volume < VolMA10; close > MA7 OR a confirmed bullish candle pattern. Entry on confirmation close. Stop: signal low - 0.5*ATR. Primary objective: prior swing high; thereafter trail by MA14.

### C — Capitulation accumulation
Requires CAPITULATION plus a reversal confirmation: lower wick >= 2*body OR a bullish reversal after a configured consecutive-red-candle count. Planned tranches are 30% / 30% / 40%: first near low + 0.5*ATR; second after close above MA7; final after close above MA28. Hard invalidation: capitulation low - 1.5*ATR. No averaging below the hard invalidation. The tranche percentages refer to the strategy's precomputed maximum position allocation, not independent 1%-risk trades.

## Long exits

- Momentum exhaustion: after gain >= 25%, a new high with volume below VolMA5; reduce 50–70% (configured fraction).
- Trailing: close below MA14 (aggressive) or MA28 (volatility mode).
- Structural break: close below MA28 and a confirmed lower high; close remaining position.
- Hard stop: trigger from executable price/stop monitoring, not only candle close. Backtest fill convention and gap-through behavior must be specified.

## Optional Futures shorts

Disabled by default. Enable only in a separate futures configuration after funding, liquidation, leverage, margin mode, and contract-size modeling are implemented.

- Breakdown: BEAR; close < MA28; MA7 < MA14 < MA28; close below preceding 10-candle low; volume > 1.5*VolMA10. Stop at entry + 1.5*ATR or a separately defined MA14-based rule. Profit ladder may take 50% at -10% and remainder at -20%, with a trailing MA7 alternative.
- Retest: BEAR; rebound to MA14/MA28 or broken support; rebound volume < VolMA10; confirmed bearish reversal; stop above rebound high + 0.5*ATR.
- Cover: reduce 50% on seller capitulation (volume > 2.5*VolMA10 plus long lower wick); close on close > MA14 or configured profit objective.

## Risk and operational controls

- Nominal risk budget: 1% of account equity per strategy position, calculated from entry-to-stop distance plus estimated fees and slippage. Position notional must also respect exposure and leverage caps.
- Spot exposure cap: 100%; Futures leverage cap: 2x maximum, but default disabled.
- Backtest round-trip fee/slippage assumption: 0.1% as an initial placeholder; model entry and exit costs separately and replace with venue-specific schedules.
- Whipsaw filter: ignore breakout when ATR/close < 0.8%.
- After a stop: pause new entries for two completed 4h candles; do not enter against MA28 direction during cooldown.
- Portfolio drawdown stop: at -10%, halt strategy and require manual review. The stated conversion to USDT is a separate execution action and is not implemented by this research strategy.
- Never use martingale sizing. No order placement in this milestone.

## Required configuration defaults

See `config/strategies/btcusdt_4h.json`. All thresholds must be persisted with each backtest and signal for reproducibility.

## Open specification decisions before production backtesting

1. Define MA28 slope lookback and whether rising/falling means strict comparison or regression slope.
2. Define exact lower-wick ratio denominator (full candle range) and bullish/bearish candle pattern definitions.
3. Define consecutive-red count for capitulation reversal.
4. Resolve the conflict between stop alternatives (entry - 1.5 ATR vs signal low; choose a deterministic policy).
5. Define volatility mode selection for MA14 vs MA28 trailing.
6. Define lower-high confirmation window and whether structural break uses confirmed swing pivots.
7. Define partial-exit behavior when multiple exit conditions occur on one candle; apply deterministic precedence.
8. Specify stop fill model for gaps, intrabar ordering, and simultaneous stop/target touches.
9. Clarify whether +15% / +20% pseudocode thresholds remain or are superseded by the prose thresholds +25%.
10. Define DCA tranche prices and sizing as fractions of max risk-bounded position, never as fixed capital percentages without stop-distance recalculation.

These are not cosmetic details: different choices can materially change trade count, drawdown, and backtest results. Until resolved, results must be labeled exploratory and must not be used to claim strategy performance.
