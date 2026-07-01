# Scope & Hypothesis — Stale In-Play p Mispricing in Elite Tennis

Revised 2026-07-01: primary deliverable repositioned to a manual real-time human-in-the-loop decision-support tool; primary verdict is now price-free calibration + resolution with prospective manual CLV secondary; execution is manual-only; added the real-time point-by-point stat-feed binding constraint; Kalshi and offshore exchanges recorded as evaluated-and-excluded / US-inaccessible.

Date: 2026-06-30 (revised 2026-07-01)
Status: design (pre-data, pre-registration pending)
Applicable rules: `rules/quant-project.md` (cwd matches `**/*backtest*/**`)

## 1. Refined hypothesis (H1)

**Tradeable object:** the favorite's **hold of a single service game entered at 0–0** — a service-game unit, not a match. In a match where a pre-match favorite is **demonstrably outperforming their pre-match prior on in-game serve/return statistics early in the match**, the live serve-win probability `p_t` embedded in the bookmaker/exchange price **lags** the realized in-game evidence (anchored to the pre-match prior), so conditional in-play prices on the favorite's **service-game hold from 0–0** are transiently **too long** (favorite under-priced), yielding positive expected value net of frictions.

Entering at 0–0 is deliberate: with the game score at love-all, the break-point important-point heterogeneity term (§2) is **zero by construction**, so the mis-signed within-game deficit correction never enters. Within-game break-point-deficit bets remain mis-signed and out of scope (§5).

Formal signal:

> `s_t = p̂_t^stats − p_0`, where `p̂_t^stats` is a no-look-ahead estimate of the favorite's per-point serve-win probability from in-game statistics observed up to time `t`, and `p_0` is the pre-match-implied per-point serve-win probability. H1 predicts that market-implied game-hold probability `π_t^mkt` satisfies `π_t^mkt < g(p̂_t^stats)` when `s_t` is large and positive, where `g(·)` is the (non-i.i.d.-adjusted) game-win map evaluated at a 0–0 game state.

## 1a. Primary deliverable — manual real-time decision-support tool

The primary deliverable is a **real-time, human-in-the-loop decision-support tool** (dashboard + notification), advisory only. It:

- ingests live in-game serve/return statistics and player context (favoritism enters via `p_0`; head-to-head / history is **display context only, not a model input** unless it earns weight empirically);
- computes fair value `q̂ = g(p̂_t^stats)` with a confidence interval;
- outputs the required minimum odds `O_req`, the inverse minimum-dominance floor `s_t*`, and a stake given **bankroll** and **user-input (manually entered)** odds via **uncertainty-adjusted fractional Kelly** (`λ < 1`, shrinking in the variance of `q̂`; simultaneous-match Kelly for concurrent games; full Kelly excluded);
- `λ_t` rises only as calibration and CLV are **confirmed by evidence** (§6), never in response to recent P&L.

**Execution is manual only.** No auto-betting; the human places any wager. The price side is user-input odds at decision time (§7 venue survey); there is no automated price capture.

**Sequencing:** validate `g` **offline** on Sackmann point data (calibration/resolution gate, §6) **before** any live/manual use; the tool then refines a pre-validated model. The `p_0` identifiability gate and non-stationarity handling (time-decayed calibration) are retained.

## 2. Critical prior finding — sign discipline

A naive i.i.d. game model **overstates** a server's hold probability at **break points** because of important-point heterogeneity:

