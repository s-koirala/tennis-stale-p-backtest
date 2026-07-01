"""Non-i.i.d.-adjusted game-win map g(.) evaluated at the 0-0 game state (Phase 2).

Primary source for the i.i.d. closed form: O'Malley 2008, "Probability Formulas and
Statistical Analysis in Tennis", JQAS 4(2) art.15, doi:10.2202/1559-0410.1100.

Sign discipline: g is evaluated ONLY at 0-0, so the important-point (break-point)
heterogeneity term is zero by construction. The correction enters as a FREE-SIGN,
unconditional whole-game calibration delta(p) = g_iid(p) - g(p) fitted out-of-fold
(method analogue Montagna, Orani & Argiento 2019/2021, doi:10.1007/s10260-020-00535-5).
No one-sided delta >= 0 prior is imposed — the net 0-0 deflation is an empirical question.
"""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray


def win_from_deuce(p: ArrayLike) -> NDArray[np.float64]:
    """Conditional probability the server wins from deuce under i.i.d. play.

    P(win from deuce) = p^2 / (p^2 + q^2), q = 1 - p  (O'Malley 2008 deuce term). On p in [0,1] the
    denominator p^2+q^2 has minimum 0.5 (at p=0.5) and never vanishes, so plain division is safe.
    """
    p = np.asarray(p, dtype=np.float64)
    q = 1.0 - p
    return (p * p) / (p * p + q * q)


def g_iid(p: ArrayLike) -> NDArray[np.float64]:
    """I.i.d. probability the server holds a game from 0-0 given per-point serve prob p.

        g_iid(p) = p^4 * (15 - 4p - 10 p^2/(p^2 + q^2)),  q = 1 - p.

    Verified boundary: g_iid(0.5) = 0.5 exactly; g_iid is strictly increasing on (0,1),
    g_iid(0)=0, g_iid(1)=1 (O'Malley 2008, closed form). The result is clipped to [0,1] to absorb
    IEEE-754 overshoot of ~2e-15 near p->1 (the raw form can return 1+eps), so a valid probability
    always propagates into Brier/Kelly downstream.
    """
    p = np.asarray(p, dtype=np.float64)
    if np.any((p < 0.0) | (p > 1.0)):
        raise ValueError("p must lie in [0, 1]")
    q = 1.0 - p
    deuce = (p * p) / (p * p + q * q)
    return np.clip(p**4 * (15.0 - 4.0 * p - 10.0 * deuce), 0.0, 1.0)


def g_calibrated(p: ArrayLike, delta: NDArray[np.float64] | None = None) -> NDArray[np.float64]:
    """Calibrated hold map g(p) = g_iid(p) - delta(p), delta free-sign.

    `delta` is the fitted per-point correction evaluated at the same `p` grid; when None the
    map is the raw i.i.d. form (delta == 0). The fitted delta object and its CI are produced
    out-of-fold by the calibration routine (P2/P4); this function only composes them. The
    result is clipped to [0, 1] because a hold probability must be a valid probability.
    """
    base = g_iid(p)
    if delta is None:
        return base
    delta = np.asarray(delta, dtype=np.float64)
    return np.clip(base - delta, 0.0, 1.0)
