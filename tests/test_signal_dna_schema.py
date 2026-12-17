import json
import re
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "docs" / "specs" / "signal_dna_v1.md"


def load_signal_dna_schema() -> dict:
    markdown = SPEC_PATH.read_text(encoding="utf-8")
    match = re.search(r"```json\s*(\{.*?\})\s*```", markdown, re.DOTALL)
    assert match is not None, "Signal DNA JSON Schema code block is missing"
    return json.loads(match.group(1))


def valid_signal_dna(record_visibility: str) -> dict:
    decimal = "1.0000000000"
    return {
        "dna_version": "1.0",
        "signal_id": "00000000-0000-4000-8000-000000000001",
        "strategy_id": "btc-sma-volume-atr",
        "strategy_version": "0.1.0",
        "config_hash": "sha256:" + "a" * 64,
        "data_fingerprint": "sha256:" + "b" * 64,
        "integrity_report_id": "00000000-0000-4000-8000-000000000002",
        "gate_report_id": "00000000-0000-4000-8000-000000000003",
        "idempotency_key": "sha256:" + "c" * 64,
        "commit_sha": "d" * 40,
        "created_at": "2026-12-17T00:00:00Z",
        "candle_close_time": "2026-12-16T20:00:00Z",
        "symbol": "BTCUSDT",
        "timeframe": "4h",
        "record_visibility": record_visibility,
        "side": "LONG",
        "regime": "BULL",
        "signal_type": "BREAKOUT",
        "evidence": {
            "close": decimal,
            "ma7": decimal,
            "ma14": decimal,
            "ma28": decimal,
            "ma28_slope_pct": decimal,
            "atr": decimal,
            "vol": decimal,
            "vol_ma10": decimal,
            "pivot_highs": [],
            "pivot_lows": [],
            "is_lower_high": False,
            "data_ready": True,
        },
        "risk_proposal": {
            "entry_price": decimal,
            "stop_loss": decimal,
            "take_profit": None,
            "risk_pct": decimal,
        },
        "risk_decision": {
            "decision": "HOLD",
            "reasons": ["test"],
            "decided_at": "2026-12-17T00:00:00Z",
            "policy_version": "1",
        },
        "planned_execution": {"mode": "BACKTEST", "planned_price": decimal},
        "immutability": {"record_hash": "e" * 64},
    }


def test_embedded_signal_dna_schema_is_valid_and_fail_closed() -> None:
    schema = load_signal_dna_schema()
    Draft202012Validator.check_schema(schema)
    assert schema["additionalProperties"] is False
    forbidden = {"outcome", "exit_price", "pnl", "fees", "slippage", "actual_price"}
    assert forbidden.isdisjoint(schema["properties"])


def test_signal_dna_requires_integrity_and_gate_provenance() -> None:
    required = set(load_signal_dna_schema()["required"])
    assert {
        "data_fingerprint",
        "integrity_report_id",
        "gate_report_id",
        "idempotency_key",
        "record_visibility",
    }.issubset(required)


def test_signal_dna_semantic_enums_remain_fail_closed() -> None:
    properties = load_signal_dna_schema()["properties"]
    assert properties["side"]["enum"] == ["LONG", "SHORT"]
    assert properties["risk_decision"]["properties"]["decision"]["enum"] == [
        "APPROVE",
        "REJECT",
        "HOLD",
    ]


def test_public_signature_metadata_is_conditionally_required() -> None:
    schema = load_signal_dna_schema()
    Draft202012Validator.check_schema(schema)
    conditional = schema["allOf"][0]["then"]
    required = set(conditional["properties"]["immutability"]["required"])
    assert {
        "record_hash",
        "signature",
        "signature_algorithm",
        "key_id",
        "key_version",
    } <= required
    assert "anchor_ref" in conditional["required"]
    assert schema["properties"]["record_visibility"]["enum"] == ["INTERNAL", "PUBLIC"]


def test_internal_signature_metadata_remains_optional() -> None:
    schema = load_signal_dna_schema()
    assert set(schema["properties"]["immutability"]["required"]) == {"record_hash"}


def test_schema_accepts_internal_record_without_signature() -> None:
    schema = load_signal_dna_schema()
    Draft202012Validator(schema).validate(valid_signal_dna("INTERNAL"))


def test_schema_rejects_public_record_without_signature_and_anchor() -> None:
    schema = load_signal_dna_schema()
    with pytest.raises(ValidationError):
        Draft202012Validator(schema).validate(valid_signal_dna("PUBLIC"))


def test_schema_accepts_public_record_with_signature_and_anchor() -> None:
    schema = load_signal_dna_schema()
    record = valid_signal_dna("PUBLIC")
    record["anchor_ref"] = "checkpoint://public/000001"
    record["immutability"].update(
        {
            "signature": "c2lnbmF0dXJl",
            "signature_algorithm": "Ed25519",
            "key_id": "acs-public",
            "key_version": "1",
        }
    )
    Draft202012Validator(schema).validate(record)


def test_canonical_json_is_unambiguously_rfc8785_jcs() -> None:
    spec = SPEC_PATH.read_text(encoding="utf-8")
    assert "is an exact alias for the UTF-8 byte sequence" in spec
    assert "RFC8785-JCS-v1" in spec
    assert "json.dumps(sort_keys=True)" in spec
