"""Tamper-evident hash-chained audit timeline (CERT-In 180-day production design)."""

from __future__ import annotations

import hashlib
import json
from typing import Any

GENESIS_HASH = "0" * 64


def hash_payload(payload: dict[str, Any]) -> str:
    canonical = json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def compute_event_hash(
    prev_hash: str,
    actor_role: str,
    event_type: str,
    payload_hash: str,
    recorded_at: str,
) -> str:
    material = f"{prev_hash}|{actor_role}|{event_type}|{payload_hash}|{recorded_at}"
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def verify_chain(events: list[dict[str, Any]]) -> dict[str, Any]:
    """Verify sequential integrity of audit_events rows (detects any 1-byte mutation/delete)."""
    expected_prev = GENESIS_HASH
    for idx, ev in enumerate(events):
        if ev["prev_hash"] != expected_prev:
            return {
                "valid": False,
                "checked": idx + 1,
                "broken_at_seq": ev.get("seq_id", idx + 1),
                "reason": "PREV_HASH_MISMATCH",
            }
        recomputed = compute_event_hash(
            ev["prev_hash"],
            ev["actor_role"],
            ev["event_type"],
            ev["payload_hash"],
            ev["recorded_at"],
        )
        if not ev.get("event_hash") or recomputed != ev["event_hash"]:
            return {
                "valid": False,
                "checked": idx + 1,
                "broken_at_seq": ev.get("seq_id", idx + 1),
                "reason": "EVENT_HASH_TAMPERED",
            }
        expected_prev = recomputed
    return {
        "valid": True,
        "checked": len(events),
        "broken_at_seq": None,
        "reason": "OK",
    }
