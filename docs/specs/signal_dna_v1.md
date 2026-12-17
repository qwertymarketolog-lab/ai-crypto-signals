# Signal DNA v1 — Immutable Decision Record and Event Log

- Status: Specification
- Schema version: `1.0`
- Scope: research and paper-trading records; no live execution
- Canonical encoding: RFC 8785 JSON Canonicalization Scheme (JCS); financial decimals are normalized strings as specified below

## 1. Domain model

Signal DNA and the Event Log are separate immutable entities.

- **Signal DNA** is created once for a decision, after its risk decision is known. It records the decision-time facts and planned intent. It is never updated.
- **Event Log** is a single global append-only stream. It records lifecycle changes, risk decisions, simulated order activity, fills, position changes, exits, and corrections.
- **Outcome is not stored in Signal DNA.** Current lifecycle state and final outcome are derived by projecting the ordered events for a `signal_id`.
- A correction never edits the original DNA or event. It creates a new record/event with an explicit `supersedes_id` reference.

The initial implementation may use JSONL or SQLite WAL for operational persistence. Storage technology must preserve the same append-only and hash-chain semantics.

## 2. Signal DNA v1 fields

Top-level fields:
- `dna_version`: fixed string `1.0`.
- `signal_id`: UUID.
- `strategy_id`, `strategy_version`.
- `config_hash`: `sha256:` plus 64 lowercase hex characters.
- `data_fingerprint`: mandatory `sha256:` dataset fingerprint.
- `integrity_report_id`: mandatory UUID for the Data Integrity report matching the fingerprint.
- `gate_report_id`: mandatory UUID for BACKTEST and PAPER records.
- `idempotency_key`: mandatory SHA-256 key derived from canonical decision identity.
- `commit_sha`: full Git commit SHA.
- `created_at`: UTC RFC 3339 timestamp.
- `candle_close_time`: UTC RFC 3339 timestamp of the completed source candle.
- `symbol`, `timeframe`, `side`, `regime`, `signal_type`.
- `evidence`: exact decision-time indicator and structural evidence.
- `risk_proposal`: planned entry, stop, optional target, and proposed risk.
- `risk_decision`: immutable APPROVE/REJECT/HOLD verdict and reason codes.
- `planned_execution`: mode and planned price only; no actual fill fields.
- `supersedes_id`: optional prior signal UUID when this record corrects/replaces an earlier signal.
- `record_visibility`: mandatory `INTERNAL` or `PUBLIC`; omission is invalid.
- `anchor_ref`: optional for `INTERNAL`; mandatory for `PUBLIC` and must resolve to a signed checkpoint covering the record's `SIGNAL_CREATED` event.
- `immutability.record_hash`: hash of the canonical DNA record with the entire top-level `immutability` object excluded from the hash input. This keeps the record hash independent of its detached signature and signature metadata.

No `outcome`, `exit_price`, `pnl`, `fees`, `slippage`, `actual_price`, or mutable lifecycle status belongs in Signal DNA v1.

### JSON Schema

