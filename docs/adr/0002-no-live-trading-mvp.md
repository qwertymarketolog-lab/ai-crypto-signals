# ADR 0002: Exclude live trading from the MVP

- Status: Accepted
- Date: 2026-12-17

## Context
Market-data quality, model validity, backtest methodology, and paper execution must be demonstrated before real funds are exposed.

## Decision
The initial product supports analytics, backtesting, and paper trading only. No exchange order-placement implementation is included. Any future execution work requires separate reviewed approval.

## Consequences
The evidence chain can be validated without custody or order-placement risk. Paper trading must never masquerade as real execution.
