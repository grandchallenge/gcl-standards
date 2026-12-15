"""Candidate WLC receipt consistency check; not an authority or runtime verifier."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

SCHEMA = Path(__file__).resolve().parents[1] / "schemas/gcl_wlc_quiescence.schema.json"
BINDINGS = ("service_id", "instance_id", "repository", "source_sha",
            "config_sha256", "generation", "request_id")


def validate_receipt(receipt, *, expected, accepted, verified, issued_utc, now_utc, max_age_seconds):
    """Check a receipt against independently observed facts.

    Caller MUST independently establish the full inventory, generation/fence,
    deployment identity, request issuance, clock, empty workers/locks/effects,
    and each evidence digest/disposition using existing authoritative verifiers.
    accepted: complete set of (assignment_id, attempt_id).
    verified: map of those keys to (disposition, evidence_sha256, evidence_ref).
    This routine only rejects inconsistent records; passing does not authorize
    stopping a host. Verify live state again at the stop boundary.
    """
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft202012Validator(schema, format_checker=FormatChecker()).validate(receipt)
    if set(expected) != set(BINDINGS) or any(receipt[k] != expected[k] for k in BINDINGS):
        raise ValueError("receipt binding mismatch")
    if type(max_age_seconds) is not int or max_age_seconds <= 0:
        raise ValueError("invalid receipt age bound")
    if any(x.tzinfo is None or x.utcoffset() is None for x in (issued_utc, now_utc)):
        raise ValueError("trusted timestamps must be timezone-aware")
    observed = datetime.fromisoformat(receipt["observed_utc"].replace("Z", "+00:00"))
    if not issued_utc <= observed <= now_utc:
        raise ValueError("receipt outside current request window")
    if (now_utc - observed).total_seconds() > max_age_seconds:
        raise ValueError("stale receipt")
    rows = {}
    logical_units = set()
    for row in receipt["units"]:
        key = (row["assignment_id"], row["attempt_id"])
        if key in rows or row["assignment_id"] in logical_units:
            raise ValueError("duplicate assignment disposition")
        logical_units.add(row["assignment_id"])
        rows[key] = (row["disposition"], row["evidence_sha256"], row["evidence_ref"])
    if set(rows) != set(accepted) or set(verified) != set(accepted):
        raise ValueError("custody census mismatch")
    if rows != verified:
        raise ValueError("unverified disposition")


def validate():
    Draft202012Validator.check_schema(json.loads(SCHEMA.read_text(encoding="utf-8")))
