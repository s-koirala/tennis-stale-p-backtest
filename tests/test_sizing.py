"""Decision layer: O_req, full/uncertainty-adjusted Kelly, dominance floor, simultaneous Kelly."""

import numpy as np
import pytest

from tennis_stale.decision.sizing import (
    dominance_floor,
    full_kelly_fraction,
    min_acceptable_odds,
    recommended_stake,
    simultaneous_kelly,
    uncertainty_shrinkage,
)


def test_min_acceptable_odds():
    # O_req = 1/(q*(1-c)); q=0.8, c=0 -> 1.25.
    assert min_acceptable_odds(0.8, 0.0) == pytest.approx(1.25)
    assert min_acceptable_odds(0.8, 0.05) == pytest.approx(1.0 / (0.8 * 0.95))


def test_full_kelly_fraction():
    # Fair coin-ish: q=0.6 at even money (O=2) -> f=(0.6*2-1)/(2-1)=0.2.
    assert full_kelly_fraction(0.6, 2.0) == pytest.approx(0.2)
    # No edge -> 0 (no bet).
    assert full_kelly_fraction(0.5, 2.0) == pytest.approx(0.0)
    assert full_kelly_fraction(0.4, 2.0) == 0.0


def test_uncertainty_shrinkage_properties():
    # lambda in (0,1], ->1 as var->0, strictly decreasing in var.
    assert uncertainty_shrinkage(0.0, 1.0) == pytest.approx(1.0)
    vals = uncertainty_shrinkage(np.array([0.0, 0.5, 1.0, 4.0]), np.full(4, 1.0))
    assert np.all((vals > 0) & (vals <= 1))
    assert np.all(np.diff(vals) < 0)


def test_uncertainty_shrinkage_degenerate_corner():
    # lambda == 1 ONLY in the degenerate Var(q)=0 limit; any fitted posterior (Var>0) gives <1.
    assert uncertainty_shrinkage(0.0, 1.0) == 1.0
    assert uncertainty_shrinkage(1e-9, 1.0) < 1.0


def test_recommended_stake_below_full_kelly():
    # With var_q>0, stake = lambda*base*f_full < f_full.
    q, odds, var_q, sig2, base = 0.6, 2.0, 0.02, 0.24, 0.5
    stake = recommended_stake(q, odds, var_q, sig2, base)
    assert 0 < stake < full_kelly_fraction(q, odds)


def test_dominance_floor_unreachable_returns_none():
    # If q_hat(s) never clears the frictional threshold, floor is None (tradability constraint).
    def q_of_s(s):
        return 0.50 + 0.0 * s, 0.05      # flat, low q_hat, wide CI
    assert dominance_floor(q_of_s, g_p0=0.80, c_breakeven=0.03, margin=0.02) is None


def test_dominance_floor_solves_monotone():
    # q_hat rising in s eventually clears; floor is the crossing.
    def q_of_s(s):
        return 0.80 + s, 0.001
    floor = dominance_floor(q_of_s, g_p0=0.80, c_breakeven=0.0, margin=0.0, s_bounds=(0.0, 0.2))
    assert floor is not None and 0.0 <= floor <= 0.2


def test_simultaneous_kelly_budget_and_shrinkage():
    qs, Os = [0.6, 0.58], [2.0, 2.1]
    full = simultaneous_kelly(qs, Os, lam=1.0, max_total=1.0)
    half = simultaneous_kelly(qs, Os, lam=0.5, max_total=1.0)
    assert np.all(full >= 0) and full.sum() <= 1.0 + 1e-6
    assert np.allclose(half, 0.5 * full, atol=1e-6)     # lam scales the joint solution
