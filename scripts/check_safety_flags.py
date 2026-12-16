"""Fail-closed safety check for current and legacy strategy config shapes."""

import json
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "strategies" / "btcusdt_4h.json"


def main() -> int:
    try:
        config: dict[str, Any] = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"SAFETY CHECK FAIL: cannot read strategy config: {exc}", file=sys.stderr)
        return 1

    violations: list[str] = []
    if config.get("enabled") is not False:
        violations.append("enabled must be false")

    if "schema_version" in config:
        if "allow_shorts" in config:
            violations.append("legacy allow_shorts key is forbidden")
        if config.get("allow_short") is not False:
            violations.append("allow_short must be false")
    elif config.get("allow_shorts") is not False:
        violations.append("legacy allow_shorts must be false until schema migration")

    execution = config.get("execution")
    if not isinstance(execution, dict):
        violations.append("execution must be an object")
    else:
        if execution.get("paper_trading_only") is not True:
            violations.append("paper_trading_only must be true")
        for key in ("live_trading_enabled", "exchange_order_placement_enabled"):
            if execution.get(key) is not False:
                violations.append(f"{key} must be false")

    if violations:
        print("SAFETY CHECK FAIL: " + "; ".join(violations), file=sys.stderr)
        return 1
    print("SAFETY CHECK PASS: disabled strategy, shorts disabled, paper-only, no live orders")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
