"""Anytime-valid e-process for the paired Brier-skill differential (Phase 4/5 monitor, B3).

Construction (i), pinned+verified (docs/audits/audit_trail_pre-freeze-blockers §B3):
per favorite 0-0 game form d_i = B(g(p_0)) - B(g(p_hat_t)) in [-1,1]; rescale u_i=(d_i+1)/2 in
[0,1]; the null "skill <= 0" (E[d]<=0) is "E[u] <= 1/2". Apply the Waudby-Smith & Ramdas 2024
betting capital process K_t(1/2) = prod_i (1 + lambda_i (u_i - 1/2)) (doi:10.1093/jrsssb/qkad009),
a nonnegative test-supermartingale under the PREDICTABLE-MEAN null E[u_i | F_{i-1}] <= 1/2. By
Ville, P(exists t: K_t >= 1/alpha) <= alpha. lambda_i is the predictable aGRAPA fraction.

WARNING (B3 verdict): the closed-form guarantee holds under the predictable-mean/iid setting.
Under the project's calendar-block cross-sectional dependence the marginal null does NOT imply
the conditional bound and the anytime size can inflate; TEST-i (calendar-block-resampled no-skill
null; see tests/test_eprocess_size.py, and the Phase-4 dependence extension) is the BLOCKING gate
that must pass before the monitor runs on real data. aGRAPA clip c<2 is the nonnegativity bound at
m=1/2; WSR's published +/-0.6 is a growth/log-inequality convenience (distinct rationale). c is
data-selected on training folds, not hand-set.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray

# WSR growth-convenience truncation for the aGRAPA fraction (Waudby-Smith & Ramdas 2024). This is
# the REFERENCE value only; the operational clip is CV-selected per fold on held-out log-capital
# growth in Phase-4 (config/multipletest_family.yaml registers it), NOT this literal. Callers in a
# scored run must pass the CV-selected c; the default exists only for the size-correctness gate and
# spec-level use.  # cv: replace with fold-selected c before any scored result.
WSR_REFERENCE_CLIP = 0.6


def rescale(d: ArrayLike) -> NDArray[np.float64]:
    """Affine [-1,1] -> [0,1]: u = (d+1)/2. Null E[d]<=0 <=> E[u]<=1/2."""
    d = np.asarray(d, dtype=np.float64)
    if np.any((d < -1.0) | (d > 1.0)):
        raise ValueError("differential d must lie in [-1, 1]")
    return (d + 1.0) / 2.0


def agrapa_lambda(u: NDArray[np.float64], c: float = WSR_REFERENCE_CLIP) -> NDArray[np.float64]:
    """Predictable aGRAPA betting fractions lambda_i (functions of u_1..u_{i-1} only).

    lambda_i = clip((muhat_{i-1} - 1/2)/(sig2hat_{i-1} + (muhat_{i-1}-1/2)^2), 0, c). The running
    mean and variance are WARM-STARTED / REGULARISED per WSR 2024 to avoid a degenerate early bet:
        muhat_{i-1}   = (1/2 + sum_{j<i} u_j) / (i + 1)
        sig2hat_{i-1} = (1/4 + sum_{j<i} (u_j - muhat_{i-1})^2) / (i + 1)
    The 1/4 variance seed is the maximal bounded-[0,1] variance, so lambda_2 is NOT forced to the
    clip (the un-seeded population variance would be 0 at i=1 and saturate). One-sided lower test
    (lambda >= 0); c < 2 for nonnegativity at m=1/2. `c` should be the CV-selected value in a scored
    run (see WSR_REFERENCE_CLIP).
    """
    if not 0.0 < c < 2.0:
        raise ValueError("clip c must lie in (0, 2)")
    n = u.size
    lam = np.zeros(n)
    for i in range(1, n):
        past = u[:i]
        mu = (0.5 + past.sum()) / (i + 1)                       # Laplace-smoothed toward 1/2
        var = (0.25 + np.sum((past - mu) ** 2)) / (i + 1)       # 1/4-seeded bounded variance
        num = mu - 0.5
        lam[i] = min(max(num / (var + num * num), 0.0), c)
    return lam


def capital_process(u: NDArray[np.float64], c: float = WSR_REFERENCE_CLIP) -> NDArray[np.float64]:
    """K_t = prod_{i<=t} (1 + lambda_i (u_i - 1/2)); nonnegative test-supermartingale under H0.

    The null threshold m is fixed at 1/2 (the only null this monitor tests), matching the aGRAPA
    center in `agrapa_lambda`; it is NOT a free parameter (a mismatched center would silently
    invalidate the Ville guarantee). For u in [0,1] and c in (0,2) every factor is strictly
    positive by construction, so a non-positive factor signals an upstream invariant violation
    (bad c, or u that bypassed `rescale`) and is raised, never floored.
    """
    lam = agrapa_lambda(u, c=c)
    factors = 1.0 + lam * (u - 0.5)
    if np.any(factors <= 0.0):
        raise ValueError(
            "non-positive capital factor: u out of [0,1] or clip c out of (0,2) — invariant broken"
        )
    return np.cumprod(factors)


def reject_anytime(d: ArrayLike, alpha: float = 0.05, c: float = WSR_REFERENCE_CLIP) -> bool:
    """True if the one-sided lower test rejects H0 'skill<=0' at any time (K_t >= 1/alpha)."""
    u = rescale(d)
    k = capital_process(u, c=c)
    return bool(np.any(k >= 1.0 / alpha))


def first_rejection_index(
    d: ArrayLike, alpha: float = 0.05, c: float = WSR_REFERENCE_CLIP
) -> int | None:
    """Index (0-based) of the first game at which K_t >= 1/alpha, else None."""
    u = rescale(d)
    k = capital_process(u, c=c)
    hits = np.flatnonzero(k >= 1.0 / alpha)
    return int(hits[0]) if hits.size else None
