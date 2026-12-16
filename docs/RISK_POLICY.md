# Risk policy

## Default posture
Fail closed. Missing or contradictory data, configuration, or risk state produces HOLD/INCONCLUSIVE and blocks actionable intent.

## Required future controls
- Maximum risk per position and aggregate exposure.
- Maximum leverage and market-specific limits.
- Daily loss and peak-to-trough drawdown thresholds.
- Liquidity, spread, volatility, and stale-data guards.
- Position sizing from explicit equity and invalidation distance.
- Fee, slippage, funding, and liquidation assumptions for Futures.
- Cooldowns, duplicate-intent prevention, and idempotency.
- Independent kill switch and immutable risk-event log.

No numeric risk limit is silently assumed in this foundation. Production limits must be explicitly configured, validated, and versioned. Risk approval is not an exchange acknowledgement; acknowledgement is not a fill. Live execution remains disabled.
