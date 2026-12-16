from datetime import UTC, datetime

from crypto_signals.core.decision import safe_direction
from crypto_signals.core.enums import MarketType, SignalDirection
from crypto_signals.core.models import MarketSnapshot


def test_incomplete_snapshot_fails_closed() -> None:
    snapshot = MarketSnapshot(
        exchange="binance", symbol="BTC/USDT", market_type=MarketType.SPOT,
        timeframe="5m", observed_at=datetime.now(UTC), is_complete=False,
        source_reference="fixture:1",
    )
    assert safe_direction(snapshot, SignalDirection.BUY) is SignalDirection.INCONCLUSIVE


def test_complete_snapshot_preserves_proposal() -> None:
    snapshot = MarketSnapshot(
        exchange="binance", symbol="BTC/USDT", market_type=MarketType.SPOT,
        timeframe="5m", observed_at=datetime.now(UTC), is_complete=True,
        source_reference="fixture:2",
    )
    assert safe_direction(snapshot, SignalDirection.BUY) is SignalDirection.BUY
