# Competitive Intelligence Follow-up

- Status: Desk research; not a verified feature audit
- Updated: 2026-12-17
- Scope: Cryptohopper (CH), Bitsgap (BG), Coinrule (CR), Freqtrade (FT)
- Evidence rule: `?` means not confirmed from the sources reviewed; it does not mean the capability is absent.

## Executive conclusion

These products already cover substantial portions of the trading-tool workflow: automation, strategy configuration, backtesting, paper/dry-run modes, integrations, APIs, notifications, and/or open-source extensibility. Freqtrade is the strongest technical reference in this comparison for research tooling and user-controlled strategy code.

AI Crypto Signals should not compete on number of bots, exchanges, integrations, or signals. Its intended differentiation is the integrated evidence workflow:
1. a fail-closed Backtest Integrity Gate;
2. a technically independent Risk Engine using trusted portfolio state;
3. reproducible, immutable Signal DNA and lifecycle events;
4. a public, complete and verifiable record, including REJECT/HOLD decisions.

This combination is a product hypothesis. It is not evidence that competitors lack individual components or that customers will pay for the combined workflow.

## Evidence and confidence legend

- **Confirmed** — supported by the reviewed source material described in the second-pass research notes.
- **Partial** — a capability exists, but scope/limits or exact behavior remain unclear.
- **? Unconfirmed** — evidence was not directly checked or is insufficient. Do not interpret as unsupported.
- No `✖`/“not supported” conclusion is made in this follow-up unless a primary source explicitly documents the limitation.

The second-pass research relied partly on third-party reviews, competitor material, mirrors, and search snippets. Cryptohopper and Coinrule official documentation were not directly opened during that pass. Prices, plan limits, and feature availability must therefore be rechecked on current official pages before being used in product or commercial decisions.

## Capability matrix

| Capability | Cryptohopper | Bitsgap | Coinrule | Freqtrade |
|---|---|---|---|---|
| Backtest | Confirmed | Partial; plan-dependent history reported | Partial; plan/run limits reported | Confirmed |
| Backtest arbitrary custom logic | Partial; designer constraints need verification | ? Configuration-based bot scope reported; not a proven universal limitation | Partial; rule-builder scope | Confirmed; Python strategy code |
| Intrabar candle movement model | ? | ? | ? | Confirmed OHLC-based model; detail timeframe available |
| Look-ahead analysis | ? | ? | ? | Confirmed |
| Recursive-indicator analysis | ? | ? | ? | Confirmed |
| Parameter optimization | Partial | ? | Partial | Confirmed; Hyperopt |
| Walk-forward / OOS built in | ? | ? | ? | Partial; FreqAI workflows are not equivalent to a universal turnkey walk-forward gate |
| Paper / dry-run | Confirmed | Confirmed | Confirmed | Confirmed |
| Stop / take-profit / trailing | Confirmed | Confirmed | Confirmed | Confirmed |
| Portfolio drawdown protection | ? | ? | ? | Confirmed; MaxDrawdown protection |
| Cooldown / loss-streak protections | ? | ? | ? | Confirmed; protections include cooldown and StoplossGuard |
| Independent strategy-external risk veto | ? | ? | ? | Partial; protections exist in strategy/plugin workflow, but independence from strategy code is not established |
| Trade history | Partial | ? | ? | Confirmed |
| Strategy/config versioning | ? | ? | ? | Partial; exact artifact/version persistence workflow not confirmed |
| Public verifiable strategy track | Partial; marketplace/reviews are not equivalent to an immutable audited track | ? | ? | ? |
| Strategy/signal marketplace | Confirmed | ? | Partial | ? |
| TradingView / webhook input | ? | ? | Confirmed on a reported paid tier; official tier details need verification | ? |
| Public API | Partial; SDK alpha reported | ? | Partial; Pro tier reported | Confirmed; REST API |
| Telegram / notifications | ? | ? | Confirmed | Confirmed |
| AI / ML | Partial | Partial | Partial | Confirmed; FreqAI |
| AI explanation of individual decisions | ? | ? | ? | ? |
| No-code strategy UX | Confirmed | Confirmed | Confirmed | ?; strategy development is code-oriented, but no claim is made about every available interface |
| Futures / shorts | ? | Confirmed | Confirmed | Confirmed |
| API keys without withdrawal permission | ? | Confirmed | Partial | ? |
| Funding / liquidation intelligence | ? | ? | ? | ? |
| Explicit market-regime admission gate | ? | ? | ? | ? |

This matrix is a research snapshot, not a procurement checklist. Plan names, feature tiers, limits, and API terms change. A question mark must remain until the exact behavior is tested or confirmed in current first-party documentation.

## Freqtrade: technical reference, not an empty competitor

The reviewed Freqtrade documentation describes several capabilities directly relevant to our design:

- **Look-ahead analysis:** a dedicated command investigates whether strategy logic uses information unavailable at decision time. Full-dataframe backtesting can expose future data to careless strategy code.
- **Recursive analysis:** a separate command checks whether indicator values vary with the available startup history, which can make full-history backtests differ from dry/live behavior.
- **Intrabar model:** standard candle backtesting uses OHLC assumptions; a detail timeframe can improve intrabar simulation. OHLC alone cannot establish the true path/order of all intrabar events.
- **Protections:** documented protections include cooldown, StoplossGuard, and MaxDrawdown. The reviewed material describes these as beta. Their presence is valuable, but does not establish a separate service boundary independent of strategy configuration/code.
- **Hyperopt:** repeated parameter search is available. The project documentation warns about overfitting risks; optimization is not proof of out-of-sample robustness.
- **FreqAI:** offers ML-oriented feature and model workflows. It does not replace the need for independent validation of leakage, execution assumptions, calibration, and generalization.
- **Interfaces:** Python strategy development, Telegram, REST API, and UI capabilities are documented. This makes Freqtrade a strong tool for technically capable systematic traders.

