"""Fail-closed check for strategy configuration safety flags."""

from pathlib import Path
import sys

from crypto_signals.config.loader import load_strategy_config


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "strategies" / "btcusdt_4h.json"


def main() -> int:
    try:
        config = load_strategy_config(CONFIG_PATH)
    except ValueError as exc:
        print(f"SAFETY CHECK FAILED: {exc}", file=sys.stderr)
        return 1

    violations = []
    if config.enabled:
        violations.append("enabled must be false")
    if config.allow_short:
        violations.append("allow_short must be false")
    if config.execution["live_trading_enabled"]:
        violations.append("live_trading_enabled must be false")
    if config.execution["exchange_order_placement_enabled"]:
        violations.append("exchange_order_placement_enabled must be false")
    if not config.execution["paper_trading_only"]:
        violations.append("paper_trading_only must be true")

    if violations:
        print("SAFETY CHECK FAILED: " + "; ".join(violations), file=sys.stderr)
        return 1
    print("SAFETY CHECK PASS: strategy disabled; shorts and live order placement disabled")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
