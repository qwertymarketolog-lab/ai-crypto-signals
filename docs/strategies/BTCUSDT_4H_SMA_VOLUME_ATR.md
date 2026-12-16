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

### Deterministic regime definitions

- MA28 slope over three completed bars:
  `slope28_pct = ((MA28[t] - MA28[t-3]) / MA28[t-3]) * 100`.
- `MA28_rising` iff slope28_pct > +0.15%; `MA28_falling` iff slope28_pct < -0.15%; otherwise MA28 is flat.
- CAPITULATION drawdown uses the maximum high of the **preceding 30 completed candles**, excluding the current signal candle: `dd30_pct = (HH30_prev - low[t]) / HH30_prev * 100`. This corrects the earlier lookback mismatch.
- Lower wick is `min(open, close) - low`; candle range is `high - low`. A zero/non-positive range is invalid and cannot trigger CAPITULATION.
- CAPITULATION requires `dd30_pct >= 25`, `volume > 2.5 * VolMA10`, and lower-wick/range >= 0.50. Evaluate it before BULL/BEAR.
- BULL requires close > MA28, MA7 > MA14, and MA28_rising. BEAR requires close < MA28, MA7 < MA14, and MA28_falling. All other cases are NEUTRAL.

## Long entries

### A — Breakout
All conditions: BULL; close > preceding 10-candle high; volume > 1.8 * VolMA10; close > MA14; MA7 > MA14. Enter on close in simulation, or model a separately configured retest order. Initial stop is selected deterministically. Let `SL_struct = Low_signal - 0.25*ATR` and `dist_struct = Entry - SL_struct`. If `dist_struct <= 2.0*ATR`, use `SL_struct`; otherwise use `Entry - 1.5*ATR`. Reject the entry if the selected stop distance exceeds 3.0% of entry or is non-positive. Take 50% at +2R; trail remaining size on a closed 4h close below MA14.

### B — Trend pullback
All conditions: BULL; low <= MA28*1.01 and close > MA28; volume < VolMA10; close > MA7 OR a confirmed bullish candle pattern. Entry on confirmation close. Stop: signal low - 0.5*ATR. Primary objective: prior swing high; thereafter trail by MA14.

### C — Capitulation accumulation
Requires CAPITULATION plus a reversal confirmation: lower wick >= 2*body OR a bullish reversal after a configured consecutive-red-candle count. Planned tranches are 30% / 30% / 40%: first near low + 0.5*ATR; second after close above MA7; final after close above MA28. Hard invalidation: `SL_final = Low_capitulation - 1.5*ATR`. The total risk budget is `Risk_USD = 0.01*Equity`. For tranche weights (0.30, 0.30, 0.40) and entry prices P_i, allocate `R_i = weight_i*Risk_USD` and `q_i = R_i / max(P_i-SL_final, 0.25*ATR)`. If `P_i <= SL_final`, tranche quantity is zero. Enforce total notional <= configured max_position_notional. The resulting aggregate stop loss must not exceed Risk_USD.

## Long exits

- Momentum exhaustion: after gain >= 25%, a new high with volume below VolMA5; reduce 50–70% (configured fraction).
- Trailing: close below MA14 (aggressive) or MA28 (volatility mode).
- Structural break: close below MA28 and a confirmed lower high; close remaining position.
- Hard stop: trigger from executable price/stop monitoring, not only candle close. Backtest fill convention: intrabar stop/target collisions use SL_FIRST. If a candle touches both SL and TP, record the stop fill plus adverse slippage. Trailing and moving-average exits are evaluated only at candle close. Gap-through stop behavior must fill at the worse of the stop price or candle open, with adverse slippage, in the candle simulator.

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

## Confirmed pivot and structural-break rules

- Pivot High at candle i is confirmed only when its high is strictly greater than the highs of the two candles before and two candles after it. Pivot Low is the symmetric strict minimum.
- A pivot becomes available to the strategy only at the close of candle i+2. It must never be backdated into a signal decision before confirmation.
- `is_lower_high` is true only when the two most recent confirmed Pivot Highs within the preceding 30 completed candles satisfy `PH_curr < PH_prev`, and at least one confirmed Pivot Low occurred between PH_prev and PH_curr.
- Structural BOS requires all of: close < MA28, a confirmed lower high, and current low < the lowest low of the preceding 10 completed candles (excluding current candle).

## Deterministic DCA tranche execution

The 30/30/40 weights apply to one shared risk budget, not to three independent risk allocations. Tranches execute only at their specified confirmation events. Each tranche uses its actual modeled fill price P_i. A tranche with P_i <= SL_final is skipped. The maximum position notional is enforced after quantity calculation by scaling all tranche quantities proportionally; this can only reduce risk.

## Intrabar and exit precedence

For each candle, evaluate hard stop before take-profit. If both are touched, SL wins. Moving-average/trailing exits use the completed close and are processed only after intrabar protective stop/target checks. The simulator must document gap-through fills and charge fees/slippage on both entry and exit. This priority is part of the strategy version and may not vary silently.

## Remaining research choices (must be configured before claiming validated performance)

- Exact bullish/bearish candle-pattern definitions and consecutive-red count for capitulation confirmation.
- Whether MA14 or MA28 trailing is selected by a fixed strategy mode or an explicitly defined volatility threshold.
- Exact ordering when multiple close-based partial-exit conditions occur on the same candle.
- Venue-specific fee schedules and realistic slippage calibration.

Until those choices are configured, backtest results are exploratory and must not be used to claim strategy performance.


## Related architecture decision

The deterministic semantics in this document are recorded in [ADR 0003: Deterministic BTCUSDT 4H strategy semantics](../adr/0003-strategy-ambiguities.md). That ADR is a research specification and does not authorize live execution.
