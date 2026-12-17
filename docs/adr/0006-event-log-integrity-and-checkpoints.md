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

Signed bytes, domain separation, key lifecycle, key custody, public-key distribution, and independent verification are fixed in the Public signing and checkpoint policy section below.

### Checkpoints

A checkpoint commits to chain tail and contains checkpoint schema/version, sequence, tail event hash, creation time, hash/canonicalization versions, signer key ID/version, and Ed25519 signature.

The v1 public cadence and checkpoint format are fixed in the Public signing and checkpoint policy section below. External anchoring is not an MVP runtime dependency.

### Verification utility

A future verifier validates schema, sequence continuity, unique IDs, idempotency, previous-hash links, recomputed hashes, signatures, checkpoint signatures, and checkpoint-to-chain consistency. It fails closed, identifies the first invalid record, and never repairs evidence automatically.

### Trust limitations

- A hash chain without a trusted external checkpoint cannot prevent full-chain rewrite and rehash.
- A signature proves control of a key, not operator identity unless independently established.
- A signature does not prove trusted time.
- A valid chain does not prove every real-world event was recorded.
- A checkpoint protects only its committed prefix and only if its published copy is outside the attacker's rewrite control.

## Consequences

Event order and append concurrency are correctness requirements; idempotency is enforced at append; hash consistency and authorship are separate properties; external notarization/blockchain is not required for MVP. Read-only hash-chain and idempotency primitives are implemented; persistent append, full independent verification, checkpoint-signature verification, and signing remain unimplemented.

## Out of scope

Blockchain anchoring or paid timestamping as an MVP dependency, distributed multi-writer consensus, custody-grade key management, and live exchange execution.


## Public signing and checkpoint policy (v1)

### Signing boundary and key lifecycle

Ed25519 proves control of the private key corresponding to a published public key. It does not prove market-data truth, log completeness, operator identity without independent identity binding, or trusted time.

- Internal MVP records are marked INTERNAL. Signing may remain disabled until the Ed25519 dependency and key custody are explicitly approved. Unsigned internal records are not publicly authenticated.
- A public Signal DNA record is valid only when record_visibility=PUBLIC and the record contains a detached Ed25519 signature, key ID/version, and anchor_ref. Its signed bytes are the UTF-8 bytes ACS:SIGNAL-DNA:v1, then byte 0x00, then the 32 raw bytes represented by record_hash.
- A checkpoint signature covers the UTF-8 bytes ACS:EVENT-CHECKPOINT:v1, then byte 0x00, then the RFC 8785 JCS bytes of the checkpoint object excluding only its signature field.
- Use a distinct signing key per environment and purpose. Private keys must remain in an offline or hardware-backed signing boundary. CI jobs, application runtime, and ordinary repository secrets must not receive exportable private-key material.
- Publish a versioned append-only public-key manifest. Each entry includes stable key_id, monotonically increasing key_version, algorithm, public key, purpose, and declared validity/revocation metadata.
- Rotation publishes the new public key and a transition signed by both old and new keys before the new key signs public records. A compromised key is revoked by a separately published revocation statement; historical records are never rewritten. If compromise timing is uncertain, signatures after the last independently trusted checkpoint are untrusted.
- Key validity and revocation timestamps are operator assertions unless independently timestamped; they are not proof of trusted time.

### Checkpoint contents, cadence, and publication

A checkpoint contains checkpoint schema/version, checkpoint ID, sequence, tail event hash, previous checkpoint hash (null only for the first checkpoint), UTC creation time, hash and canonicalization versions, signer key ID/version, signature algorithm, and detached signature.

Public checkpoint cadence is once per UTC day, plus an immediate checkpoint before publishing any public verified-track-record report. If no new events exist, no empty checkpoint is emitted. Cadence is versioned and changes apply prospectively.

Publish checkpoints and the public-key manifest to a public append-only location outside the signing service and outside the primary application's write credentials. The concrete host/storage product remains a deployment decision. Until a separately controlled publication target and key custody are approved, no public verified-track-record claim is allowed. A GitHub repository under the same administrative control alone is not an independent trust anchor. External timestamping or WORM storage may strengthen evidence but is not an MVP runtime dependency.

### Independent verification procedure

An independent verifier MUST:

1. Obtain the public-key manifest and checkpoint from the published read-only location; validate the key-transition chain against a separately pinned trust root.
2. Validate checkpoint schema, domain-separated Ed25519 signature, signer key purpose/version, and previous-checkpoint link.
3. Read the event stream through the checkpoint sequence in physical append order; verify sequence continuity, unique event IDs, unique idempotency keys, previous-hash links, and recomputed event hashes using the exact versioned RFC 8785 JCS bytes.
4. Confirm the computed event hash at the checkpoint sequence equals tail_event_hash.
5. Recompute each public Signal DNA record_hash, validate its detached signature and key status, and confirm its SIGNAL_CREATED event includes that record hash within the checkpointed prefix.
6. Confirm anchor_ref resolves to that checkpoint or a later valid checkpoint that still covers the record.
7. Report the verified prefix, checkpoint identity, signer key version, and limitations. Never infer trusted wall-clock time from created_at; only a separately verifiable timestamp receipt can support a time claim.

The verifier fails closed, identifies the first invalid record, and never repairs evidence automatically.
