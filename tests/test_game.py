"""g_iid closed form verified against O'Malley 2008 boundary/monotonicity properties."""

import numpy as np
import pytest

from tennis_stale.model.game import g_calibrated, g_iid, win_from_deuce


def test_g_iid_half_is_half():
    # Server with per-point p=0.5 holds a game from 0-0 with probability exactly 0.5.
    assert g_iid(0.5) == pytest.approx(0.5, abs=1e-12)


def test_g_iid_boundaries():
    assert g_iid(0.0) == pytest.approx(0.0, abs=1e-12)
    assert g_iid(1.0) == pytest.approx(1.0, abs=1e-12)


def test_g_iid_strictly_increasing():
    p = np.linspace(0.01, 0.99, 99)
    g = g_iid(p)
    assert np.all(np.diff(g) > 0)
    assert np.all((g >= 0) & (g <= 1))


def test_deuce_term():
    assert win_from_deuce(0.5) == pytest.approx(0.5, abs=1e-12)
    # p=0.6: 0.36/(0.36+0.16) = 0.6923...
    assert win_from_deuce(0.6) == pytest.approx(0.36 / 0.52, abs=1e-12)


def test_g_iid_favorite_holds_more():
    # A 0.65-server holds well above 0.5; a 0.40-server holds well below.
    assert g_iid(0.65) > 0.8
    assert g_iid(0.40) < 0.30       # g_iid(0.40) = 0.264


def test_g_calibrated_clips_and_composes():
    p = np.array([0.6, 0.7])
    base = g_iid(p)
    # zero delta -> identity
    assert np.allclose(g_calibrated(p, None), base)
    # large positive delta clips at 0
    assert np.all(g_calibrated(p, np.array([2.0, 2.0])) == 0.0)


def test_g_iid_rejects_out_of_range():
    with pytest.raises(ValueError):
        g_iid(1.5)
