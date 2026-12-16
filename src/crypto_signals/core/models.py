"""Immutable domain records for the first project milestone."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from crypto_signals.core.enums import MarketType, SignalDirection


@dataclass(frozen=True, slots=True)
class MarketSnapshot:
    exchange: str
    symbol: str
    market_type: MarketType
    timeframe: str
    observed_at: datetime
    is_complete: bool
    source_reference: str

    def __post_init__(self) -> None:
        if not self.exchange.strip() or not self.symbol.strip():
            raise ValueError("exchange and symbol are required")
        if self.observed_at.tzinfo is None or self.observed_at.utcoffset() is None:
            raise ValueError("observed_at must be timezone-aware")
        if not self.timeframe.strip() or not self.source_reference.strip():
            raise ValueError("timeframe and source_reference are required")


@dataclass(frozen=True, slots=True)
class Signal:
    signal_id: UUID
    exchange: str
    symbol: str
    market_type: MarketType
    direction: SignalDirection
    timeframe: str
    created_at: datetime
    rationale: tuple[str, ...]
    strategy_version: str
    source_reference: str
    entry: Decimal | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None

    def __post_init__(self) -> None:
        if self.created_at.tzinfo is None or self.created_at.utcoffset() is None:
            raise ValueError("created_at must be timezone-aware")
        if not all((self.exchange.strip(), self.symbol.strip(), self.timeframe.strip())):
            raise ValueError("exchange, symbol and timeframe are required")
        if not self.strategy_version.strip() or not self.source_reference.strip():
            raise ValueError("strategy_version and source_reference are required")
        if self.direction in (SignalDirection.HOLD, SignalDirection.INCONCLUSIVE):
            if any(value is not None for value in (self.entry, self.stop_loss, self.take_profit)):
                raise ValueError("non-actionable signals cannot carry trade levels")
