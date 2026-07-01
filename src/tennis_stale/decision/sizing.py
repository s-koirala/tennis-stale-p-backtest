"""Decision-layer outputs (Phase 3, test-design §4-§5):

  * O_req   — minimum acceptable decimal odds given fair value q_hat and round-trip
              frictional break-even c_breakeven.
  * s_t*    — inverse minimum-dominance floor: smallest signal s_t = p_hat_t - p_0 for which,
              propagating the q_hat CI, the q_hat CI lower bound exceeds g(p_0) by a fraction
              (c_breakeven + m) of g(p_0) (multiplicative friction on the fair value).
  * stake   — uncertainty-adjusted fractional Kelly, lambda < 1 shrinking in Var(q_hat), and
              simultaneous-match Kelly across concurrent 0-0 games. FULL KELLY EXCLUDED.

lambda(Var(q_hat)) functional (blocker B1, resolved+verified — see
docs/audits/audit_trail_pre-freeze-blockers_2026-07-01.md): from the mean-variance Kelly
optimum f* ~= mu/sigma^2 and an ASSUMED additive effective-variance inflation
sigma_eff^2 = sigma^2 + Var(mu_hat) with Var(mu_hat) = O^2 * Var(q_hat) (edge = qO-1),
  f_adj = f_full * sigma^2/(sigma^2 + Var(mu_hat)) => lambda = 1/(1 + Var(q_hat)/sigma^2)
(absorbing O^2 into the sigma^2 scaling; carry kappa=O^2 explicitly if odds vary bet-to-bet).
lambda in (0,1], -> 1 as Var(q_hat)->0, strictly decreasing in Var(q_hat). This is an
estimation-adjusted fractional-Kelly RATIONAL-SHRINKAGE form, a defensible EXTENSION of
Baker & McHale 2013 (doi:10.1287/deca.2013.0271, validated on tennis), NOT a verbatim
published closed form; the sigma_eff^2 = sigma^2 + Var(mu_hat) step is a modeling ASSUMPTION,
not a theorem. Full Kelly excluded a priori on the joint growth-vs-security
(MacLean-Ziemba-Blazenko 1992, doi:10.1287/mnsc.38.11.1562) and estimation-error over-betting
(Baker & McHale 2013) grounds; lambda=1 with Var>0 is unreachable by construction. Base
log-growth criterion: MacLean-Thorp-Ziemba (eds.) 2011, doi:10.1142/7598.
"""

from __future__ import annotations

from collections.abc import Callable
from itertools import product

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import optimize


def min_acceptable_odds(q_hat: ArrayLike, c_breakeven: float) -> NDArray[np.float64]:
    """O_req = 1 / (q_hat * (1 - c_breakeven)). Below this the human should not act."""
    if not 0.0 <= c_breakeven < 1.0:
        raise ValueError("c_breakeven must be in [0, 1)")
    q_hat = np.asarray(q_hat, dtype=np.float64)
    if np.any((q_hat <= 0.0) | (q_hat > 1.0)):
        raise ValueError("q_hat must lie in (0, 1]")
    return 1.0 / (q_hat * (1.0 - c_breakeven))


def full_kelly_fraction(q: float, odds: float) -> float:
    """Full-Kelly stake fraction for a back bet at decimal `odds`, fair win prob `q`.

    f_full = (q * O - 1) / (O - 1) = q - (1 - q)/(O - 1); clipped at 0 (no bet if edge <= 0).
    This is the reference full fraction; the tool never recommends it directly (see lambda).
    """
    if odds <= 1.0:
        raise ValueError("decimal odds must exceed 1")
    return max(0.0, (q * odds - 1.0) / (odds - 1.0))


def uncertainty_shrinkage(var_q: ArrayLike, sigma2: ArrayLike) -> NDArray[np.float64]:
    """lambda = sigma^2 / (sigma^2 + Var(q_hat)) in (0, 1], strictly decreasing in Var(q_hat).

    `sigma2` is the per-bet return variance under the point estimate (the mean-variance Kelly
    denominator). Returns lambda; caller multiplies by the base fraction f and f_full. lambda == 1
    only in the degenerate Var(q_hat)==0 limit (no posterior uncertainty); with any fitted posterior
    Var(q_hat) > 0, so lambda < 1 and full Kelly is unreachable in practice.
    """
    var_q = np.asarray(var_q, dtype=np.float64)
    sigma2 = np.asarray(sigma2, dtype=np.float64)
    if np.any(var_q < 0) or np.any(sigma2 <= 0):
        raise ValueError("require var_q >= 0 and sigma2 > 0")
    return sigma2 / (sigma2 + var_q)


def recommended_stake(
    q: float, odds: float, var_q: float, sigma2: float, base_fraction: float
) -> float:
    """stake = lambda(Var(q_hat)) * base_fraction * f_full. lambda<1 always when var_q>0."""
    if not 0.0 < base_fraction <= 1.0:
        raise ValueError("base_fraction (CV-selected f) must be in (0, 1]")
    lam = float(uncertainty_shrinkage(var_q, sigma2))
    return lam * base_fraction * full_kelly_fraction(q, odds)


