from datetime import UTC, datetime

from crypto_signals.core.enums import MarketType, SignalDirection
from crypto_signals.core.models import MarketSnapshot
from crypto_signals.risk.gates import evaluate_candidate


def make_snapshot(complete: bool = True) -> MarketSnapshot:
    return MarketSnapshot(
        exchange="bybit", symbol="ETH/USDT", market_type=MarketType.FUTURES,
        timeframe="15m", observed_at=datetime.now(UTC), is_complete=complete,
        source_reference="fixture:risk",
    )


def test_candidate_is_not_authorized_for_execution() -> None:
    result = evaluate_candidate(make_snapshot(), SignalDirection.BUY)
    assert result.allowed is False
    assert "not implemented" in result.reason


def test_incomplete_data_is_rejected_first() -> None:
    result = evaluate_candidate(make_snapshot(False), SignalDirection.BUY)
    assert result.allowed is False
    assert result.reason == "market data is incomplete"


def test_non_actionable_direction_is_rejected() -> None:
    result = evaluate_candidate(make_snapshot(), SignalDirection.HOLD)
    assert result.allowed is False
    assert result.reason == "decision is not actionable"
