"""No-look-ahead empirical-Bayes / shrinkage estimator of the favorite's per-point serve
probability p_hat_t (Phase 1, test-design §2).

    p_hat_t = (kappa * p_0 + w_t) / (kappa + n_t)

a Beta-Binomial posterior mean with prior pseudo-count kappa and prior mean p_0 (raw count
w_t in the numerator so the prior is applied exactly once). Structurally identical to the
Efron & Morris 1975 baseball shrinkage (doi:10.1080/01621459.1975.10479864): few early
Bernoulli serve trials, a population prior, regression-to-the-mean to be tamed.

kappa is NOT hand-set. It is selected by empirical-Bayes marginal-likelihood maximisation of
the Beta-Binomial dispersion over TRAINING folds (method-of-moments seed -> MLE refine),
cross-checked by a walk-forward CV grid on out-of-fold next-point-serve log-loss; the two
must agree (disagreement is a flag). Every quantity is a function of the information set I_t
only: p_0 is frozen pre-match, kappa is fitted on strictly earlier folds, (w_t, n_t) are
completed-point tallies.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import optimize, special


def p_hat_t(
    w_t: ArrayLike, n_t: ArrayLike, p_0: ArrayLike, kappa: float
) -> NDArray[np.float64]:
    """Shrunk per-point serve probability. w_t serve points won, n_t serve points played."""
    if kappa <= 0:
        raise ValueError("kappa must be positive (a prior pseudo-count)")
    w_t = np.asarray(w_t, dtype=np.float64)
    n_t = np.asarray(n_t, dtype=np.float64)
    p_0 = np.asarray(p_0, dtype=np.float64)
    if np.any(w_t > n_t) or np.any(w_t < 0):
        raise ValueError("require 0 <= w_t <= n_t")
    return (kappa * p_0 + w_t) / (kappa + n_t)


def _neg_beta_binom_marglik(log_kappa: float, w: NDArray, n: NDArray, p0: NDArray) -> float:
    """Negative Beta-Binomial marginal log-likelihood at prior mean p0, dispersion kappa.

    Beta(alpha=kappa*p0, beta=kappa*(1-p0)) prior; per match the marginal of w|n integrates the
    Binomial over the Beta, giving the Beta-Binomial. p0 is the (frozen, per-match) prior mean,
    so alpha/beta vary by match but share the single dispersion kappa that is being fit.
    """
    kappa = np.exp(log_kappa)
    a = kappa * p0
    b = kappa * (1.0 - p0)
    ll = (
        special.gammaln(n + 1) - special.gammaln(w + 1) - special.gammaln(n - w + 1)
        + special.betaln(w + a, n - w + b) - special.betaln(a, b)
    )
    return -float(np.sum(ll))


@dataclass(frozen=True)
class KappaFit:
    kappa_eb: float          # empirical-Bayes marginal-likelihood estimate
    kappa_cv: float | None   # walk-forward CV log-loss estimate (cross-check)
    agree: bool | None       # |log2(kappa_eb/kappa_cv)| < 1  (within a factor of 2)


def fit_kappa_eb(
    w: ArrayLike, n: ArrayLike, p_0: ArrayLike, bounds: tuple[float, float] = (1.0, 1e5)
) -> float:
    """Empirical-Bayes kappa by maximising the Beta-Binomial marginal likelihood on TRAINING
    data only. `w, n, p_0` are per-training-observation serve tallies and frozen priors.

    `bounds` is the optimizer search box for the prior pseudo-count, not a fitted value:
    kappa in [1, 1e5] spans a ~1-point-weak prior up to an effectively-fixed prior (1e5 pseudo
    serve points >> any match's completed points), covering the plausible serve-rate dispersion.
    A boundary optimum means the plausible range is mis-specified and the EB estimate is not
    interior/reliable, so it is raised as a fit-diagnostic rather than silently returned.
    """
    w = np.asarray(w, dtype=np.float64)
    n = np.asarray(n, dtype=np.float64)
    p0 = np.asarray(p_0, dtype=np.float64)
    if np.any(w < 0) or np.any(w > n):
        raise ValueError("require 0 <= w <= n")
    lo, hi = np.log(bounds[0]), np.log(bounds[1])
    res = optimize.minimize_scalar(
        _neg_beta_binom_marglik, bounds=(lo, hi), args=(w, n, p0), method="bounded"
    )
    if not res.success:
        raise RuntimeError(f"EB kappa optimisation failed: {res.message}")
    kappa = float(np.exp(res.x))
    if not bounds[0] * 1.001 < kappa < bounds[1] * 0.999:
        raise RuntimeError(
            f"EB kappa {kappa:.3g} hit the search boundary {bounds}; widen bounds / re-specify"
        )
    return kappa
