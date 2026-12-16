"""Fail-closed decision policy helpers."""

from crypto_signals.core.enums import SignalDirection
from crypto_signals.core.models import MarketSnapshot


def safe_direction(snapshot: MarketSnapshot, proposed: SignalDirection) -> SignalDirection:
    """Downgrade proposals when source data is incomplete."""
    if not snapshot.is_complete:
        return SignalDirection.INCONCLUSIVE
    return proposed
