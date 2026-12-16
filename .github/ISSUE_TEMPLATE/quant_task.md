---
name: Quant / AI Engineer Task
about: Task for strategy implementation, testing, or research
title: "[TASK] "
labels: ["quant", "ai-engineer"]
---

## Context

## Requirements (Definition of Done)
- [ ] Tests added and passing
- [ ] No look-ahead bias
- [ ] Configuration is versioned and reproducible

## Safety constraints
- [ ] enabled=false by default
- [ ] allow_short=false by default
- [ ] live_trading=false and exchange_order_placement_enabled=false
- [ ] Closed 4H candles only
- [ ] Risk per trade <= 1%; drawdown kill-switch at 10%

## Artifacts
- Code in `src/`
- Tests in `tests/`
- Report / ADR in `docs/` or `reports/`
