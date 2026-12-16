# Signal lifecycle

A signal is an analytical record, not an order.

Planned states:
1. OBSERVED — market snapshot received.
2. VALIDATED — source data passed quality checks.
3. ANALYZED — quantitative/model evidence generated.
4. PROPOSED — deterministic policy produced a candidate.
5. RISK_CHECKED — configured risk rules evaluated.
6. PUBLISHED — signal made available to consumers.
7. EXPIRED, INVALIDATED, or SUPERSEDED — terminal analytical outcomes.

Every transition appends an event; historical decisions are not rewritten. Corrections create a new version or superseding signal with explicit links. Order and fill lifecycles are separate. Never infer execution from a published signal.
