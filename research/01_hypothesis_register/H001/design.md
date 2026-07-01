---
name: H001 — Stale in-play p mispricing in elite tennis (favorite's 0-0 service-game hold)
description: Pre-registered design doc for hypothesis H001
type: project
hypothesis_id: H001
tier: primary
status: designed
owner: skoir
created: 2026-07-01
citations: 10.1198/016214501753168217, 10.2202/1559-0410.1100, 10.1080/01621459.1975.10479864, 10.1175/1520-0450(1973)012<0595:ANVPOT>2.0.CO;2, 10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2, 10.1287/deca.2013.0271, 10.1142/7598, 10.1081/ETC-120028836, 10.1093/jrsssb/qkad009
external_doi: null
---

# H001 — Stale in-play `p` mispricing in elite tennis (favorite's 0-0 service-game hold)

Pre-registration record for H001. Frozen at `designed`; any change after freeze requires a new HID.
This design supersedes the pre-freeze **UNVERIFIED / pre-freeze-blocking** flags in
[plan_phased-implementation](../../../docs/plan/plan_phased-implementation_2026-06-30.md) and
[research_test-design](../../../docs/research/research_test-design_2026-06-30.md): blockers B1–B5
are resolved and adversarially verified in
[audit_trail_pre-freeze-blockers](../../../docs/audits/audit_trail_pre-freeze-blockers_2026-07-01.md).

**Data-sourcing reality baked in at freeze (2026-07-01, empirically verified this session).** The
plan's designated offline primary substrate — Sackmann `tennis_slam_pointbypoint`, `tennis_atp`,
`tennis_wta` — returns HTTP 404 at every path (the `JeffSackmann` account exposes only
`tennis_MatchChartingProject`, `public_repos==1`). Per the Phase-0 kill criterion this is a
halt-and-re-scope trigger. The re-scoped substrate is the **Match Charting Project point-by-point
files** (pinned commit `2c59eef194967e688b69e73df344184a06322cd8`, snapshot 2026-05-25) with a
documented **coverage-bias caveat** (volunteer-charted matches, non-systematic — the population is
"charted favorite 0-0 games", not all elite main-draw games) and **`p_0` reconstructed within-repo**
(leave-one-match-out player serve aggregates) because the ranking/aggregate sources are gone.

## 1. Hypothesis

- **H0 (primary, price-free):** the calibrated fair-value map `g(p̂_t^stats)` has **no positive
  resolution** over the opening line `g(p_0)` on realized favorite 0-0 service-game holds —
  Brier skill score `BSS = 1 − B(g(p̂_t))/B(g(p_0)) ≤ 0`, and/or the reliability slope departs 1.
- **H1 (primary):** `g(p̂_t^stats)` is **well-calibrated** (reliability slope CI covers 1, intercept
  covers 0) **and** has **strictly positive** Brier skill over `g(p_0)` (`BSS > 0`, Murphy-1973
  resolution term positive), with the family-wise SPA/RC p-value `< α` at frozen `K` and the
  selection-adjusted skill-differential CI lower bound `> 0`.
- **H1 (precondition, Phase-1 gate):** in `E[p_rom | s_t] = p_0 + β·s_t` (walk-forward), the
  out-of-fold incremental predictive value of the shrunk `p̂_t^stats` over `p_0` for rest-of-match
  serve outcome has a **dependence-matched CI strictly excluding 0** (`β > 0`).
- **Mechanism:** the market's in-play `p_t` is anchored to `p_0` and lags a favorite demonstrably
  outperforming their prior on early serve stats; expressed cleanly on the **0-0 service-game hold**
  so the break-point important-point term is **zero by construction** (sign discipline). Stale-`p`
  (a level error in `p`) and break-point heterogeneity (a state-conditional i.i.d. departure) are
  orthogonal; only the former is in scope.
- **Primary citations:** Klaassen & Magnus 2001 (doi:10.1198/016214501753168217, i.i.d. failure /
  break-point direction); O'Malley 2008 (doi:10.2202/1559-0410.1100, game-hold closed form);
  Efron & Morris 1975 (JASA 70(350):311-319, doi:10.1080/01621459.1975.10479864, shrinkage); Murphy 1973
  (doi:10.1175/1520-0450(1973)012<0595:ANVPOT>2.0.CO;2) and Brier 1950
  (doi:10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2, resolution/decomposition).

## 2. Universe and sample period

- **Instruments:** favorite's **service-game hold entered at 0-0** in elite ATP/WTA singles matches
  present in the Match Charting Project (re-scoped substrate). Non-elite tours out of scope.
- **Frequency:** point-by-point; one **0-0 service-game hold** per favorite-service-game is the unit
  of the calibration/resolution sample (shadow-logged for EVERY favorite 0-0 game, bet or not).
- **Session(s):** all charted surfaces/tours; partitions {pooled, hard, clay, grass, ATP, WTA} are a
  registered family axis. Roland Garros ball-tracking fields encoded as structured missingness (not
  MCAR) where used.
- **Train / Validation / Test:** **walk-forward, expanding origin**, ordered by match date; never
  k-fold. Exact fold boundaries fixed by calendar (tournament-week/day blocks); the resampling and
  bootstrap unit is a **calendar block**, not a single game.
- **Roll-handling note:** time-decayed (exponentially-weighted) calibration to absorb serve-regime
  non-stationarity; non-stationarity diagnostic reported.

## 3. Features

- **`p_hat_t_stats@0.0.1`** — no-look-ahead EB/shrinkage per-point serve prob
  `p̂_t = (κ·p_0 + w_t)/(κ + n_t)` ([stats/shrinkage.py](../../../src/tennis_stale/stats/shrinkage.py)).
  `κ` selected by EB marginal-likelihood on training folds, walk-forward-CV cross-checked (agreement
  required). Every quantity a function of `I_t` only.
- **`p_0@0.0.1`** — pre-match-implied per-point serve prob. Canonical source (price-implied) is
  unavailable historically; **re-scoped to rating/aggregate-implied via leave-one-match-out player
  serve aggregates computed within the MCP substrate**, with the opponent-rate pinned from an
  independent prior and the Phase-1 **identifiability gate** suppressing entries where `sign(s_t)` is
  not robust.
- **`s_t = p̂_t − p_0@0.0.1`** — the signal.
- Point-in-time (`pit-canary`) leakage gate must pass before any scored result (Phase-4, TEST first).

## 4. Label construction

Not triple-barrier (this is a probability-calibration design, not a directional-trade ML label).

- **Label:** realized **0-0 service-game hold** (Bernoulli: 1 = favorite holds the game entered at
  0-0, else 0). Observed directly from the point stream.
- **Forecast under test:** `q̂ = g(p̂_t^stats)` (Phase-2), with propagated CI.
- **Benchmark:** `g(p_0)` (opening line). Primary object = **paired per-game Brier-skill differential**
  `d = B(g(p_0)) − B(g(p̂_t)) ∈ [−1,1]`.

## 5. Estimator

- **Model class:** (i) EB shrinkage `p̂_t` (§3); (ii) O'Malley i.i.d. hold map
  `g_iid(p)=p⁴(15−4p−10p²/(p²+q²))` ([model/game.py](../../../src/tennis_stale/model/game.py),
  verified `g_iid(0.5)=0.5`); (iii) free-sign whole-game calibration `g(p)=g_iid(p)−δ(p)`, `δ` sign
  **unrestricted** (no monotone-deflation prior).
- **Hyperparameter grid (registered family, [config/multipletest_family.yaml](../../../config/multipletest_family.yaml)):**
  calibration_method ∈ {isotonic_logistic, spline_natural_cubic_df4, platt_logistic};
  margin_m quantile level ∈ {0.50,0.60,0.70,0.80,0.90}; surface_tour_partition ∈
  {pooled,hard,clay,grass,atp,wta}; kelly_lambda_rule ∈ {flat_baseline, uncertainty_adjusted_fractional};
  price_anchor_source (conditional, CLV-only) ∈ {none_paper, kalshi_games_total, us_sportsbook_next_game}.
  **δ calibration analogue:** Montagna, Orani & Argiento 2021 (online 2020) (Stat. Methods Appl. 30(2):573-604, doi:10.1007/s10260-020-00535-5).
- **Search protocol:** walk-forward CV, expanding origin; selection nested inside folds; `κ` by EB
  marginal-likelihood; `m*`, base-fraction `f` by out-of-fold Brier-skill objective.
- **Loss / metric:** primary = paired Brier-skill differential over `g(p_0)` (Murphy 1973
  decomposition); reliability slope/intercept. Secondary = post-cost CLV (prospective only).

## 6. Splitter

- **Splitter choice:** purged walk-forward (expanding origin); k-fold prohibited.
- **`embargo` selection:** data-driven — max(residual PACF horizon, Politis–White 2004 automatic
  block length **doi:10.1081/ETC-120028836** with the 2009 correction **doi:10.1080/07474930802459016**).
- **`purge`:** ≥ max rest-of-match label horizon (whole-match, since `p_rom` spans the remainder).
- **Resampling unit:** **calendar block** (tournament-day) via the stationary bootstrap (Politis &
  Romano 1994, doi:10.1080/01621459.1994.10476870), inheriting contemporaneous cross-sectional
  dependence; Driscoll & Kraay 1998 (doi:10.1162/003465398557825) SEs for cross-match correlation;
  Newey–West 1994 (doi:10.2307/2297912) data-dependent bandwidth for the single-series component.

## 7. Cost model

- **`cost_model_id`:** `session_configurable_friction_v0` — venue-dependent (no single fixed
  exchange). `c_breakeven` = deterministic function of anchor commission/vig, half-spread at size,
  and a latency/suspension allowance for a manual click; per-session config with pinned defaults,
  each parameter carrying a documented value.
- **Commission schedule source:** Betfair Expert Fee bands (0/20/40% at £25k/£100k, launched
  2025-01-06) as one parametric anchor; sportsbook vig as another. **Note:** offline primary verdict
  is **price-free**; the cost model binds only the secondary/prospective CLV path.
- **Slippage model version:** `manual_click_v0` (post-signal quote-move distribution, back-of-queue,
  in-play suspension) — fit prospectively; not used offline.

## 8. Gate thresholds

- **`alpha` (family-wise level): 0.05**  # justify: pre-registered FWE level, frozen in this design
  SHA and in config/multipletest_family.yaml; the statistical work is done by the SPA/RC correction
  at K, not by a per-test threshold (test-design §7).
- **Family cardinality `K`:** primary Brier-skill `K = 90` (calibration_method × margin × partition);
  secondary CLV `K = 540` (all five axes). Frozen.
- **Calibration pass:** reliability slope anytime-valid CI covers 1 AND intercept CI covers 0.
- **Resolution pass:** Brier skill of `g(p̂_t)` over `g(p_0)` strictly `> 0` (Murphy resolution term
  positive); family-wise SPA/RC p `< α` at `K_primary`; selection-adjusted skill-differential CI
  lower bound `> 0`.
- **Anytime-valid monitor (B3, pinned):** paired differential `d∈[−1,1]` rescaled `u=(d+1)/2∈[0,1]`;
  WSR 2024 betting capital process `K_t(1/2)=∏(1+λ_i(u_i−1/2))` (doi:10.1093/jrsssb/qkad009), aGRAPA
  predictable fraction, clip `c<2` data-selected; validity condition = predictable-mean null
  `E[u_i|F_{i-1}]≤1/2`. Framework: Howard et al. 2021 (doi:10.1214/20-AOS1991), Grünwald et al. 2024
  (doi:10.1093/jrsssb/qkae011). **BLOCKING unit tests before any real-data run:** (i) no-skill-null
  size correctness under calendar-block dependence (sequential rejection ≤ α at every stopping time);
  (ii) coverage under optional stopping. iid baseline of (i) implemented+passing
  ([tests/test_eprocess_size.py](../../../tests/test_eprocess_size.py)); calendar-block-dependence
  variant is the Phase-4 gate.
- **Power target: 0.80**  # justify: conventional; required-n computed pre-data (power_analysis).

## 9. Stopping rule

- **Stop criterion:** offline — fixed by the walk-forward schedule over the entire re-scoped
  substrate (all charted favorite 0-0 games); no "train until skill crosses X". Prospective (P5) —
  anytime-valid, stop is optional-stopping-valid by construction.
- **Max folds:** every calendar block in the substrate (expanding origin); fixed at data extent.
- **Max wall-clock budget:** offline gate is a single deterministic pass; no budget knob.

## 10. Decision rule

- **If primary gate passes (calibration + resolution + SPA/RC + selection-adjusted CI):** the
  price-free H1 is supported → ship the advisory tool over the validated `g`; promote `λ_t` only as
  the **secondary** prospective CLV e-process confirms (never on P&L).
- **If calibration holds but resolution ≤ 0, or SPA/RC p ≥ α, or selection-adjusted CI lower ≤ 0:**
  reject H1 on price-free evidence (the `p_0` anchor is near-optimal, not stale) → **shelve**.
- **If precondition gate (β CI overlaps 0) fails:** reject H1 before any calibration spend.
- **If leakage canary does not dominate:** halt and fix; no result reported off a leaking pipeline.
- **If realized n < required n at the registered effect (power):** archive underpowered / re-scope.
- **Honest-not-tradable branch:** if `g` calibrates+resolves but no accessible venue offers a
  placeable single-game edge → ship as validated advisory / research artifact; make no betting-edge
  claim; do not raise `λ_t`.

## 11. Reproducibility commitments

- **git HEAD (at run):** auto-populated (ReproLog `git_head`).
- **Environment freeze SHA (64-hex):** auto-populated (`pip_freeze_sha256`; `importlib.metadata`
  enumeration, pip-independent). Env: `uv`-pinned, Python **3.11.9**, `pyproject.toml`+`uv.lock`
  committed; BLAS = OpenBLAS via resolved numpy/scipy wheels; `pyarrow` pinned canonical-parquet.
- **RNG seed: 20260701**  # justify: root seed = pre-registration ISO date YYYYMMDD; the single
  no-magic-number exemption; spawned to child streams by fixed named-stage ordering
  (config/multipletest_family.yaml `seed_derivation`); do not modify post-hoc.
- **Dataset checksums (frozen at pre-reg):** pending first authorised substrate acquisition
  (`substrate=mcp`); canonicalised SHA-256 of the MCP point files at pinned commit
  `2c59eef194967e688b69e73df344184a06322cd8`. Until then no scored result runs (Phase-0 halt stands).
- **ReproLog path:** `logs/repro_log_<run_id>.json`; schema `config/reprolog.schema.json`
  (13-field core + P5 live/replay fields), whose own SHA-256 is logged as `schema_sha256`.
- **model_hash:** SHA-256 of the canonical fitted bundle `{κ, δ(p), de-vig, m*, f*}` + code commit.
- **Design.md SHA at freeze:** recorded in the freeze ReproLog `config_resolved_sha256`.

## Position sizing (P3, blocker B1 resolved — estimation-adjusted fractional Kelly)

Stake `= λ(Var(q̂))·f·f_full`, `λ = σ²/(σ²+Var(q̂)) = 1/(1+Var(q̂)/σ²)` ∈ (0,1], strictly decreasing
in `Var(q̂)`, `λ→1` as `Var(q̂)→0` ([decision/sizing.py](../../../src/tennis_stale/decision/sizing.py)).
`Var(edge)=O²·Var(q̂)` (carry `κ=O²` if odds vary). The closed form is an **estimation-adjusted
rational-shrinkage EXTENSION of Baker & McHale 2013** (doi:10.1287/deca.2013.0271, validated on
tennis), **not** a verbatim published formula; `σ²_eff=σ²+Var(μ̂)` is a modeling **assumption**, not a
theorem. **Full Kelly excluded a priori** on the joint growth-vs-security (MacLean-Ziemba-Blazenko
1992, doi:10.1287/mnsc.38.11.1562) and estimation-error over-betting (Baker & McHale 2013) grounds;
base log-growth criterion MacLean-Thorp-Ziemba 2011 (doi:10.1142/7598, ISBN 978-981-4293-49-5). `σ²`
= bet outcome variance from odds; `Var(q̂)` = model posterior variance — neither hand-set.
**Simultaneous-match Kelly** for concurrent 0-0 games (joint log-wealth, correlation-aware).
Chopra & Ziemba 1993 (doi:10.3905/jpm.1993.409440): mean-error dominance justifies the edge-term
correction. Execution is **manual/advisory only**.