The following is the normative JSON Schema for the immutable DNA envelope. Decimal market values are strings (not binary floating-point JSON numbers) to preserve canonical representation.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://ai-crypto-signals.invalid/schemas/signal-dna-v1.schema.json",
  "title": "Signal DNA v1",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "dna_version",
    "signal_id",
    "strategy_id",
    "strategy_version",
    "config_hash",
    "data_fingerprint",
    "integrity_report_id",
    "gate_report_id",
    "idempotency_key",
    "commit_sha",
    "created_at",
    "candle_close_time",
    "symbol",
    "timeframe",
    "record_visibility",
    "side",
    "regime",
    "signal_type",
    "evidence",
    "risk_proposal",
    "risk_decision",
    "planned_execution",
    "immutability"
  ],
  "properties": {
    "dna_version": {
      "const": "1.0"
    },
    "signal_id": {
      "type": "string",
      "format": "uuid"
    },
    "strategy_id": {
      "type": "string",
      "minLength": 1
    },
    "strategy_version": {
      "type": "string",
      "minLength": 1
    },
    "config_hash": {
      "type": "string",
      "pattern": "^sha256:[0-9a-f]{64}$"
    },
    "commit_sha": {
      "type": "string",
      "pattern": "^[0-9a-f]{40}$"
    },
    "created_at": {
      "type": "string",
      "format": "date-time"
    },
    "candle_close_time": {
      "type": "string",
      "format": "date-time"
    },
    "symbol": {
      "type": "string",
      "pattern": "^[A-Z0-9]+$"
    },
    "timeframe": {
      "type": "string",
      "minLength": 1
    },
    "side": {
      "enum": [
        "LONG",
        "SHORT"
      ]
    },
    "regime": {
      "enum": [
        "BULL",
        "BEAR",
        "CAPITULATION",
        "NEUTRAL"
      ]
    },
    "signal_type": {
      "type": "string",
      "minLength": 1
    },
    "supersedes_id": {
      "type": "string",
      "format": "uuid"
    },
    "anchor_ref": {
      "type": "string",
      "minLength": 1
    },
    "data_fingerprint": {
      "type": "string",
      "pattern": "^sha256:[0-9a-f]{64}$"
    },
    "integrity_report_id": {
      "type": "string",
      "format": "uuid"
    },
    "gate_report_id": {
      "type": "string",
      "format": "uuid"
    },
    "idempotency_key": {
      "type": "string",
      "pattern": "^sha256:[0-9a-f]{64}$"
    },
    "evidence": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "close",
        "ma7",
        "ma14",
        "ma28",
        "ma28_slope_pct",
        "atr",
        "vol",
        "vol_ma10",
        "pivot_highs",
        "pivot_lows",
        "is_lower_high",
        "data_ready"
      ],
      "properties": {
        "close": {
          "$ref": "#/$defs/decimal"
        },
        "ma7": {
          "$ref": "#/$defs/decimal"
        },
        "ma14": {
          "$ref": "#/$defs/decimal"
        },
        "ma28": {
          "$ref": "#/$defs/decimal"
        },
        "ma28_slope_pct": {
          "$ref": "#/$defs/decimal"
        },
        "atr": {
          "$ref": "#/$defs/decimal"
        },
        "vol": {
          "$ref": "#/$defs/decimal"
        },
        "vol_ma10": {
          "$ref": "#/$defs/decimal"
        },
        "pivot_highs": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/pivot"
          }
        },
        "pivot_lows": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/pivot"
          }
        },
        "is_lower_high": {
          "type": "boolean"
        },
        "data_ready": {
          "type": "boolean"
        }
      }
    },
    "risk_proposal": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "entry_price",
        "stop_loss",
        "take_profit",
        "risk_pct"
      ],
      "properties": {
        "entry_price": {
          "$ref": "#/$defs/decimal"
        },
        "stop_loss": {
          "$ref": "#/$defs/decimal"
        },
        "take_profit": {
          "oneOf": [
            {
              "$ref": "#/$defs/decimal"
            },
            {
              "type": "null"
            }
          ]
        },
        "risk_pct": {
          "$ref": "#/$defs/decimal"
        }
      }
    },
    "risk_decision": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "decision",
        "reasons",
        "decided_at",
        "policy_version"
      ],
      "properties": {
        "decision": {
          "enum": [
            "APPROVE",
            "REJECT",
            "HOLD"
          ]
        },
        "reasons": {
          "type": "array",
          "items": {
            "type": "string"
          }
        },
        "decided_at": {
          "type": "string",
          "format": "date-time"
        },
        "policy_version": {
          "type": "string",
          "minLength": 1
        }
      }
    },
    "planned_execution": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "mode",
        "planned_price"
      ],
      "properties": {
        "mode": {
          "enum": [
            "BACKTEST",
            "PAPER"
          ]
        },
        "planned_price": {
          "$ref": "#/$defs/decimal"
        },
        "planned_at": {
          "type": "string",
          "format": "date-time"
        }
      }
    },
    "immutability": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "record_hash"
      ],
      "properties": {
        "record_hash": {
          "type": "string",
          "pattern": "^[0-9a-f]{64}$"
        },
        "signature": {
          "type": "string",
          "contentEncoding": "base64",
          "minLength": 1
        },
        "signature_algorithm": {
          "const": "Ed25519"
        },
        "key_id": {
          "type": "string",
          "minLength": 1
        },
        "key_version": {
          "type": "string",
          "minLength": 1
        }
      }
    },
    "record_visibility": {
      "enum": [
        "INTERNAL",
        "PUBLIC"
      ]
    }
  },
  "$defs": {
    "decimal": {
      "type": "string",
      "pattern": "^-?(0|[1-9][0-9]*)(\\.[0-9]{10})$"
    },
    "pivot": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "form_index",
        "confirm_index",
        "value"
      ],
      "properties": {
        "form_index": {
          "type": "integer",
          "minimum": 0
        },
        "confirm_index": {
          "type": "integer",
          "minimum": 0
        },
        "value": {
          "$ref": "#/$defs/decimal"
        }
      }
    }
  },
  "allOf": [
    {
      "if": {
        "properties": {
          "record_visibility": {
            "const": "PUBLIC"
          }
        },
        "required": [
          "record_visibility"
        ]
      },
      "then": {
        "required": [
          "anchor_ref"
        ],
        "properties": {
          "immutability": {
            "required": [
              "record_hash",
              "signature",
              "signature_algorithm",
              "key_id",
              "key_version"
            ]
          }
        }
      }
    }
  ]
}
```

Implementations must also validate semantic invariants not expressible in the schema: UTC offsets must be zero; `created_at` must not precede the source candle close; `confirm_index >= form_index`; a confirmed pivot must not be referenced before its confirmation; `data_ready=false` cannot produce an APPROVE; and prices/ATR must be positive where required.

## 3. Event Log

### Event envelope

Each JSONL line is one event with these fields:
- `event_id`: UUID, globally unique.
- `signal_id`: UUID identifying the related signal; nullable only for explicitly system-wide events.
- `event_type`: one of the event types below.
- `payload`: event-specific immutable facts.
- `created_at`: UTC RFC 3339 timestamp.
- `idempotency_key`: mandatory SHA-256 key for canonical event identity.
- `sequence`: monotonically increasing global append sequence.
- `prev_event_hash`: mandatory 64 lowercase hex characters.
- `event_hash`: 64 lowercase hex characters.
- `canonicalization`: versioned identifier; v1 verifier accepts only `RFC8785-JCS-v1`.
- `signature`: optional event-level signature metadata; a public checkpoint signature authenticates the committed chain prefix and is the required inclusion proof.

Initial event types:
- `SIGNAL_CREATED`
- `RISK_DECIDED` (payload contains APPROVE / REJECT / HOLD, reason codes, limits_snapshot, provider reference, and state_snapshot_hash)
- `ORDER_PLACED`
- `ORDER_FILLED`
- `POSITION_OPENED`
- `SL_HIT`
- `TP_HIT`
- `CLOSED_MANUAL`
- `CLOSED_STRATEGY`
- `SIGNAL_SUPERSEDED` (payload includes `supersedes_id` and correction reason)
- `KILL_SWITCH_RESET_CONFIRMED` (operator identity/reference and fresh state reference)

Order/fill/position events in this version describe backtest or paper simulation only. They do not imply an exchange order was sent.

### Global chain

There is exactly one global append-only hash chain for the complete Event Log, not one chain per signal or event type.

- `GENESIS_HASH = "0000000000000000000000000000000000000000000000000000000000000000"`.
- The first event's `prev_event_hash` equals GENESIS_HASH.
- Every later event's `prev_event_hash` equals the preceding line's `event_hash`.
- To avoid hashing the previous hash twice, define `event_without_hash` as the event object with both `event_hash` and `prev_event_hash` removed. Then:

`event_hash = SHA256( JCS_UTF8(event_without_hash) || ASCII(prev_event_hash) )`

- `event_hash` is lowercase hexadecimal without a `sha256:` prefix.

### Signal DNA hash

Signal DNA has its own record hash, independent of the global event chain:

`record_hash = SHA256( JCS_UTF8(dna_without_immutability) )`

Here `dna_without_immutability` is the complete DNA object with the entire top-level `immutability` object removed. This exclusion is mandatory: the detached signature is computed from `record_hash`, so including signature bytes or signature metadata in the record-hash input would create a circular dependency. Signal DNA does not contain `prev_record_hash`; do not combine the DNA record hash with the Event Log chain.

## 4. Canonical JSON, decimal representation, hashes, and signatures

RFC 8785 JCS is the canonical JSON standard. In this specification, `canonical_json` is an exact alias for the UTF-8 byte sequence emitted by RFC 8785 JCS (`JCS_UTF8`); it never means ordinary `json.dumps(sort_keys=True)` or informal key sorting. Every hash input uses those exact bytes. The version identifier is `RFC8785-JCS-v1`. Financial decimal measurements remain decimal strings, not binary floating-point JSON numbers. The existing ten-decimal schema representation remains; normalization, negative zero, scale, rounding, and timestamp precision policies must be explicit and versioned. Reject NaN/Infinity. Hash exact UTF-8 JCS bytes.

`record_hash = SHA256(JCS_UTF8(dna_without_immutability))`

`event_hash = SHA256(JCS_UTF8(event_without_event_hash_and_prev_event_hash) || ASCII(prev_event_hash))`

The idempotency key is computed from a versioned canonical decision identity containing at least proposal/signal identity, strategy ID/version, config hash, data fingerprint, source candle close time, side, and decision inputs. The writer contract MUST freeze the exact field set and domain-separation prefix before a persistent writer is implemented. Identical canonical inputs yield the same key; a retry with the same key and byte-identical canonical payload is an idempotent no-op/reference, while reuse with a different canonical payload is a conflict. An already-appended event with a repeated event ID or idempotency key is invalid during chain verification.

### Signature semantics

A record hash detects changes relative to an expected digest; it does not establish authorship. Ed25519 verifies that the holder of a private key signed the defined canonical digest. It does not prove market-data truth, event-log completeness, or trusted time.

Internal MVP records use record_visibility=INTERNAL; signatures may be absent until the Ed25519 dependency and key-management design are approved. Public records use record_visibility=PUBLIC and MUST carry an Ed25519 signature, key ID/version, a published verification key, and anchor_ref to a signed checkpoint. The schema enforces this conditional requirement. The DNA signature input is UTF8(ACS:SIGNAL-DNA:v1\0) concatenated with bytes.fromhex(record_hash); the signature is detached and base64-encoded. record_hash is not a signature. A public record is not publicly verified until its SIGNAL_CREATED event is included in the checkpoint's verified chain prefix.

Do not add RFC 8785 or Ed25519 dependencies without explicit approval after package/version, Python compatibility, maintenance, and license review.

## 5. Append-only and correction rules

- A DNA record is written once. Its `signal_id`, contents, and `record_hash` never change.
- A lifecycle transition is a new Event Log line; no prior event is updated or deleted.
- The outcome projection is a deterministic reducer over ordered events for a `signal_id`. It may expose derived status, entry/exit fills, realized PnL, fees, and slippage, but those values are not written back into DNA.
- A correction creates a new signal record with a new `signal_id` and `supersedes_id` pointing to the old signal, plus a `SIGNAL_SUPERSEDED` event. The original remains visible.
- Repeated event IDs are rejected. Event ordering is the physical append order in the global JSONL stream.
- Concurrent writers must serialize appends (single writer or an equivalent lock/transaction). A writer must read the current tail hash and atomically append the next complete line; partial writes must be detectable and must halt verification/append until repaired by an explicit recovery procedure.
- No code may silently rebuild or rewrite the chain after tampering. Recovery must preserve the original evidence and append a documented recovery event where possible.

## 6. Verification utility

The current `crypto_signals.integrity.event_chain` module implements injected-canonicalizer primitives for DNA record-hash verification, event-hash computation, global-chain verification, checkpoint sequence/tail binding, and idempotency classification. It is not a complete verifier: it does not parse JSONL, implement RFC 8785 itself, verify Ed25519 signatures/checkpoint signatures, persist events, or serialize concurrent appends. A future `scripts/verify_event_chain.py` must:
1. Read `events.jsonl` in physical line order.
2. Validate each event envelope and unique `event_id`.
3. Check the first `prev_event_hash` equals GENESIS_HASH.
4. Check every subsequent `prev_event_hash` equals the preceding computed/verified `event_hash`.
5. Recompute each `event_hash` using the exact canonicalization rule.
6. Independently validate each Signal DNA schema and recompute `record_hash`.
7. Exit non-zero and identify the first invalid line/record on any mismatch; never repair data automatically.

The utility is specified here but is not implemented by this documentation change.

## 7. Required tests before implementation is accepted

- Canonicalization produces RFC 8785 JCS test-vector-compatible bytes and stable hashes across key insertion order and process runs.
- Schema rejects PUBLIC records missing anchor_ref, signature, signature_algorithm, key_id, or key_version; INTERNAL records may omit signing metadata.
- Changing any DNA field changes its record hash; changing a stored record without updating its hash is detected.
- Changing event payload, event type, timestamp, or previous hash is detected.
- Reordering, deleting, duplicating, truncating, or inserting an event is detected.
- The global chain links across different signal IDs and event types.
- Outcome projection is deterministic and does not mutate source DNA/events.
- Corrections create new IDs and retain the superseded record.
- Concurrent append behavior cannot fork the chain or produce partial accepted records.


## 8. Versioning and dependency boundary

This is a contract, not proof that hashing, signatures, checkpoints, or verification are implemented. Any canonicalization or field-set change requires an explicit schema migration and test vectors. Keep project dependencies unchanged until the selected RFC 8785 and Ed25519 implementations are approved.