- Klaassen & Magnus 2001, JASA 96(454):500–509, [doi:10.1198/016214501753168217](https://doi.org/10.1198/016214501753168217): servers win fewer points than i.i.d. predicts at important points (including break points); effect larger for weaker players. This is the canonical primary source for the *direction* of break-point server under-performance.
- O'Malley 2008, JQAS 4(2) art.15, [doi:10.2202/1559-0410.1100](https://doi.org/10.2202/1559-0410.1100): derives the game/set/match probability formulas under i.i.d., then tests that assumption on 2007 Wimbledon men's-singles data (slide "Lack of homogeneity of points across game") and finds i.i.d. fails at break points — the break-point save rate is markedly below the other-game-stage rate (≈ 66.6%, 2,101/3,156). The exact break-point count/percentage/p-value triple is **not yet pinned and is not quoted as verified**: the previously transcribed "118/208 = 54.9%, p ≈ 0.0053" is internally inconsistent (118/208 = 56.73%, not 54.9%; the cited p reproduces neither a 118 nor a 114 numerator) and the earlier "primary-source-verified" claim is withdrawn pending a page-anchored reconciliation off the NESSIS 2007 deck (state the test and recompute p from the exact counts). The **direction** — break-point save < other-stage save — is robust and is consistent with Klaassen & Magnus 2001; only the precise statistic is deferred.

**Consequence:** "back the favored server while down a break point" is likely **mis-signed**. The viable edge — if any — is **stale match-level `p`**, expressed cleanly on a **service game from 0–0** (or by laying the opponent), **not** on a within-game point deficit. This distinction is load-bearing and must be preserved throughout.

## 3. The make-or-break empirical precondition

H1 is only viable if early in-game stat outperformance is **predictive of rest-of-match serve performance** rather than noise that regresses to the prior. If `p̂_t^stats` outperformance is largely sampling noise, there is no information for the market to be "stale" about and H1 collapses. Quantifying the predictive content of early in-game stats (signal vs regression-to-mean) is a Phase-1 gate.

## 4. Constraints (binding)

- No look-ahead; walk-forward CV only; time-ordered disjoint splits.
- Zero arbitrary thresholds: every tunable value justified by grid/CV/IC/bootstrap, documented with citation.
- Inference: Newey–West HAC (data-dependent bandwidth); bootstrap Sharpe CI (Opdyke 2007 / Lo 2002 single; Ledoit–Wolf 2008 pairwise); multiple-testing register (White 2000 Reality Check / Hansen 2005 SPA).
- Reproducibility envelope: RNG seed, dataset checksum, env capture, git HEAD, model hash.
- Evidence hierarchy enforced at every factual claim.
- **Execution is manual only** — the tool is advisory; no automated order placement, no automated price capture.
- **Real-time point-by-point stat feed (new binding constraint):** the live tool requires a point-by-point in-game serve/return feed with acceptable sourcing, latency, and terms-of-use. This is resolved in the Research phase alongside the price-venue question; live/manual use is gated on it.

## 5. Out of scope (this project)

- Live trading execution / capital deployment.
- Within-game break-point "value" bets (mis-signed per §2).
- Non-elite tours below ATP/WTA main draw and Grand Slam (data-quality and liquidity floors).

## 6. Validation and verdict

**Primary, price-free pass/fail (P1 beta precondition in scoring-rule form).** The tool is validated on the model `g(p̂_t)` itself, independent of any price tape:

1. **Calibration** of `g(p̂_t)` against realized 0–0 holds — reliability slope ≈ 1, intercept ≈ 0.
2. **Resolution beyond the opening line** `g(p_0)` — positive Brier skill score against the `g(p_0)` reference, via the Murphy 1973 decomposition ([doi:10.1175/1520-0450(1973)012<0595:ANVPOT>2.0.CO;2](https://doi.org/10.1175/1520-0450(1973)012%3C0595:ANVPOT%3E2.0.CO;2)).

Calibration is evaluated with time-decayed weighting to respect non-stationarity. This pass/fail is computable offline on Sackmann point data and gates all downstream (live) use.

**Secondary metric — realized post-cost CLV, captured prospectively.** Closing-line value net of all frictions remains the economic truth metric but is now **secondary** and **prospective only**: no historical per-service-game price tape exists (binding constraint — see §7), so CLV cannot be computed retrospectively and is accumulated forward from live/manual decisions. Realized Sharpe with bootstrap CI is tertiary.

**Continuous monitoring — anytime-valid inference.** Because calibration and CLV are monitored continuously as the prospective sample grows, use anytime-valid procedures (confidence sequences / e-values / test-martingales) rather than fixed-n tests, to control error under optional stopping: Howard, Ramdas, McAuliffe & Sekhon 2021 (uniform nonasymptotic confidence sequences), Waudby-Smith & Ramdas (betting-based confidence sequences), Grünwald, de Heide & Koolen (safe testing / e-values). *(Exact venues/years to be confirmed at cite-add time; do not treat the parenthetical attributions as page-verified.)* The Kelly fraction `λ_t` is raised only as calibration + CLV are confirmed by this evidence, never in response to recent P&L.

## 7. Price venue — evaluated options (Research-phase findings, 2026-07-01)

The tradeable object is a single service-game hold; the price side is **user-input odds at decision time** because a US-accessible, manually placeable, exchange-style single-service-game market is not reliably available. Venues surveyed:

- **Kalshi — evaluated and EXCLUDED.** Kalshi (CFTC-regulated DCM) does list per-game tennis contracts ("Set X Game Winner", "Games" category) and is the one genuinely US-legal exchange-style venue at game granularity, but its continuously-traded product line for the user's needs reduces to match-winner / tournament / games-margin expressions; the user rejects the match-level expression and there is no contract that cleanly maps to the favorite's 0–0 service-game hold as specified. Recorded as evaluated-and-excluded; do not build on it. (State carve-outs apply; per-game live liquidity depth was not primary-source-verified — HTTP 429.)
- **Polymarket — no per-service-game market.** A programmatic scan of 2,594 open tennis sub-markets (gamma API, 2026-07-01) found **zero** per-game/service-game winner markets; the finest granularity is set-level (Set 1/2/3 Winner) plus games-count totals and set handicaps. US access is only via the CFTC-regulated Polymarket US product (QCX LLC, launched 2025-12-03), full KYC, unavailable in ~11 states; UMA optimistic-oracle settlement latency (~2 h challenge window, 48–72 h disputes) further rules out fast per-game settlement. One secondary blog claiming a "game winner" market is contradicted by the live API and official docs and is treated as incorrect.
- **Offshore exchanges (Betfair / Smarkets / Matchbook / Betdaq) — market exists but US-inaccessible.** Betfair Exchange offers a genuine live "Next Game" winner + game-handicap market on a two-sided back/lay UI (exactly the excluded-from-history market), but hard-geoblocks all US IPs; the only US-facing Betfair exchange (NJ, 2016–2020) was horse-racing only and is closed. Smarkets/Matchbook/Betdaq all restrict US customers. Circumventing geoblocks violates ToU and is not a path.
- **US sportsbooks (Bet365 / DraftKings) — fallback price anchor only.** Live "next-game winner" and game O/U exist as single-price book odds (suspend/relock each point), geofenced to legal states; you take a price, you cannot post one. Usable only as an optional anchor for user-input odds, no look-ahead.

**Design consequence:** user-input hypothetical odds (paper/advisory), optionally anchored to an observed Kalshi or sportsbook price at time `t`, is the honest price side — not an assumed live placeable single-game exchange. This is consistent with the manual-only execution constraint (§4) and the prospective-CLV design (§6).

**Selection-bias control — shadow log.** For **every** favorite 0–0 service game in every monitored match (bet or not), shadow-log `q̂` versus the realized hold. This keeps the calibration/resolution sample unbiased and lets the entry rule be evaluated counterfactually.
