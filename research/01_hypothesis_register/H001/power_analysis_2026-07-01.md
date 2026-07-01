---
title: Power analysis — H001
date: 2026-07-01
hypothesis_id: H001
type: power_analysis
---

# Power analysis for H001

Pre-data, design-time. Retrospective/observed power is forbidden (Hoenig & Heisey 2001,
doi:10.1198/000313001300339897). Runs AFTER pre-registration, BEFORE validate-data.

## Pre-registered parameters

| Param | Value | Source |
|---|---|---|
| Effect of interest (MDE) | favorite 0-0 hold lift **0.8126 → 0.8346** (+2.2pp), from a **+1.3pp per-point serve signal** propagated through `g_iid` at a representative favorite serve prob `p_0=0.64`  # justify: smallest scientifically-meaningful resolution; the serve-signal magnitude is the small i.i.d.-deviation regime the stale-`p` literature deems plausible (Klaassen & Magnus 2001), and the hold lift is its exact `g`-map image, not an assumed hold number | design.md §1 (H1 resolution), g_iid |
| Alpha | 0.05  # justify: pre-registered FWE level | design.md §8 |
| Power target | 0.80  # justify: conventional, pre-registered | design.md §8 |
| Test type | two-proportion z (Cohen's h), one-sided "larger" | design.md §5 (resolution over `g(p_0)`) |

## Method

`statsmodels.stats.proportion.proportion_effectsize(p_hi, p_baseline)` → Cohen's h (Cohen 1988 §6.2),
then `statsmodels.stats.power.NormalIndPower().solve_power(effect_size=h, alpha=0.05, power=0.80,
alternative='larger')`. The MDE is derived from the fair-value map's sensitivity: `dg/dp ≈ 2` near a
favorite operating point, so a literature-plausible +1.3pp serve signal maps to a +2.2pp hold lift —
the effect is the `g`-image of the signal, satisfying the no-magic-number rule.

## Required n (point estimate)

At the registered MDE (hold 0.8126 → 0.8346, Cohen's h = 0.0576), **n ≈ 3,723 per cell**
(high-signal favorite 0-0 games vs the baseline cell) — **≈ 7,445 favorite 0-0 games balanced**, at
α = 0.05 and power 0.80, one-sided.

## Sensitivity grid

| Serve signal (pp) | Hold_hi | Cohen's h | Required n / cell |
|---|---|---|---|
| 0.65 (50% MDE) | 0.8238 | 0.0290 | 14,728 |
| 0.97 (75% MDE) | 0.8292 | 0.0433 | 6,581 |
| **1.30 (MDE)** | **0.8346** | **0.0576** | **3,723** |
| 1.95 (150% MDE) | 0.8450 | 0.0860 | 1,673 |
| 2.60 (200% MDE) | 0.8550 | 0.1140 | 952 |

Required n falls steeply in the effect size: a 2× larger signal needs ~4× fewer games.

## Disposition

- The high-signal cell count on the **re-scoped Match Charting Project substrate** is **unknown until
  `validate-data`** (post-clone). The MCP point files hold thousands of charted ATP/WTA matches, but
  the **large-positive-`s_t`** cell is a small fraction of all favorite 0-0 games, so reaching
  ~3,723 high-signal games is the binding question.
- **If realized high-signal n ≥ 3,723 at the registered MDE:** proceed to the calibration/resolution
  gate.
- **If realized n < 3,723:** archive H001 as **underpowered** (design.md §10), or re-scope the MDE
  upward with a **new HID** (do not relax post-hoc on this HID).
- This is a **conservative** framing: the anytime-valid monitor (WSR e-process) and the full
  reliability-curve regression use more of the sample than the two-cell contrast, so the two-proportion
  n is an upper bound on what the resolution gate strictly needs.

## References
- Cohen, J. (1988). *Statistical Power Analysis for the Behavioral Sciences*, 2nd ed. ISBN 978-0805802832.
- Hoenig, J. M., & Heisey, D. M. (2001). "The Abuse of Power." *Am Stat* 55(1):19-24. doi:10.1198/000313001300339897.
- statsmodels.stats.power / statsmodels.stats.proportion.

## Reproducibility
ReproLog: `logs/repro_log_<run_id>.json` (phase=validation; hypothesis_id=H001;
config_resolved_sha256 = SHA of this file).
