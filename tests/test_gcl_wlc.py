from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
from gcl_wlc import validate, validate_receipt
from jsonschema import ValidationError


class LifecycleReceiptTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 15, 20, 0, tzinfo=timezone.utc)
        self.binding = dict(service_id="qtr-evaluator", instance_id="boot-1",
                            repository="grandchallenge/QUANTUM-TECHNOLOGIES",
                            source_sha="a"*40, config_sha256="b"*64,
                            generation=7, request_id="fresh-request")
        self.row = dict(assignment_id="unit-1", attempt_id="attempt-1",
                        disposition="checkpointed", evidence_sha256="c"*64,
                        evidence_ref="private/verified-manifest.json")
        self.receipt = dict(record_type="GCL_WLC_QUIESCENCE/1", **self.binding,
                            observed_utc=self.now.isoformat(), state="QUIESCENT",
                            admission_closed=True, workers=[], execution_locks=[],
                            unresolved_effects=[], host_dependent_jobs=[],
                            blockers=[], units=[self.row])
        self.key = ("unit-1", "attempt-1")
        self.verified = {self.key: ("checkpointed", "c"*64, self.row["evidence_ref"])}

    def check(self, receipt=None, **overrides):
        args = dict(expected=self.binding, accepted={self.key},
                    verified=self.verified, issued_utc=self.now-timedelta(seconds=30),
                    now_utc=self.now, max_age_seconds=10)
        args.update(overrides)
        validate_receipt(self.receipt if receipt is None else receipt, **args)

    def test_valid_and_empty_work(self):
        validate()
        self.check()
        self.check(dict(self.receipt, units=[]), accepted=set(), verified={})

    def test_reject_stale_identity_and_request(self):
        for key in self.binding:
            with self.subTest(key=key), self.assertRaises((ValueError, ValidationError)):
                self.check(dict(self.receipt, **{key: 6 if key == "generation" else "bad"}))

    def test_reject_active_workers_locks_effects_and_remote_jobs(self):
        for key in ("workers", "execution_locks", "unresolved_effects",
                    "host_dependent_jobs", "blockers"):
            with self.subTest(key=key), self.assertRaises(ValidationError):
                self.check(dict(self.receipt, **{key: ["unresolved"]}))
        for fields in (dict(admission_closed=False), dict(state="BLOCKED")):
            with self.assertRaises(ValidationError):
                self.check(dict(self.receipt, **fields))

    def test_reject_lost_duplicate_or_unverified_assignment(self):
        for units in ([], [self.row, self.row],
                      [self.row, dict(self.row, attempt_id="attempt-2")],
                      [dict(self.row, evidence_sha256="d"*64)],
                      [dict(self.row, disposition="completed")]):
            with self.subTest(units=units), self.assertRaises(ValueError):
                self.check(dict(self.receipt, units=units))
        with self.assertRaises(ValueError):
            self.check(verified={})
        with self.assertRaises(ValueError):
            self.check(accepted={self.key, ("unit-2", "attempt-1")})

    def test_reject_stale_future_and_pre_request_observation(self):
        for dt in (-11, 1, -31):
            with self.subTest(dt=dt), self.assertRaises(ValueError):
                self.check(dict(self.receipt,
                                observed_utc=(self.now+timedelta(seconds=dt)).isoformat()))

    def test_reject_incomplete_and_inflated_receipt(self):
        for key in ("request_id", "units", "workers", "unresolved_effects"):
            bad = deepcopy(self.receipt)
            bad.pop(key)
            with self.assertRaises(ValidationError):
                self.check(bad)
        with self.assertRaises(ValidationError):
            self.check(dict(self.receipt, certification_authorized=True))


if __name__ == "__main__":
    unittest.main()