def dominance_floor(
    q_of_s: Callable[[float], tuple[float, float]],
    g_p0: float,
    c_breakeven: float,
    margin: float,
    s_bounds: tuple[float, float] = (0.0, 0.5),
    z: float = 1.645,
) -> float | None:
    """Smallest s_t at which the q_hat(s_t) CI lower edge exceeds g(p_0)*(1 + c_breakeven + m).

    `q_of_s(s)` returns (q_hat, se_q) at signal s. Dominance is required on the CI LOWER bound
    (q_hat - z*se_q), so entries where the edge is not robust to q_hat uncertainty are
    suppressed. Returns None if no s in bounds clears the floor (edge unreachable -> tradability
    constraint, plan P3 kill). `z` is the one-sided normal quantile for the CI (config-set).
    To honour "smallest" without assuming q_of_s is monotone in s, the LEFTMOST sub-interval
    where `excess` crosses from negative to non-negative is bracketed on a grid, then refined.
    """
    thresh = g_p0 * (1.0 + c_breakeven + margin)

    def excess(s: float) -> float:
        q_hat, se_q = q_of_s(s)
        return (q_hat - z * se_q) - thresh

    lo, hi = s_bounds
    if excess(lo) >= 0:
        return lo                        # cleared across the whole range
    # Scan a grid for the leftmost negative->non-negative crossing (handles non-monotone q_of_s).
    grid = np.linspace(lo, hi, 129)
    vals = np.array([excess(float(s)) for s in grid])
    crossings = np.flatnonzero((vals[:-1] < 0) & (vals[1:] >= 0))
    if crossings.size == 0:
        return None                      # even the strongest in-range signal does not clear
    j = int(crossings[0])
    a, bnd = float(grid[j]), float(grid[j + 1])
    if excess(bnd) == 0.0:
        return bnd
    return float(optimize.brentq(excess, a, bnd))   # excess(a)<0, excess(bnd)>0 -> unique root


def simultaneous_kelly(
    qs: ArrayLike, odds: ArrayLike, lam: float, max_total: float = 1.0
) -> NDArray[np.float64]:
    """Joint log-wealth-optimal stakes at the POINT ESTIMATE across concurrent INDEPENDENT games.

    Maximises E[log(1 + sum_i f_i * X_i)] where X_i = (O_i - 1) on win (prob q_i), -1 on loss,
    over the 2^k independent joint outcomes, subject to f_i >= 0 and sum f_i <= max_total (exact
    enumeration; k is small in practice). The result is then scaled by the uncertainty-adjusted
    fraction `lam` (REQUIRED, in (0,1]) so full Kelly is never recommended by omission. NOTE: `lam`
    is a fractional (uncertainty) CUT applied post-hoc to the point-estimate optimum, NOT a
    re-optimised joint optimum under the posterior over (q_i); the "log-wealth-optimal" property
    holds exactly only at lam == 1. Correlation among simultaneous games, when estimated, enters by
    replacing the independent outcome-probability product with the joint law (hook: precomputed).
    """
    qs = np.asarray(qs, dtype=np.float64)
    odds = np.asarray(odds, dtype=np.float64)
    if qs.shape != odds.shape:
        raise ValueError("qs and odds must have the same shape")
    if not 0.0 < lam <= 1.0:
        raise ValueError("lam (uncertainty-adjusted fraction) must be in (0, 1]")
    if max_total <= 0.0:
        raise ValueError("max_total must be positive")
    k = qs.size
    if k == 0:
        return np.zeros(0)
    if np.any((qs <= 0.0) | (qs >= 1.0)):
        raise ValueError("each q must lie in (0, 1)")
    if np.any(odds <= 1.0):
        raise ValueError("decimal odds must exceed 1")
    b = odds - 1.0                                   # net odds
    outcomes = np.array(list(product([0, 1], repeat=k)))   # 0=loss, 1=win, shape (2^k, k)
    # joint prob of each outcome under independence
    probs = np.prod(np.where(outcomes == 1, qs, 1.0 - qs), axis=1)
    payoff = np.where(outcomes == 1, b, -1.0)        # per-game return multiple

    def neg_elog(f: NDArray) -> float:
        wealth = 1.0 + payoff @ f
        if np.any(wealth <= 1e-12):
            return 1e9
        return -float(probs @ np.log(wealth))

    cons = ({"type": "ineq", "fun": lambda f: max_total - np.sum(f)},)
    res = optimize.minimize(
        neg_elog, x0=np.full(k, min(0.01, max_total / max(k, 1))),
        bounds=[(0.0, max_total)] * k, constraints=cons, method="SLSQP",
    )
    if not res.success:
        raise RuntimeError(f"simultaneous Kelly optimisation failed to converge: {res.message}")
    return lam * np.clip(res.x, 0.0, None)
