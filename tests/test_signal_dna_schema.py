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
