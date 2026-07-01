"""BLOCKING gate (B3 TEST-i, iid baseline): the WSR/aGRAPA e-process must control the anytime
type-I rate under a no-skill null. The calendar-block-dependence variant is the Phase-4 gate;
this iid baseline must pass first (a monitor that fails even iid size is unusable).
"""

import numpy as np

from tennis_stale.stats.eprocess import capital_process, first_rejection_index, rescale


# No-skill nulls E[d]=0, from mild to the least-favorable bounded configuration. Ville's inequality
# must bound the anytime rejection rate by alpha under ALL of them (F-1-6: the mild null alone is
# weak evidence of size). The calendar-block-DEPENDENCE variant is the separate Phase-4 gate.
def _null_mild(rng, n):
    return rng.uniform(-0.4, 0.4, size=n)          # u in [0.3,0.7]


def _null_uniform_full(rng, n):
    return rng.uniform(-1.0, 1.0, size=n)          # u in [0,1], full support


def _null_two_point(rng, n):
    return rng.choice([-1.0, 1.0], size=n)         # extremal ±1, worst bounded variance


def test_anytime_size_under_null():
    rng = np.random.default_rng(20260701)
    alpha, n, reps = 0.05, 300, 600
    for name, gen in (("mild", _null_mild), ("uniform", _null_uniform_full),
                      ("two_point", _null_two_point)):
        rejects = sum(
            first_rejection_index(gen(rng, n), alpha=alpha) is not None for _ in range(reps)
        )
        rate = rejects / reps
        assert rate <= alpha + 0.03, f"[{name}] anytime rejection {rate:.3f} exceeds alpha={alpha}"


def test_capital_process_positive_and_supermartingale_start():
    rng = np.random.default_rng(1)
    u = rescale(_null_mild(rng, 50))
    k = capital_process(u)
    assert np.all(k > 0)
    assert k.shape == u.shape


def test_detects_real_skill():
    # Positive-skill stream (E[d]>0) should eventually reject, confirming the test has power.
    rng = np.random.default_rng(7)
    d = rng.uniform(0.05, 0.45, size=500)   # strictly positive differential
    assert first_rejection_index(d, alpha=0.05) is not None
