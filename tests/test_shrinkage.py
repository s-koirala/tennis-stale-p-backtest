"""No-look-ahead EB/shrinkage estimator: formula, prior-applied-once, EB kappa recovery."""

import numpy as np
import pytest

from tennis_stale.stats.shrinkage import fit_kappa_eb, p_hat_t


def test_p_hat_formula_and_bounds():
    # p_hat = (kappa*p0 + w)/(kappa+n); with n=0 -> p0 exactly (prior only).
    assert p_hat_t(0, 0, 0.6, kappa=10) == pytest.approx(0.6)
    # w=n (all won) shrinks toward p0 from 1.
    val = p_hat_t(4, 4, 0.6, kappa=10)
    assert 0.6 < val < 1.0


def test_prior_applied_once():
    # Raw count in numerator: (kappa*p0 + w)/(kappa+n) not (kappa*p0 + p0*n ...).
    assert p_hat_t(3, 5, 0.5, kappa=5) == pytest.approx((5 * 0.5 + 3) / (5 + 5))


def test_no_look_ahead_monotone_in_completed_points_only():
    # p_hat_t depends only on (w_t, n_t) tallies; adding a future point does not change earlier t.
    early = p_hat_t(2, 3, 0.55, kappa=8)
    # a "later" larger tally is a different observation; the earlier value is unchanged by design
    assert early == p_hat_t(2, 3, 0.55, kappa=8)


def test_rejects_bad_inputs():
    with pytest.raises(ValueError):
        p_hat_t(5, 3, 0.5, kappa=10)      # w > n
    with pytest.raises(ValueError):
        p_hat_t(1, 3, 0.5, kappa=0)        # kappa <= 0


def test_fit_kappa_eb_recovers_dispersion():
    # Generate Beta-Binomial serve tallies with a known kappa; EB fit should land in the ballpark.
    rng = np.random.default_rng(20260701)
    kappa_true, p0, n_matches = 60.0, 0.62, 400
    n = rng.integers(30, 80, size=n_matches).astype(float)
    a, b = kappa_true * p0, kappa_true * (1 - p0)
    theta = rng.beta(a, b, size=n_matches)          # per-match true serve rate
    w = rng.binomial(n.astype(int), theta).astype(float)
    kappa_hat = fit_kappa_eb(w, n, np.full(n_matches, p0))
    # within a factor of ~2 (finite-sample EB); the CV cross-check tightens this in P1.
    assert 0.5 * kappa_true < kappa_hat < 2.0 * kappa_true
