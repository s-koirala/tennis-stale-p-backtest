"""Real-time point-by-point stat-feed adapter — SPEC / INTERFACE ONLY (Phase 0).

No live connection is opened in P0 (plan Phase-0 task). This module fixes the normalised
point-event schema shared with the offline substrate so the same g/p_hat_t code path serves
both, and provides a recorded-fixture replay harness (the P5 record-and-replay generalised).

Feed sourcing (research_data-sourcing §6, vendor survey 2026-07-01): no free-tier point-by-point
feed clears the ToU gate; the only sanctioned solo-affordable options are the Sportradar Tennis
API 30-day trial (point-by-point at frontier latency, then enterprise-gated — OPERATOR REGISTRATION
REQUIRED) and The Odds API /scores (sanctioned but match-level ~30 s, too coarse). The pilot uses
human-entered 0-0 point state cross-checked against the free official Match Centre. Feed identity,
cadence, measured latency, and ToU are pinned here as config once an operator API key exists; until
then this is spec-only and the live tool (P5) cannot run. The offline gate (P1/P4) does not depend
on it.
"""

from __future__ import annotations

import csv
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol

# Normalised point-event schema (shared offline<->live). t_event = umpire/event time,
# t_recv = tool receipt time; both are logged so the anytime-valid monitor never mistakes a
# latency artifact for resolution skill (data-sourcing §6 latency-logging dependency).
POINT_EVENT_FIELDS = (
    "match_id", "point_index", "server", "point_winner", "score_state", "t_event", "t_recv",
)


@dataclass(frozen=True)
class PointEvent:
    match_id: str
    point_index: int
    server: str
    point_winner: str        # server | returner
    score_state: str         # e.g. "0-0,0-0,0-0" (sets,games,points) — 0-0 game entry detectable
    t_event: str             # ISO-8601 event time
    t_recv: str              # ISO-8601 receipt time (must be non-decreasing within a match)

    def as_row(self) -> dict[str, object]:
        return asdict(self)


class FeedAdapter(Protocol):
    """Contract every concrete feed adapter must satisfy. Implemented in P5, not P0."""

    feed_id: str             # e.g. "sportradar_tennis_v3_trial"
    cadence: str             # e.g. "per_point"
    latency_budget_s: float  # measured; each completed point must arrive before next game quote
    tou_note: str            # ToU-compliance note

    def stream(self, match_id: str) -> Iterator[PointEvent]:
        """Yield normalised PointEvents for a live match (P5). Not called in P0."""
        ...


def _parse_utc(ts: str) -> datetime:
    """Parse an ISO-8601 timestamp to a timezone-aware UTC datetime (naive -> assumed UTC)."""
    dt = datetime.fromisoformat(ts)
    return dt.astimezone(UTC) if dt.tzinfo else dt.replace(tzinfo=UTC)


def replay_fixture(path: str | Path) -> Iterator[PointEvent]:
    """Deterministic replay of a recorded normalised point-event tape (CSV with POINT_EVENT_FIELDS).

    This is the P0 fixture harness and the P5 record-and-replay engine: P5 reproducibility is a
    deterministic replay over the append-only captured tape (hashed as point_event_tape_sha256),
    NOT a live-wire re-run. Enforces monotone point_index and non-decreasing t_recv per match.
    The file is read as UTF-8 (not the platform locale) so the bytes read match the bytes hashed;
    t_recv ordering is compared as timezone-aware datetimes, NOT lexicographically (a 'Z' vs
    '+00:00' spelling or a mixed offset would break a string compare). The header is validated
    EAGERLY (on call, before iteration) so a malformed tape raises immediately.
    """
    path = Path(path)
    fh = path.open(newline="", encoding="utf-8")
    reader = csv.DictReader(fh)
    if tuple(reader.fieldnames or ()) != POINT_EVENT_FIELDS:
        fh.close()
        raise ValueError(f"fixture header must be exactly {POINT_EVENT_FIELDS}")

    def _iter() -> Iterator[PointEvent]:
        last_idx: dict[str, int] = {}
        last_recv: dict[str, datetime] = {}
        try:
            for row in reader:
                ev = PointEvent(
                    match_id=row["match_id"], point_index=int(row["point_index"]),
                    server=row["server"], point_winner=row["point_winner"],
                    score_state=row["score_state"], t_event=row["t_event"], t_recv=row["t_recv"],
                )
                mid = ev.match_id
                recv = _parse_utc(ev.t_recv)
                if mid in last_idx and ev.point_index <= last_idx[mid]:
                    raise ValueError(f"non-monotone point_index in {mid} at {ev.point_index}")
                if mid in last_recv and recv < last_recv[mid]:
                    raise ValueError(f"decreasing t_recv in {mid} at point {ev.point_index}")
                last_idx[mid] = ev.point_index
                last_recv[mid] = recv
                yield ev
        finally:
            fh.close()

    return _iter()
