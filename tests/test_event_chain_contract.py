import json
from copy import deepcopy

import pytest

from crypto_signals.integrity.event_chain import (
    GENESIS_HASH,
    EventChainVerificationError,
    IdempotencyConflict,
    IdempotencyResult,
    classify_idempotency,
    compute_event_hash,
    compute_record_hash,
    verify_event_chain,
    verify_record_hash,
)


def jcs_ascii_test_canonicalizer(value: dict) -> bytes:
    """Test-only canonicalizer for ASCII-key/integer-only test vectors."""
    def validate(item):
        if isinstance(item, dict):
            assert all(isinstance(key, str) and key.isascii() for key in item)
            for nested in item.values():
                validate(nested)
        elif isinstance(item, list):
            for nested in item:
                validate(nested)
        elif isinstance(item, str):
            assert item.isascii()
        elif isinstance(item, int) and not isinstance(item, bool):
            assert abs(item) <= (2**53 - 1)
        elif item is None or isinstance(item, bool):
            return
        else:
            raise AssertionError(f"unsupported test-vector type: {type(item).__name__}")

    validate(value)
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def make_chain() -> list[dict]:
    events = [
        {
            "event_id": "event-1",
            "signal_id": "signal-a",
            "event_type": "SIGNAL_CREATED",
            "idempotency_key": "sha256:" + "1" * 64,
            "canonicalization": "RFC8785-JCS-v1",
            "sequence": 1,
            "payload": {"record_hash": "a" * 64},
            "prev_event_hash": GENESIS_HASH,
        },
        {
            "event_id": "event-2",
            "signal_id": "signal-b",
            "event_type": "RISK_DECIDED",
            "idempotency_key": "sha256:" + "2" * 64,
            "canonicalization": "RFC8785-JCS-v1",
            "sequence": 2,
            "payload": {"decision": "HOLD"},
            "prev_event_hash": "",
        },
    ]
    events[0]["event_hash"] = compute_event_hash(events[0], jcs_ascii_test_canonicalizer)
    events[1]["prev_event_hash"] = events[0]["event_hash"]
    events[1]["event_hash"] = compute_event_hash(events[1], jcs_ascii_test_canonicalizer)
    return events


def test_valid_global_chain_crosses_signal_ids_and_event_types() -> None:
    assert verify_event_chain(make_chain(), jcs_ascii_test_canonicalizer) == 2


def test_payload_tampering_is_detected_without_rehashing() -> None:
    events = make_chain()
    events[0]["payload"]["record_hash"] = "b" * 64
    with pytest.raises(EventChainVerificationError, match="event_hash mismatch"):
        verify_event_chain(events, jcs_ascii_test_canonicalizer)


def test_previous_hash_chain_break_is_detected() -> None:
    events = make_chain()
    events[1]["prev_event_hash"] = "f" * 64
    with pytest.raises(EventChainVerificationError, match="prev_event_hash"):
        verify_event_chain(events, jcs_ascii_test_canonicalizer)


@pytest.mark.parametrize("mutation", ["duplicate_event_id", "duplicate_idempotency_key"])
def test_replayed_event_is_rejected(mutation: str) -> None:
    events = make_chain()
    replay = deepcopy(events[1])
    replay["sequence"] = 3
    replay["prev_event_hash"] = events[1]["event_hash"]
    if mutation == "duplicate_event_id":
        replay["event_id"] = events[1]["event_id"]
    else:
        replay["idempotency_key"] = events[1]["idempotency_key"]
    replay["event_hash"] = compute_event_hash(replay, jcs_ascii_test_canonicalizer)
    with pytest.raises(EventChainVerificationError, match="replay"):
        verify_event_chain([*events, replay], jcs_ascii_test_canonicalizer)


def test_identical_idempotency_retry_is_a_noop_reference() -> None:
    key = "sha256:" + "1" * 64
    existing = {key: b'{"amount":"1.0000000000"}'}
    result = classify_idempotency(
        existing, key, b'{"amount":"1.0000000000"}'
    )
    assert result is IdempotencyResult.REPLAY


def test_idempotency_key_reuse_with_changed_payload_is_conflict() -> None:
    key = "sha256:" + "1" * 64
    existing = {key: b'{"amount":"1.0000000000"}'}
    with pytest.raises(IdempotencyConflict):
        classify_idempotency(existing, key, b'{"amount":"2.0000000000"}')


def test_new_idempotency_key_is_new() -> None:
    result = classify_idempotency(
        {}, "sha256:" + "3" * 64, b'{"decision":"HOLD"}'
    )
    assert result is IdempotencyResult.NEW


def test_sequence_gap_and_reordering_are_rejected() -> None:
    events = make_chain()
    with pytest.raises(EventChainVerificationError, match="sequence"):
        verify_event_chain([events[1], events[0]], jcs_ascii_test_canonicalizer)
    broken = make_chain()
    broken[1]["sequence"] = 4
    with pytest.raises(EventChainVerificationError, match="sequence"):
        verify_event_chain(broken, jcs_ascii_test_canonicalizer)


def test_checkpoint_detects_truncated_chain() -> None:
    events = make_chain()
    with pytest.raises(EventChainVerificationError, match="checkpoint sequence"):
        verify_event_chain(
            events[:1],
            jcs_ascii_test_canonicalizer,
            expected_sequence=2,
            expected_tail_hash=events[1]["event_hash"],
        )


def test_checkpoint_binds_verified_tail_hash() -> None:
    events = make_chain()
    with pytest.raises(EventChainVerificationError, match="checkpoint tail hash"):
        verify_event_chain(
            events,
            jcs_ascii_test_canonicalizer,
            expected_sequence=2,
            expected_tail_hash="f" * 64,
        )


def test_signal_dna_record_hash_detects_tampering_and_excludes_signature() -> None:
    record = {
        "signal_id": "signal-1",
        "decision": {"result": "HOLD"},
        "immutability": {},
    }
    record_hash = compute_record_hash(record, jcs_ascii_test_canonicalizer)
    record["immutability"] = {
        "record_hash": record_hash,
        "signature": "detached-signature",
        "signature_algorithm": "Ed25519",
        "key_id": "public-key",
        "key_version": "1",
    }
    assert verify_record_hash(record, jcs_ascii_test_canonicalizer) is True

    record["immutability"]["signature"] = "rotated-signature-metadata"
    assert verify_record_hash(record, jcs_ascii_test_canonicalizer) is True

    record["decision"]["result"] = "APPROVE"
    with pytest.raises(ValueError, match="record_hash mismatch"):
        verify_record_hash(record, jcs_ascii_test_canonicalizer)


def test_unsupported_canonicalization_version_fails_closed() -> None:
    events = make_chain()
    events[0]["canonicalization"] = "unknown-v2"
    with pytest.raises(EventChainVerificationError, match="unsupported canonicalization"):
        verify_event_chain(events, jcs_ascii_test_canonicalizer)
