"""Deterministic OHLCV validation primitives."""

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class OHLCVCandle:
    timestamp_ms: int
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal


def validate_ohlcv(candle: OHLCVCandle) -> tuple[str, ...]:
    """Return validation errors; an empty tuple means structurally valid OHLCV."""
    errors: list[str] = []
    if candle.timestamp_ms < 0:
        errors.append("timestamp_ms must be non-negative")
    if min(candle.open, candle.high, candle.low, candle.close) <= 0:
        errors.append("OHLC prices must be positive")
    if candle.volume < 0:
        errors.append("volume must be non-negative")
    if candle.high < max(candle.open, candle.close, candle.low):
        errors.append("high must be >= open, close, and low")
    if candle.low > min(candle.open, candle.close, candle.high):
        errors.append("low must be <= open, close, and high")
    return tuple(errors)
