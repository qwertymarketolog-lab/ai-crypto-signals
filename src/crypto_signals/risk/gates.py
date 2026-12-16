"""Conservative preconditions for candidate signals."""

from dataclasses import dataclass

from crypto_signals.core.enums import SignalDirection
from crypto_signals.core.models import MarketSnapshot


@dataclass(frozen=True, slots=True)
class RiskDecision:
    allowed: bool
    reason: str


def evaluate_candidate(
    snapshot: MarketSnapshot,
    direction: SignalDirection,
    *,
    live_trading_enabled: bool = False,
) -> RiskDecision:
    if not snapshot.is_complete:
        return RiskDecision(False, "market data is incomplete")
    if direction in (SignalDirection.HOLD, SignalDirection.INCONCLUSIVE):
        return RiskDecision(False, "decision is not actionable")
    if live_trading_enabled:
        return RiskDecision(False, "live execution is not implemented in this milestone")
    return RiskDecision(False, "paper-trading workflow is not implemented yet")