Therefore, look-ahead analysis, recursive checks, cooldown protections, drawdown protections, parameter optimization, and APIs are not unique features for AI Crypto Signals to claim.

## Competitor notes and caveats

### Cryptohopper

The second-pass notes report Strategy Designer, backtesting, paper trading, strategy/template and signal marketplaces, and an SDK with an alpha API covering multiple domains. Reported Explorer/Adventurer prices were USD 29/69 per month. Prices and SDK status were not verified against current official plan/API pages in that pass. The marketplace's existence does not establish a complete, independently audited public track record for every strategy.

### Bitsgap

The notes report demo trading with virtual funds for GRID/DCA/COMBO bots, plan-dependent backtest history (reported as 30/30/180/365 days), and API keys configured without withdrawal permission. The notes also report limitations for TradingView/webhook-style external signal inputs and a LOOP bot stop-loss caveat, but these require direct testing/current primary-source confirmation before being treated as product-wide limitations. The absence of a SOC 2 or third-party audit link in a review is not proof that no assurance exists.

### Coinrule

The notes report cloud rule automation, paper trading, TradingView signals on a paid tier, backtesting quotas on lower tiers, and API access on a higher tier. Conflicting plan/price information was observed, including a competitor-authored review. Do not use the quoted USD 29.99 / 59.99 prices or run limits as current facts until checked on Coinrule's official pricing and documentation pages.

### Freqtrade

Freqtrade is free/open-source and code-oriented. Its backtesting, analysis commands, protections, optimization, dry-run, REST, Telegram, and FreqAI make it a deep technical comparator. Its capabilities are not a reason to clone its architecture wholesale; use the documented engineering ideas as references and respect its license if any code is ever reused.

## What may remain underserved — hypotheses, not competitor gaps

1. Traders may lack one consistent decision-time passport connecting signal evidence, strategy/config version, risk decision, and outcome.
2. Users may struggle to compare the credibility of backtests across tools and assumptions.
3. A paper/dry-run result may be mistaken for proof of executable live fills.
4. Default fee assumptions may not match a user's venue, tier, or actual execution.
5. Risk protections may not be operationally independent from the strategy being evaluated.
6. Users may need help distinguishing normal drawdown from strategy degradation.
7. Marketplace ratings may not be enough to establish reproducible strategy performance.
8. Regime information may not be consistently connected to trade admission and subsequent attribution.
9. Decision-level AI explanations and their evidence provenance remain unconfirmed in this review.
10. Public strategy records may not provide a tamper-evident, complete event history.

These are problem hypotheses to validate with users and direct competitor testing. They are not statements that every competitor lacks the capability.

## Intended differentiation

| Product capability | Why it matters | What must be demonstrated |
|---|---|---|
| Signal DNA | Makes the decision reconstructable | Immutable schema, strategy/config/commit provenance, evidence, linked lifecycle events |
| Independent Risk Engine | Allows a separate control to veto proposals | Strategy cannot provide authoritative portfolio state or override limits; decisions are journaled |
| Backtest Integrity Gate | Makes methodological failures visible | Deterministic checks, critical fail-closed admission, reproducible evidence and explicit assumptions |
| Strategy Health | Detects divergence from tested behavior | Comparable baseline and observed data, drift thresholds, useful alerts, low false-positive burden |
| Public append-only track | Makes performance claims inspectable | Complete event history, verifiable hashes, visible rejected/held decisions, reproducible projections |

No single row should be marketed as unique without a current, documented competitor comparison. The defensible positioning is the integrated and externally inspectable workflow.

## Product and engineering implications

- Keep BTCUSDT 4H as the only initial strategy scope until quality is demonstrated.
- Do not build grid/DCA execution, exchange order placement, a no-code editor, or a marketplace in this milestone.
- Do not add ML/LLM trade generation before the deterministic backtest and paper evidence is trustworthy.
- Publish APPROVE, REJECT, and HOLD records consistently; never publish only wins.
- Treat Signal DNA as an open schema proposal. It becomes a standard only if other systems adopt it.
- Validate Strategy Health demand with a manual report/pilot for systematic traders before building a dashboard.
- Compare actual user workflows and willingness to pay; competitor feature inventories alone do not prove demand.

## Sources reviewed or referenced in the second-pass notes

These are starting points for a primary-source verification pass; third-party reviews and mirrors are not authoritative evidence of current capabilities or prices.

- Freqtrade repository: https://github.com/freqtrade/freqtrade
- Freqtrade documentation: https://www.freqtrade.io/en/stable/
- Cryptohopper: https://www.cryptohopper.com/
- Cryptohopper SDK repositories: https://github.com/cryptohopper
- Bitsgap: https://bitsgap.com/
- Coinrule: https://coinrule.com/
- Third-party review material cited in the second-pass notes: QuickNode, StartupStash, CoinBureau, GoodFirms, and Bitsgap's Coinrule review. Treat these as secondary sources and verify material claims with the relevant vendor.

## Next evidence pass

Before using this document to make commercial claims:
1. Open each vendor's current official pricing and feature documentation.
2. Capture exact plan, date checked, source URL, and relevant quote/behavior for each tier-specific claim.
3. Test important behaviors directly where documentation is ambiguous (fill assumptions, custom logic limits, risk boundaries, exports, API scopes).
4. Keep unsupported cells as `?`; do not infer absence from a failed search.
5. Record source conflicts rather than choosing the more favorable price or feature claim.
