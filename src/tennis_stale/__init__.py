"""tennis_stale — offline calibration/resolution gate + advisory decision layer for the
stale in-play `p` mispricing hypothesis in elite tennis.

Phases (see docs/plan/plan_phased-implementation_2026-06-30.md):
  P0 substrate  — data.fetch, live.feed, repro.log, reproduce (entrypoint)
  P1 precondition — stats.shrinkage (no-look-ahead p_hat_t), inference (dependence-matched SE)
  P2 fair value — model.game (g_iid + free-sign delta calibration)
  P3 decision   — decision.sizing (O_req, s_t*, uncertainty-adjusted fractional Kelly)

All entries are the favorite's SERVICE-GAME HOLD FROM 0-0 (sign discipline: the break-point
important-point term is zero by construction). Nothing here is pointed at a live match before
the offline calibration/resolution gate (P4) clears.
"""

__version__ = "0.0.1"
