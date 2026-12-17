"""Strict loader for versioned strategy configuration files."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from types import MappingProxyType
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SUPPORTED_SCHEMA_VERSION = "1.0"

_TOP_LEVEL_KEYS = {
    "schema_version", "strategy_id", "strategy_version", "symbol", "market_type",
    "timeframe", "enabled", "allow_short", "use_only_closed_candles", "indicators",
    "regime", "signals", "risk", "filters", "execution", "structure", "backtest",
}
_NESTED_KEYS = {
    "indicators": {
        "ma_fast", "ma_slow", "ma_trend", "volume_ma_fast", "volume_ma", "atr_period",
        "atr_method", "breakout_lookback", "structure_lookback", "capitulation_lookback",
    },
    "regime": {
        "capitulation_drawdown_pct", "capitulation_volume_multiple",
        "capitulation_lower_wick_range_pct", "ma28_slope_lookback",
        "ma28_slope_thresh_pct", "capitulation_drawdown_lookback",
    },
    "signals": {
        "breakout_volume_multiple", "short_breakdown_volume_multiple",
        "panic_volume_multiple", "pullback_tolerance_pct", "long_partial_take_profit_r",
        "momentum_exhaustion_gain_pct", "momentum_exhaustion_volume_ma",
        "momentum_exhaustion_reduce_fraction",
    },
    "risk": {
        "risk_per_trade_pct", "spot_max_exposure_pct", "futures_max_leverage",
        "max_drawdown_stop_pct", "stop_cooldown_candles",
        "round_trip_cost_assumption_pct", "structural_stop_atr_cap", "max_stop_pct",
        "min_stop_atr", "max_position_notional", "dca_weights",
    },
    "filters": {"min_atr_close_pct_for_breakout", "min_candles_between_trades"},
    "execution": {
        "paper_trading_only", "live_trading_enabled", "exchange_order_placement_enabled",
    },
    "structure": {"pivot_left", "pivot_right", "lower_high_lookback", "bos_lookback"},
    "backtest": {"intrabar_priority", "slippage_bps"},
}


@dataclass(frozen=True, slots=True)
class StrategyConfig:
    """Validated strategy config with recursively immutable nested sections."""

    schema_version: str
    strategy_id: str
    strategy_version: str
    symbol: str
    market_type: str
    timeframe: str
    enabled: bool
    allow_short: bool
    use_only_closed_candles: bool
    indicators: Mapping[str, Any]
    regime: Mapping[str, Any]
    signals: Mapping[str, Any]
    risk: Mapping[str, Any]
    filters: Mapping[str, Any]
    execution: Mapping[str, Any]
    structure: Mapping[str, Any]
    backtest: Mapping[str, Any]

    def __post_init__(self) -> None:
        for name in _NESTED_KEYS:
            object.__setattr__(self, name, deep_freeze(getattr(self, name)))

    def to_dict(self) -> dict[str, Any]:
        """Return a detached JSON-serializable copy of the validated config."""
        return {
            "schema_version": self.schema_version,
            "strategy_id": self.strategy_id,
            "strategy_version": self.strategy_version,
            "symbol": self.symbol,
            "market_type": self.market_type,
            "timeframe": self.timeframe,
            "enabled": self.enabled,
            "allow_short": self.allow_short,
            "use_only_closed_candles": self.use_only_closed_candles,
            **{name: deep_thaw(getattr(self, name)) for name in _NESTED_KEYS},
        }


def deep_freeze(value: Any) -> Any:
    """Recursively freeze JSON-like mappings and sequences."""
    if isinstance(value, Mapping):
        return MappingProxyType({key: deep_freeze(item) for key, item in value.items()})
    if isinstance(value, (list, tuple)):
        return tuple(deep_freeze(item) for item in value)
    return value


def deep_thaw(value: Any) -> Any:
    """Return detached mutable JSON-like containers for serialization."""
    if isinstance(value, Mapping):
        return {key: deep_thaw(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [deep_thaw(item) for item in value]
    return value


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _validate_section(name: str, value: Any) -> dict[str, Any]:
    _require(isinstance(value, dict), f"{name} must be an object")
    allowed = _NESTED_KEYS[name]
    unknown = set(value) - allowed
    missing = allowed - set(value)
    _require(not unknown, f"{name} contains unknown keys: {sorted(unknown)}")
    _require(not missing, f"{name} is missing required keys: {sorted(missing)}")
    return value


def validate_strategy_config(data: Any) -> StrategyConfig:
    """Validate all required keys and safety-relevant value constraints."""
    _require(isinstance(data, dict), "strategy config must be a JSON object")
    unknown = set(data) - _TOP_LEVEL_KEYS
    missing = _TOP_LEVEL_KEYS - set(data)
    _require(not unknown, f"strategy config contains unknown keys: {sorted(unknown)}")
    _require(not missing, f"strategy config is missing required keys: {sorted(missing)}")

    _require(data["schema_version"] == SUPPORTED_SCHEMA_VERSION,
             f"unsupported schema_version: {data['schema_version']!r}")
    for key in ("strategy_id", "strategy_version", "symbol", "timeframe"):
        _require(isinstance(data[key], str) and bool(data[key].strip()), f"{key} must be non-empty")
    _require(isinstance(data["market_type"], str) and data["market_type"] in {"spot", "futures"},
             "market_type must be spot or futures")
    for key in ("enabled", "allow_short", "use_only_closed_candles"):
        _require(type(data[key]) is bool, f"{key} must be a boolean")

    sections = {name: _validate_section(name, data[name]) for name in _NESTED_KEYS}
    indicators, regime = sections["indicators"], sections["regime"]
    signals, risk = sections["signals"], sections["risk"]
    filters, execution = sections["filters"], sections["execution"]
    backtest = sections["backtest"]

    for section_name in (
        "indicators", "regime", "signals", "risk", "filters", "structure", "backtest"
    ):
        for key, value in sections[section_name].items():
            if key in {"atr_method", "intrabar_priority", "dca_weights"}:
                continue
            if key == "max_position_notional" and value is None:
                continue
            _require(_is_number(value), f"{section_name}.{key} must be a finite number")
    integer_fields = {
        "indicators": {
            "ma_fast", "ma_slow", "ma_trend", "volume_ma_fast", "volume_ma",
            "atr_period", "breakout_lookback", "structure_lookback", "capitulation_lookback",
        },
        "regime": {"ma28_slope_lookback", "capitulation_drawdown_lookback"},
        "signals": {"momentum_exhaustion_volume_ma"},
        "risk": {"stop_cooldown_candles"},
        "filters": {"min_candles_between_trades"},
        "structure": {"pivot_left", "pivot_right", "lower_high_lookback", "bos_lookback"},
    }
    for section_name, keys in integer_fields.items():
        for key in keys:
            value = sections[section_name][key]
            minimum = 0 if key in {"stop_cooldown_candles", "min_candles_between_trades"} else 1
            _require(type(value) is int and value >= minimum,
                     f"{section_name}.{key} must be an integer >= {minimum}")

    for key in ("paper_trading_only", "live_trading_enabled", "exchange_order_placement_enabled"):
        _require(type(execution[key]) is bool, f"execution.{key} must be a boolean")

    _require(indicators["atr_method"] == "wilder", "indicators.atr_method must be wilder")
    _require(execution["paper_trading_only"] is True, "paper_trading_only must remain true")
    for key in ("live_trading_enabled", "exchange_order_placement_enabled"):
        _require(execution[key] is False, f"execution.{key} must remain false")
    _require(data["enabled"] is False, "enabled must remain false in this milestone")
    _require(data["allow_short"] is False, "allow_short must remain false in this milestone")
    _require(data["use_only_closed_candles"] is True, "use_only_closed_candles must remain true")
    _require(
        backtest["intrabar_priority"] == "SL_FIRST",
        "backtest.intrabar_priority must be SL_FIRST",
    )

    for key in (
        "capitulation_drawdown_pct", "capitulation_volume_multiple", "ma28_slope_thresh_pct"
    ):
        _require(regime[key] > 0, f"regime.{key} must be positive")
    _require(0 <= regime["capitulation_lower_wick_range_pct"] <= 100,
             "regime.capitulation_lower_wick_range_pct must be between 0 and 100")
    for key in (
        "breakout_volume_multiple", "short_breakdown_volume_multiple", "panic_volume_multiple",
        "long_partial_take_profit_r", "momentum_exhaustion_gain_pct",
    ):
        _require(signals[key] > 0, f"signals.{key} must be positive")
    _require(signals["pullback_tolerance_pct"] >= 0,
             "signals.pullback_tolerance_pct must be non-negative")
    _require(0 < signals["momentum_exhaustion_reduce_fraction"] <= 1,
             "signals.momentum_exhaustion_reduce_fraction must be in (0, 1]")
    _require(risk["risk_per_trade_pct"] > 0, "risk.risk_per_trade_pct must be positive")
    _require(risk["spot_max_exposure_pct"] > 0, "risk.spot_max_exposure_pct must be positive")
    _require(risk["futures_max_leverage"] >= 1, "risk.futures_max_leverage must be at least 1")
    _require(0 < risk["max_stop_pct"], "risk.max_stop_pct must be positive")
    _require(risk["min_stop_atr"] >= 0, "risk.min_stop_atr must be non-negative")
    _require(risk["structural_stop_atr_cap"] > 0, "risk.structural_stop_atr_cap must be positive")
    _require(0 < risk["max_drawdown_stop_pct"] <= 100,
             "risk.max_drawdown_stop_pct must be in (0, 100]")
    _require(risk["stop_cooldown_candles"] >= 0, "risk.stop_cooldown_candles must be non-negative")
    _require(risk["round_trip_cost_assumption_pct"] >= 0,
             "risk.round_trip_cost_assumption_pct must be non-negative")
    if risk["max_position_notional"] is not None:
        _require(_is_number(risk["max_position_notional"]) and risk["max_position_notional"] > 0,
                 "risk.max_position_notional must be null or positive")
    weights = risk["dca_weights"]
    _require(isinstance(weights, list) and len(weights) == 3,
             "risk.dca_weights must contain exactly three weights")
    _require(all(_is_number(weight) and weight > 0 for weight in weights),
             "risk.dca_weights must contain positive finite numbers")
    _require(math.isclose(sum(weights), 1.0, rel_tol=0.0, abs_tol=1e-9),
             "risk.dca_weights must sum to 1.0")
    _require(filters["min_atr_close_pct_for_breakout"] >= 0,
             "filters.min_atr_close_pct_for_breakout must be non-negative")
    _require(backtest["slippage_bps"] >= 0, "backtest.slippage_bps must be non-negative")

    return StrategyConfig(
        schema_version=data["schema_version"],
        strategy_id=data["strategy_id"],
        strategy_version=data["strategy_version"],
        symbol=data["symbol"],
        market_type=data["market_type"],
        timeframe=data["timeframe"],
        enabled=data["enabled"],
        allow_short=data["allow_short"],
        use_only_closed_candles=data["use_only_closed_candles"],
        **sections,
    )


def load_strategy_config(path: str | Path) -> StrategyConfig:
    """Read and validate a JSON strategy config."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"cannot read strategy config at {path}: {exc}") from exc
    return validate_strategy_config(data)
