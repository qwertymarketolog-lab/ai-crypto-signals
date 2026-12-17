import copy
import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from crypto_signals.config.loader import (
    SUPPORTED_SCHEMA_VERSION,
    load_strategy_config,
    validate_strategy_config,
)

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "strategies" / "btcusdt_4h.json"
SCHEMA_PATH = ROOT / "config" / "schemas" / "strategy_config.schema.json"


def config_data() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def test_valid_strategy_config_loads_as_typed_object() -> None:
    config = load_strategy_config(CONFIG_PATH)
    assert config.schema_version == SUPPORTED_SCHEMA_VERSION
    assert config.strategy_version == "0.1.0"
    assert config.allow_short is False
    assert config.enabled is False


def test_missing_required_field_is_rejected() -> None:
    data = config_data()
    del data["strategy_id"]
    with pytest.raises(ValueError, match="missing required keys"):
        validate_strategy_config(data)


@pytest.mark.parametrize("unknown_key", ["allow_shorts", "max_stop_dist_pct"])
def test_legacy_or_duplicate_names_are_rejected(unknown_key: str) -> None:
    data = config_data()
    if unknown_key == "allow_shorts":
        data[unknown_key] = False
    else:
        data["risk"][unknown_key] = 3.0
    with pytest.raises(ValueError, match="unknown keys"):
        validate_strategy_config(data)


def test_unknown_top_level_field_is_rejected() -> None:
    data = config_data()
    data["unexpected"] = True
    with pytest.raises(ValueError, match="unknown keys"):
        validate_strategy_config(data)


def test_safety_flags_remain_disabled() -> None:
    config = load_strategy_config(CONFIG_PATH)
    assert config.enabled is False
    assert config.allow_short is False
    assert config.execution["live_trading_enabled"] is False
    assert config.execution["exchange_order_placement_enabled"] is False


def test_dca_weights_are_validated_with_float_tolerance() -> None:
    data = config_data()
    data["risk"]["dca_weights"] = [0.3, 0.3, 0.4000000001]
    validate_strategy_config(data)


@pytest.mark.parametrize(
    "weights",
    [[0.3, 0.3], [0.3, 0.3, 0.3], [0.3, 0.3, -0.1]],
)
def test_invalid_dca_weights_are_rejected(weights: list[float]) -> None:
    data = config_data()
    data["risk"]["dca_weights"] = weights
    with pytest.raises(ValueError, match="dca_weights"):
        validate_strategy_config(data)


def test_stop_distance_and_minimum_atr_constraints() -> None:
    data = config_data()
    data["risk"]["max_stop_pct"] = 0
    with pytest.raises(ValueError, match="max_stop_pct"):
        validate_strategy_config(data)
    data = config_data()
    data["risk"]["min_stop_atr"] = -0.01
    with pytest.raises(ValueError, match="min_stop_atr"):
        validate_strategy_config(data)


def test_schema_is_valid_and_config_conforms() -> None:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(schema)
    assert schema["additionalProperties"] is False
    assert "schema_version" in schema["required"]
    assert schema["properties"]["risk"]["additionalProperties"] is False
    Draft202012Validator(schema).validate(config_data())


def test_unsupported_schema_version_is_rejected() -> None:
    data = config_data()
    data["schema_version"] = "2.0"
    with pytest.raises(ValueError, match="unsupported schema_version"):
        validate_strategy_config(data)


def test_config_loader_does_not_mutate_input() -> None:
    data = config_data()
    original = copy.deepcopy(data)
    validate_strategy_config(data)
    assert data == original


def test_strategy_config_is_deeply_immutable() -> None:
    config = validate_strategy_config(config_data())

    with pytest.raises(TypeError):
        config.risk["max_stop_pct"] = 2.0

    with pytest.raises(TypeError):
        config.risk["nested"] = {}

    with pytest.raises(TypeError):
        config.risk["dca_weights"][0] = 0.99

    with pytest.raises(AttributeError):
        config.risk["dca_weights"].append(0.99)


def test_strategy_config_to_dict_is_detached_and_json_serializable() -> None:
    config = validate_strategy_config(config_data())
    serialized = json.dumps(config.to_dict(), sort_keys=True)
    restored = json.loads(serialized)

    assert restored == config_data()
    restored["risk"]["dca_weights"][0] = 0.99
    assert config.risk["dca_weights"][0] != 0.99


def test_strategy_config_freeze_does_not_mutate_input() -> None:
    data = config_data()
    original = copy.deepcopy(data)
    config = validate_strategy_config(data)

    assert data == original
    with pytest.raises(TypeError):
        config.execution["live_trading_enabled"] = True

def test_strategy_config_is_detached_from_source_after_construction() -> None:
    data = config_data()
    config = validate_strategy_config(data)

    data["risk"]["max_stop_pct"] = 99.0
    data["risk"]["dca_weights"][0] = 0.99
    data["execution"]["paper_trading_only"] = False

    assert config.risk["max_stop_pct"] != 99.0
    assert config.risk["dca_weights"][0] != 0.99
    assert config.execution["paper_trading_only"] is True
