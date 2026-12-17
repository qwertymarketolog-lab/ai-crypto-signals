# ADR 0006: Event Log Integrity and Checkpoints

- Status: Proposed — pending independent review
- Date: 2026-12-17
- Scope: internal research/paper event provenance; no external anchoring service required for MVP

## Context

A hash chain detects changes relative to a trusted prior hash, but an operator able to rewrite the entire log can recompute all hashes. Hashes alone do not establish authorship, trusted time, completeness, or external immutability.

## Decision

The Event Log is a logically append-only, globally ordered event stream. Every event has a unique event ID, idempotency key, sequence number, previous event hash, event hash, canonicalization version, and event payload.

### Ordering and concurrency

MVP uses one serialized writer or storage transaction with equivalent compare-and-append semantics. For each append:

1. Begin an atomic transaction/lock.
2. Check event ID and idempotency key uniqueness.
3. Read current tail sequence and hash.
4. Assign next sequence and prev_event_hash.
5. Compute canonical event hash and signature per active key policy.
6. Persist complete event and advance tail atomically.
7. Commit before acknowledging success.

Concurrent writes serialize. A stale expected tail fails with conflict and must retry from the new tail; it cannot create two successors. Duplicate idempotency key with identical canonical payload is an idempotent no-op/reference; reuse with different payload is a conflict. Partial records halt verification/append pending explicit recovery.

### Hash chain

One global chain covers all signal IDs and event types. First event references GENESIS_HASH; each later event references the previous committed event hash. Hash computation uses the versioned canonical event payload and exact previous hash as defined in Signal DNA v1.

A hash chain provides tamper evidence only when compared with a trusted checkpoint. It does not prevent full-chain rewrite and rehash by an operator with write access.

### Signatures

Ed25519 verifies that the holder of the corresponding private key signed the defined canonical digest. It does not prove market-data truth, log completeness, or trusted time.

The contract defines signed bytes and domain separation, algorithm, key ID/version, public-key distribution, verification, key rotation/revocation, private-key custody/recovery, and compromised-key behavior. Internal MVP signing requires explicit dependency and key-management approval. Public records must be signed and verifiable; unsigned internal records are not publicly authenticated.

### Checkpoints

A checkpoint commits to chain tail and contains checkpoint schema/version, sequence, tail event hash, creation time, hash/canonicalization versions, signer key ID/version, and Ed25519 signature.

Daily signed checkpoints or a Merkle root are design candidates; cadence and format are configurable/versioned. External anchoring is an interface for a later phase. Signed Git tags, public append-only repositories, and timestamping services are options, not approved MVP dependencies.

### Verification utility

A future verifier validates schema, sequence continuity, unique IDs, idempotency, previous-hash links, recomputed hashes, signatures, checkpoint signatures, and checkpoint-to-chain consistency. It fails closed, identifies the first invalid record, and never repairs evidence automatically.

### Trust limitations

- A hash chain without a trusted external checkpoint cannot prevent full-chain rewrite and rehash.
- A signature proves control of a key, not operator identity unless independently established.
- A signature does not prove trusted time.
- A valid chain does not prove every real-world event was recorded.
- A checkpoint protects only its committed prefix and only if its published copy is outside the attacker's rewrite control.

## Consequences

Event order and append concurrency are correctness requirements; idempotency is enforced at append; hash consistency and authorship are separate properties; external notarization/blockchain is not required for MVP. Verification and signing remain specified until implemented and independently tested.

## Out of scope

Blockchain anchoring or paid timestamping as an MVP dependency, distributed multi-writer consensus, custody-grade key management, and live exchange execution.
