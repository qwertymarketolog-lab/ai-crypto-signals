"""Read-only verification primitives for the versioned Event Log contract.

The caller must inject an RFC 8785 JCS canonicalizer. This module deliberately
does not substitute Python's JSON encoder for JCS and does not implement storage,
signing, or append concurrency.
"""

from __future__ import annotations

import hashlib
import re
from collections.abc import Callable, Iterable, Mapping
from enum import StrEnum
from typing import Any

GENESIS_HASH = "0" * 64
SUPPORTED_CANONICALIZATION = "RFC8785-JCS-v1"
_HASH_RE = re.compile(r"^[0-9a-f]{64}$")
_IDEMPOTENCY_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
Canonicalizer = Callable[[Mapping[str, Any]], bytes]


class EventChainVerificationError(ValueError):
    """Raised when an event stream violates its integrity contract."""

    def __init__(self, index: int, reason: str) -> None:
        self.index = index
        self.reason = reason
        super().__init__(f"event[{index}]: {reason}")


class IdempotencyConflict(ValueError):
    """Raised when an idempotency key is reused for different canonical input."""


class IdempotencyResult(StrEnum):
    NEW = "NEW"
    REPLAY = "REPLAY"



def compute_record_hash(record: Mapping[str, Any], canonicalize: Canonicalizer) -> str:
    """Hash Signal DNA while excluding its detached signature envelope."""
    if not isinstance(record.get("immutability"), Mapping):
        raise ValueError("immutability must be an object")
    unsigned_record = dict(record)
    unsigned_record.pop("immutability")
    canonical_bytes = canonicalize(unsigned_record)
    if not isinstance(canonical_bytes, bytes):
        raise TypeError("canonicalizer must return bytes")
    return hashlib.sha256(canonical_bytes).hexdigest()


def verify_record_hash(record: Mapping[str, Any], canonicalize: Canonicalizer) -> bool:
    """Return True only when the stored DNA record_hash matches its canonical content."""
    immutability = record.get("immutability")
    if not isinstance(immutability, Mapping):
        raise ValueError("immutability must be an object")
    stored_hash = immutability.get("record_hash")
    if not isinstance(stored_hash, str) or not _HASH_RE.fullmatch(stored_hash):
        raise ValueError("record_hash must be 64 lowercase hexadecimal characters")
    if compute_record_hash(record, canonicalize) != stored_hash:
        raise ValueError("record_hash mismatch (tampering)")
    return True


def compute_event_hash(event: Mapping[str, Any], canonicalize: Canonicalizer) -> str:
    """Compute v1 event hash using JCS bytes and the previous hash's ASCII hex."""
    previous_hash = event.get("prev_event_hash")
    if not isinstance(previous_hash, str) or not _HASH_RE.fullmatch(previous_hash):
        raise ValueError("prev_event_hash must be 64 lowercase hexadecimal characters")
    unhashed = dict(event)
    unhashed.pop("event_hash", None)
    unhashed.pop("prev_event_hash", None)
    canonical_bytes = canonicalize(unhashed)
    if not isinstance(canonical_bytes, bytes):
        raise TypeError("canonicalizer must return bytes")
    return hashlib.sha256(canonical_bytes + previous_hash.encode("ascii")).hexdigest()


def verify_event_chain(
    events: Iterable[Mapping[str, Any]],
    canonicalize: Canonicalizer,
    *,
    expected_sequence: int | None = None,
    expected_tail_hash: str | None = None,
) -> int:
    """Verify a chain prefix from genesis and optionally bind it to a checkpoint."""
    previous_hash = GENESIS_HASH
    seen_event_ids: set[str] = set()
    seen_idempotency_keys: set[str] = set()
    next_sequence = 1
    count = 0

    for index, event in enumerate(events):
        for field in (
            "event_id",
            "idempotency_key",
            "event_hash",
            "prev_event_hash",
            "canonicalization",
        ):
            if not isinstance(event.get(field), str) or not event[field]:
                raise EventChainVerificationError(index, f"missing or invalid {field}")
        if not _IDEMPOTENCY_RE.fullmatch(event["idempotency_key"]):
            raise EventChainVerificationError(index, "idempotency_key must be a SHA-256 key")
        if event["canonicalization"] != SUPPORTED_CANONICALIZATION:
            raise EventChainVerificationError(index, "unsupported canonicalization version")
        if event["event_id"] in seen_event_ids:
            raise EventChainVerificationError(index, "duplicate event_id (replay)")
        if event["idempotency_key"] in seen_idempotency_keys:
            raise EventChainVerificationError(index, "duplicate idempotency_key (replay)")
        if type(event.get("sequence")) is not int or event["sequence"] != next_sequence:
            raise EventChainVerificationError(index, "sequence is not contiguous")
        if event["prev_event_hash"] != previous_hash:
            raise EventChainVerificationError(index, "prev_event_hash does not match chain tail")
        if not _HASH_RE.fullmatch(event["event_hash"]):
            raise EventChainVerificationError(index, "event_hash must be lowercase SHA-256 hex")
        try:
            computed = compute_event_hash(event, canonicalize)
        except (TypeError, ValueError) as exc:
            raise EventChainVerificationError(index, str(exc)) from exc
        if computed != event["event_hash"]:
            raise EventChainVerificationError(index, "event_hash mismatch (tampering)")
        seen_event_ids.add(event["event_id"])
        seen_idempotency_keys.add(event["idempotency_key"])
        previous_hash = computed
        next_sequence += 1
        count += 1

    if expected_sequence is not None:
        if type(expected_sequence) is not int or expected_sequence < 0:
            raise ValueError("expected_sequence must be a non-negative integer")
        if count != expected_sequence:
            raise EventChainVerificationError(
                count, "checkpoint sequence does not match event count"
            )
    if expected_tail_hash is not None:
        if not isinstance(expected_tail_hash, str) or not _HASH_RE.fullmatch(expected_tail_hash):
            raise ValueError("expected_tail_hash must be 64 lowercase hexadecimal characters")
        if previous_hash != expected_tail_hash:
            raise EventChainVerificationError(count, "checkpoint tail hash does not match chain")

    return count


def classify_idempotency(
    existing_payloads: Mapping[str, bytes], key: str, canonical_payload: bytes
) -> IdempotencyResult:
    """Return REPLAY for byte-identical retry; reject key reuse with changed payload."""
    if not isinstance(key, str) or not _IDEMPOTENCY_RE.fullmatch(key):
        raise ValueError("idempotency key must be sha256 plus 64 lowercase hexadecimal characters")
    if not isinstance(canonical_payload, bytes):
        raise TypeError("canonical_payload must be bytes")
    existing = existing_payloads.get(key)
    if existing is None:
        return IdempotencyResult.NEW
    if existing != canonical_payload:
        raise IdempotencyConflict("idempotency key reused with different canonical payload")
    return IdempotencyResult.REPLAY
