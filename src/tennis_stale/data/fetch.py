"""Pinned upstream retrieval + canonicalised checksums (Phase 0, test-design §1, data-sourcing §5).

Each source is cloned at a RECORDED commit SHA and its point files canonicalised (LF-normalised
CSV) into a SHA-256 that is the immutable data identity referenced by every downstream ReproLog.

EMPIRICAL DATA-SOURCING FINDING (2026-07-01, verified this session against the live GitHub API
AND Anthropic-side fetch): the JeffSackmann account exposes ONLY `tennis_MatchChartingProject`
(pushed 2026-05-25, HEAD 2c59eef1...). The plan's primary offline substrate —
`tennis_slam_pointbypoint` (Grand Slam point-by-point), `tennis_atp`, `tennis_wta` — returns
HTTP 404 at every expected path (the account's public_repos == 1). This is exactly the Phase-0
kill/falsification trigger ("if the Sackmann Slam files prove absent ... halt and re-scope
sourcing before any P1 spend"). `fetch()` therefore HALTS unless the operator authorises the
Match-Charting-Project re-scope via `substrate="mcp"`, in which case MCP point files become the
substrate (documented coverage-bias caveat: charted-matches, non-systematic — not all main-draw).
"""

from __future__ import annotations

import hashlib
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
DATA_RAW = REPO_ROOT / "data" / "raw"


class DataSourcingHalt(RuntimeError):
    """Raised when a required upstream source is unavailable (Phase-0 kill criterion)."""


@dataclass(frozen=True)
class Source:
    name: str
    repo_url: str
    pinned_commit: str | None      # None => could not be pinned (unavailable)
    role: str                      # "primary" | "covariate" | "prior"
    available: bool
    evidence: str
    point_files: tuple[str, ...] = field(default=())


# Registry reflects the 2026-07-01 verified reachability (see module docstring).
SOURCES: dict[str, Source] = {
    "match_charting_project": Source(
        name="tennis_MatchChartingProject",
        repo_url="https://github.com/JeffSackmann/tennis_MatchChartingProject.git",
        pinned_commit="2c59eef194967e688b69e73df344184a06322cd8",
        role="primary",  # promoted to primary ONLY under the authorised re-scope
        available=True,
        evidence="GitHub API 200; HEAD 2c59eef1 (pushed 2026-05-25). Point-by-point files present.",
        point_files=(
            "charting-m-points-to-2009.csv", "charting-m-points-2010s.csv",
            "charting-m-points-2020s.csv", "charting-w-points-to-2009.csv",
            "charting-w-points-2010s.csv", "charting-w-points-2020s.csv",
            "charting-m-matches.csv", "charting-w-matches.csv",
        ),
    ),
    "slam_pointbypoint": Source(
        name="tennis_slam_pointbypoint",
        repo_url="https://github.com/JeffSackmann/tennis_slam_pointbypoint.git",
        pinned_commit=None,
        role="primary",
        available=False,
        evidence="GitHub API 404 (both local egress and Anthropic-side fetch, 2026-07-01); "
                 "JeffSackmann public_repos==1. The plan's designated primary substrate is GONE.",
    ),
    "atp": Source(
        name="tennis_atp", repo_url="https://github.com/JeffSackmann/tennis_atp.git",
        pinned_commit=None, role="prior", available=False,
        evidence="GitHub API 404 (2026-07-01). Match-aggregate serve stats / p_0 priors gone.",
    ),
    "wta": Source(
        name="tennis_wta", repo_url="https://github.com/JeffSackmann/tennis_wta.git",
        pinned_commit=None, role="prior", available=False,
        evidence="GitHub API 404 (2026-07-01). Match-aggregate serve stats / p_0 priors gone.",
    ),
}


def clone_pinned(src: Source, dest: Path) -> None:
    """Clone `src` at its pinned commit into `dest` (shallow-then-checkout the exact SHA)."""
    if not src.available or src.pinned_commit is None:
        raise DataSourcingHalt(f"{src.name} is unavailable: {src.evidence}")
    dest.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=dest, check=True)
    subprocess.run(["git", "remote", "add", "origin", src.repo_url], cwd=dest, check=True)
    subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", src.pinned_commit],
                   cwd=dest, check=True)
    subprocess.run(["git", "checkout", "-q", src.pinned_commit], cwd=dest, check=True)


def canonical_sha256(path: Path) -> str:
    """SHA-256 over LF-normalised bytes (CRLF/CR -> LF) so the digest is OS-independent."""
    raw = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(raw).hexdigest()


def fetch(substrate: str | None = None, dest_root: Path | None = None) -> dict[str, object]:
    """Acquire the offline substrate. Returns {dataset_checksums, upstream_pins, notes}.

    substrate=None  -> enforce the Phase-0 kill criterion: if any `primary` source is
                       unavailable, raise DataSourcingHalt (do NOT silently substitute).
    substrate="mcp" -> operator-authorised re-scope: use tennis_MatchChartingProject point
                       files as the substrate; records the coverage-bias caveat.
    """
    dest_root = dest_root or DATA_RAW
    primaries_missing = [s for s in SOURCES.values() if s.role == "primary" and not s.available]

    if substrate is None:
        if primaries_missing:
            raise DataSourcingHalt(
                "Phase-0 HALT: primary substrate unavailable -> "
                + "; ".join(f"{s.name}: {s.evidence}" for s in primaries_missing)
                + ". Re-scope sourcing (substrate='mcp') requires operator authorisation."
            )
        raise DataSourcingHalt("No substrate selected and no default primary is available.")

    if substrate != "mcp":
        raise ValueError(f"unknown substrate {substrate!r}")

    src = SOURCES["match_charting_project"]
    dest = dest_root / src.name
    clone_pinned(src, dest)
    checksums = {fn: canonical_sha256(dest / fn) for fn in src.point_files}
    return {
        "dataset_checksums": checksums,
        "upstream_pins": [{
            "repo_url": src.repo_url,
            "commit_sha": src.pinned_commit,
            "snapshot_date": "2026-05-25",
        }],
        "data_vendor": "Jeff Sackmann / Tennis Abstract (Match Charting Project, CC BY-NC-SA 4.0)",
        "notes": (
            "RE-SCOPED substrate: tennis_slam_pointbypoint/atp/wta are 404 as of 2026-07-01; "
            "MCP charting point data used instead. COVERAGE-BIAS CAVEAT: MCP coverage is "
            "volunteer-driven and non-systematic (charted matches, not all main-draw); the "
            "calibration/resolution population is 'charted favorite 0-0 games', a validity "
            "limitation to disclose. p_0 priors must be reconstructed within-repo "
            "(leave-one-match-out player serve aggregates) since atp/wta are gone."
        ),
    }
