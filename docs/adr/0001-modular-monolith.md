# ADR 0001: Start with a modular monolith

- Status: Accepted
- Date: 2026-12-17

## Context
The product needs bounded domains, but microservices would add operational complexity before scale and ownership boundaries are known.

## Decision
Use one deployable Python backend with explicit package boundaries and contracts. Keep UI and Telegram clients separate. Extract services only when measured needs justify it.

## Consequences
Simpler local development and end-to-end testing. Modules must not reach into each other's internals; public interfaces and domain events remain explicit.
