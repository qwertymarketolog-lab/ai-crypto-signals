import json
import re
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "docs" / "specs" / "signal_dna_v1.md"


def load_signal_dna_schema() -> dict:
    markdown = SPEC_PATH.read_text(encoding="utf-8")
    match = re.search(r"```json\s*(\{.*?\})\s*```", markdown, re.DOTALL)
    assert match is not None, "Signal DNA JSON Schema code block is missing"
    return json.loads(match.group(1))


def test_embedded_signal_dna_schema_is_valid_and_fail_closed() -> None:
    schema = load_signal_dna_schema()
    Draft202012Validator.check_schema(schema)
    assert schema["additionalProperties"] is False
    properties = schema["properties"]
    forbidden = {"outcome", "exit_price", "pnl", "fees", "slippage", "actual_price"}
    assert forbidden.isdisjoint(properties)


def test_signal_dna_requires_integrity_and_gate_provenance() -> None:
    required = set(load_signal_dna_schema()["required"])
    assert {
        "data_fingerprint", "integrity_report_id", "gate_report_id",
        "idempotency_key", "record_visibility",
    }.issubset(required)


def test_signal_dna_semantic_enums_remain_fail_closed() -> None:
    properties = load_signal_dna_schema()["properties"]
    assert properties["side"]["enum"] == ["LONG", "SHORT"]
    assert properties["risk_decision"]["properties"]["decision"]["enum"] == [
        "APPROVE", "REJECT", "HOLD",
    ]


def test_public_signature_metadata_is_conditionally_required() -> None:
    schema = load_signal_dna_schema()
    Draft202012Validator.check_schema(schema)
    conditional = schema["allOf"][0]["then"]
    required = set(conditional["properties"]["immutability"]["required"])
    assert {"record_hash", "signature", "signature_algorithm", "key_id", "key_version"} <= required
    assert "anchor_ref" in conditional["required"]
    assert schema["properties"]["record_visibility"]["enum"] == ["INTERNAL", "PUBLIC"]


def test_internal_signature_metadata_remains_optional() -> None:
    schema = load_signal_dna_schema()
    assert set(schema["properties"]["immutability"]["required"]) == {"record_hash"}


def test_canonical_json_is_unambiguously_rfc8785_jcs() -> None:
    spec = SPEC_PATH.read_text(encoding="utf-8")
    assert "canonical_json is an exact alias" in spec
    assert "RFC8785-JCS-v1" in spec
    assert "json.dumps(sort_keys=True)" in spec
