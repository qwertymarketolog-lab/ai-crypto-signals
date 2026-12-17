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
    schema = load_signal_dna_schema()
    required = set(schema["required"])

    assert {
        "data_fingerprint",
        "integrity_report_id",
        "gate_report_id",
        "idempotency_key",
    }.issubset(required)


def test_signal_dna_semantic_enums_remain_fail_closed() -> None:
    schema = load_signal_dna_schema()
    properties = schema["properties"]

    assert properties["side"]["enum"] == ["LONG", "SHORT"]
    assert properties["risk_decision"]["properties"]["decision"]["enum"] == [
        "APPROVE",
        "REJECT",
        "HOLD",
    ]


def test_signal_dna_public_signature_metadata_is_explicit() -> None:
    schema = load_signal_dna_schema()
    immutability = schema["properties"]["immutability"]["properties"]

    assert immutability["signature_algorithm"]["const"] == "Ed25519"
    assert "key_id" in immutability
    assert "key_version" in immutability
