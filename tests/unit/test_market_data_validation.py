from decimal import Decimal

from crypto_signals.market_data.validation import OHLCVCandle, validate_ohlcv


def test_valid_ohlcv_has_no_errors() -> None:
    candle = OHLCVCandle(1, Decimal("100"), Decimal("110"), Decimal("90"),
                         Decimal("105"), Decimal("12"))
    assert validate_ohlcv(candle) == ()


def test_invalid_high_is_reported() -> None:
    candle = OHLCVCandle(1, Decimal("100"), Decimal("99"), Decimal("90"),
                         Decimal("105"), Decimal("12"))
    assert "high must be >= open, close, and low" in validate_ohlcv(candle)


def test_negative_volume_is_rejected() -> None:
    candle = OHLCVCandle(1, Decimal("100"), Decimal("110"), Decimal("90"),
                         Decimal("105"), Decimal("-1"))
    assert "volume must be non-negative" in validate_ohlcv(candle)
