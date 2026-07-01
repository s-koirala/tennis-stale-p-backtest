"""ReproLog: capture->validate roundtrip, schema rejects malformed records, model_hash stable."""

import jsonschema
import pytest

from tennis_stale.repro import log as repro


def _minimal_record():
    return repro.capture(
        phase="validation",
        run_id="test_run",
        config_resolved_sha256="a" * 64,
        dataset_checksums={"toy": "b" * 64},
        data_vendor="test",
        snapshot_date="2026-07-01",
        rng_seed=20260701,
    )


def test_capture_validates_against_committed_schema():
    rec = _minimal_record()
    repro.validate(rec)  # must not raise
    assert rec["git_head"] and len(rec["git_head"]) == 40
    assert rec["schema_sha256"] and len(rec["schema_sha256"]) == 64


def test_schema_rejects_missing_required_field():
    rec = _minimal_record()
    del rec["dataset_checksums"]
    with pytest.raises(jsonschema.ValidationError):
        repro.validate(rec)


def test_live_phase_requires_tape_fields():
    rec = _minimal_record()
    rec["phase"] = "live"
    with pytest.raises(jsonschema.ValidationError):
        repro.validate(rec)                       # missing point_event_tape_sha256 etc.
    rec["point_event_tape_sha256"] = "c" * 64
    rec["eprocess_ledger_hash"] = "d" * 64
    repro.validate(rec)                           # now satisfies the conditional


def test_model_hash_deterministic_and_nonnull():
    h1 = repro.model_hash({"kappa": 42.0}, "deadbeef")
    h2 = repro.model_hash({"kappa": 42.0}, "deadbeef")
    empty = repro.model_hash({}, "deadbeef")
    assert h1 == h2 and len(h1) == 64
    assert empty != "0" * 64 and h1 != empty     # empty bundle still a stable non-null digest


def test_canonical_json_stable_across_key_order():
    a = repro.canonical_json({"x": 1, "y": 2})
    b = repro.canonical_json({"y": 2, "x": 1})
    assert a == b
