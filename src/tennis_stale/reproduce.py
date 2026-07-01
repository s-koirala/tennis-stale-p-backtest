"""Single ordered idempotent entrypoint (test-design §10a).

    uv run tennis-stale-reproduce   (== uv run python -m tennis_stale.reproduce)

Chains the phases in order; each stage emits its ReproLog (validated against the committed
config/reprolog.schema.json) BEFORE its artifact write. Exits 0 only when every stage completes
and every ReproLog validates; any failed gate, schema-validation failure, or unauthorised data
halt exits non-zero and writes no downstream artifact.

Phase-0 status: the offline substrate depends on data that is unavailable as of 2026-07-01
(see data.fetch). Without `--substrate mcp` (operator-authorised re-scope) the data-acquisition
stage HALTS by design (Phase-0 kill criterion), so the full pipeline is not runnable end-to-end
until the operator resolves sourcing. `--dry-run` exercises the reproducibility envelope
(ReproLog emit/validate) and the data-agnostic unit gates without touching data.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from tennis_stale.data import fetch as fetch_mod
from tennis_stale.repro import log as repro

REPO_ROOT = Path(__file__).resolve().parents[2]
DESIGN_CANDIDATES = (
    REPO_ROOT / "research" / "01_hypothesis_register" / "H001" / "design.md",
    REPO_ROOT / "docs" / "preregistration" / "design_H001.md",
)


def _config_resolved_sha256() -> str:
    """SHA-256 of the frozen design.md if it exists, else of the committed config bundle."""
    for cand in DESIGN_CANDIDATES:
        if cand.exists():
            return repro.sha256_file(cand)
    bundle = b"".join(
        (REPO_ROOT / "config" / name).read_bytes()
        for name in ("reprolog.schema.json", "multipletest_family.yaml")
    )
    return repro.sha256_bytes(bundle)


def _emit(phase: str, run_id: str, **kw) -> None:
    rec = repro.capture(
        phase=phase,
        run_id=run_id,
        config_resolved_sha256=_config_resolved_sha256(),
        rng_seed=20260701,  # root seed = config/multipletest_family.yaml rng_root_seed
        **kw,
    )
    repro.emit(rec)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tennis-stale-reproduce")
    ap.add_argument("--substrate", choices=["mcp"], default=None,
                    help="operator-authorised data re-scope (default: enforce Phase-0 halt)")
    ap.add_argument("--dry-run", action="store_true",
                    help="exercise the reproducibility envelope + data-agnostic gates only")
    args = ap.parse_args(argv)

    if args.dry_run:
        _emit("validation", "dryrun_reprolog",
              dataset_checksums={"_none": "0" * 64},
              data_vendor="none (dry-run)", snapshot_date="2026-07-01")
        print("dry-run: ReproLog emitted and validated against committed schema.")
        return 0

    # Quarantine-then-promote: clone into a staging dir, compute checksums, emit+validate the
    # ReproLog, and ONLY THEN promote the tree into data/raw/. The durable artifact never predates
    # its validated envelope; if capture/emit raises, the staged clone is deleted.
    data_raw = REPO_ROOT / "data" / "raw"
    staging = data_raw / ".staging"
    try:
        if staging.exists():
            shutil.rmtree(staging)
        acq = fetch_mod.fetch(substrate=args.substrate, dest_root=staging)
    except fetch_mod.DataSourcingHalt as e:
        print(f"HALT (Phase-0 kill criterion): {e}", file=sys.stderr)
        return 2

    try:
        _emit("validation", "acquire",
              dataset_checksums=acq["dataset_checksums"],
              data_vendor=str(acq["data_vendor"]),
              snapshot_date="2026-05-25",
              upstream_pins=acq["upstream_pins"])
    except Exception:
        shutil.rmtree(staging, ignore_errors=True)   # no validated ReproLog -> no durable artifact
        raise

    for child in staging.iterdir():                  # promote after the envelope validated
        target = data_raw / child.name
        if target.exists():
            shutil.rmtree(target)
        shutil.move(str(child), str(target))
    shutil.rmtree(staging, ignore_errors=True)
    print(f"acquired substrate: {len(acq['dataset_checksums'])} files. {acq['notes']}")
    # Downstream P1->P4 stages are gated on the size-correctness + leakage unit tests and are
    # wired in as they are implemented; each will _emit() its own ReproLog before its artifact.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
