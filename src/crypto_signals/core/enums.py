"""Shared domain enumerations."""

from enum import StrEnum


class MarketType(StrEnum):
    SPOT = "spot"
    FUTURES = "futures"


class SignalDirection(StrEnum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"
    INCONCLUSIVE = "inconclusive"


class SignalStatus(StrEnum):
    PROPOSED = "proposed"
    PUBLISHED = "published"
    EXPIRED = "expired"
    INVALIDATED = "invalidated"
    SUPERSEDED = "superseded"
