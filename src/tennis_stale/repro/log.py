"""ReproLog capture + validation (test-design §10, CLAUDE.md reproducibility mandate).

Each stage emits a ReproLog JSON to logs/ BEFORE its artifact write; the runnable entrypoint
exits 0 only if every emitted record validates against the committed config/reprolog.schema.json
(whose own SHA-256 is recorded in each record as schema_sha256). This module never reads the
truncated SessionStart provenance cache — it recomputes git HEAD and the pip freeze inline.
"""

from __future__ import annotations

import hashlib
import json
import platform
import subprocess
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = REPO_ROOT / "config" / "reprolog.schema.json"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: str | Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def canonical_json(obj: Any) -> bytes:
    """Deterministic JSON bytes: sorted keys, compact separators, ensure_ascii."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def model_hash(fitted_bundle: dict[str, Any], code_commit: str) -> str:
    """SHA-256 of the canonical fitted-parameter bundle + producing commit. Empty bundle for
    stages with no fitted model still yields a stable non-null digest."""
    payload = {"bundle": fitted_bundle, "code_commit": code_commit}
    return sha256_bytes(canonical_json(payload))


def _git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()


def _blas_provider() -> str:
    try:
        import numpy as np

        cfg = np.show_config(mode="dicts")  # numpy >= 1.25
        blas = cfg.get("Build Dependencies", {}).get("blas", {})
        return f"{blas.get('name', 'unknown')} {blas.get('version', '')}".strip()
    except (ImportError, KeyError, TypeError) as e:
        # Narrow: only the numpy<1.25 signature / missing-key cases degrade to a flagged
        # sentinel; an unexpected failure propagates rather than silently logging "unknown".
        return f"unknown (blas introspection failed: {type(e).__name__})"


def capture(
    *,
    phase: str,
    run_id: str,
    config_resolved_sha256: str,
    dataset_checksums: dict[str, str],
    data_vendor: str,
    snapshot_date: str,
    rng_seed: int,
    fitted_bundle: dict[str, Any] | None = None,
    upstream_pins: list[dict[str, str]] | None = None,
    hypothesis_id: str | None = None,
    logs_dir: str | Path | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Assemble a ReproLog record. Writes the pip freeze to logs/ and hashes it inline."""
    logs = Path(logs_dir) if logs_dir else REPO_ROOT / "logs"
    logs.mkdir(parents=True, exist_ok=True)

    # Enumerate the installed environment deterministically WITHOUT depending on pip (uv venvs
    # do not ship pip). importlib.metadata reads the same dist-info the freeze would.
    import importlib.metadata as im

    dists = {d.name: d.version for d in im.distributions() if d.name}
    freeze = "\n".join(f"{name}=={dists[name]}" for name in sorted(dists)) + "\n"
    freeze_path = logs / f"pip_freeze_{run_id}.txt"
    freeze_bytes = freeze.encode()
    freeze_path.write_bytes(freeze_bytes)

    head = _git("rev-parse", "HEAD")
    dirty = _git("status", "--porcelain") != ""
    commit = f"{head}{'-dirty' if dirty else ''}"

    rec: dict[str, Any] = {
        "run_id": run_id,
        "timestamp": datetime.now(UTC).isoformat(),
        "phase": phase,
        "git_head": head,
        "git_dirty": dirty,
        "pip_freeze_sha256": sha256_bytes(freeze_bytes),
        # POSIX separator so byte-identical runs on Windows and POSIX emit the same envelope field.
        "pip_freeze_path": freeze_path.relative_to(REPO_ROOT).as_posix(),
        "dataset_checksums": dataset_checksums,
        "data_vendor": data_vendor,
        "snapshot_date": snapshot_date,
        "rng_seed": rng_seed,
        "config_resolved_sha256": config_resolved_sha256,
        "model_hash": model_hash(fitted_bundle or {}, commit),
        "runtime": {
            "python_version": platform.python_version(),
            "platform": platform.platform(),
            "blas_provider": _blas_provider(),
        },
        "schema_sha256": sha256_file(SCHEMA_PATH),
    }
    if hypothesis_id is not None:
        rec["hypothesis_id"] = hypothesis_id
    if upstream_pins:
        rec["upstream_pins"] = upstream_pins
    if extra:
        rec.update(extra)
    return rec


def validate(record: dict[str, Any]) -> None:
    """Raise jsonschema.ValidationError if `record` does not satisfy the committed schema.

    A FormatChecker is attached so the `date`/`date-time` formats are ENFORCED (annotation-only by
    default under draft 2020-12) — a malformed timestamp/snapshot_date is rejected, not passed.
    """
    import jsonschema

    schema = json.loads(SCHEMA_PATH.read_text())
    jsonschema.Draft202012Validator(
        schema, format_checker=jsonschema.Draft202012Validator.FORMAT_CHECKER
    ).validate(record)


def emit(record: dict[str, Any], logs_dir: str | Path | None = None) -> Path:
    """Validate then write the ReproLog JSON. Returns the written path. BEFORE the artifact."""
    validate(record)
    logs = Path(logs_dir) if logs_dir else REPO_ROOT / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    path = logs / f"repro_log_{record['run_id']}.json"
    path.write_text(json.dumps(record, indent=2, sort_keys=True))
    return path
