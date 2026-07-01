# Audit Trail — Pre-Freeze Blocker Resolution (B1–B5)

Date: 2026-07-01
Method: parallel research + independent adversarial verification (Workflow `pre-freeze-blocker-resolution`, 10 agents). Every DOI/ISBN independently re-resolved on Crossref REST + doi.org 302 chains; each derivation re-checked line by line.
Status: **all five resolved — design freeze unblocked** (subject to the wording corrections recorded below).

These are the items the plan and test-design flagged **UNVERIFIED / pre-freeze-blocking**. They are now pinned with primary-source evidence; the frozen `design.md` cites the verified identifiers below.

---

## B1 — Kelly sizing (source pins + λ(Var(q̂)) derivation)

**Verified sources (all resolved on Crossref):**
- MacLean, Thorp & Ziemba (eds.) 2011, *The Kelly Capital Growth Investment Criterion: Theory and Practice*, World Scientific. **ISBN 978-981-4293-49-5** (print) / 978-981-4293-50-1 (e). **doi:10.1142/7598**. — log-growth Kelly base.
- Baker & McHale 2013, "Optimal Betting Under Parameter Uncertainty: Improving the Kelly Criterion," *Decision Analysis* 10(3):189–199. **doi:10.1287/deca.2013.0271**. — shrink-under-parameter-uncertainty; **abstract confirms bet size should shrink under estimation error, and the method is validated on tennis betting data** (directly on-point).
- Chopra & Ziemba 1993, "The Effect of Errors in Means, Variances, and Covariances on Optimal Portfolio Choice," *J. Portfolio Management* 19(2):6–11. **doi:10.3905/jpm.1993.409440**. — mean-error dominance (justifies correcting the edge/mean term).
- MacLean, Ziemba & Blazenko 1992, "Growth Versus Security in Dynamic Investment Analysis," *Management Science* 38(11):1562–1585. **doi:10.1287/mnsc.38.11.1562**. — growth-vs-security (justifies excluding full Kelly a priori).

**Derivation (sound, verified):** from the mean-variance Kelly optimum `f* ≈ μ/σ²` and an additive effective-variance inflation `σ²_eff = σ² + Var(μ̂)` with `Var(μ̂)=O²·Var(q̂)` (edge `= qO−1`),
`f_adj = f_Kelly · σ²/(σ²+Var(μ̂)) = f_Kelly/(1+Var(q̂)/σ²)`, so **λ = σ²/(σ²+Var(q̂)) = 1/(1+Var(q̂)/σ²)**, with `0<λ≤1`, `λ→1` as `Var(q̂)→0`, and `dλ/dVar(q̂)<0` strictly. Both required properties proven.

**Corrections to bake into design.md (from adversarial verdict):**
1. Label the closed form an **"estimation-adjusted fractional Kelly (rational-shrinkage form) — defensible EXTENSION of Baker & McHale 2013,"** not a verbatim published formula.
2. Label **Step 4 (`σ²_eff = σ²+Var(μ̂)`) an explicit modeling ASSUMPTION** (signal-to-noise attenuation ansatz), not a theorem; the exact predictive-Kelly shrinkage is posterior/utility-curvature dependent.
3. Carry **κ=O² explicitly** if odds vary across bets (do not silently absorb into σ²).
4. Full Kelly excluded a priori on the **joint** MacLean-Ziemba-Blazenko 1992 (security-dominated) + Baker-McHale 2013 (estimation-error over-betting) grounds.
5. σ² = the bet's outcome variance from odds; Var(q̂) = model posterior/predictive variance — neither hand-set (no-magic-number).

Implementation: [decision/sizing.py](../../src/tennis_stale/decision/sizing.py) `uncertainty_shrinkage` implements λ=σ²/(σ²+Var(q̂)) exactly.

## B2 — O'Malley break-point statistic (reconciliation)

Reconciled to a **self-consistent quadruple** (the research pass reported reading the NESSIS 2007 deck slide 15, Wimbledon 2007 men's singles; an independent re-fetch could NOT re-extract the figures from the compressed deck PDF — treat as a **grey-literature (tier-5) reconstruction**, existence confirmed, substance not independently re-verified):
**118/208 = 56.7% break-point save rate vs 2,101/3,156 = 66.6% at other game stages; unpooled two-proportion two-sided p = 0.0054** (the "unpooled" test is a best-fit reconstruction of the deck's unstated method; it reproduces the stated p≈0.0053 to 3 s.f.).
- The deck's displayed "0.549" is a **source mislabel** of 0.567; the reported p reproduces the **118** numerator under an unpooled two-proportion z-test (z=2.783, p=0.00539). The prior doc sentence that "p reproduces neither a 118 nor a 114 numerator" is **FALSE and must be removed**.
- Attribute the triple to the **NESSIS 2007 deck** (grey literature, nessis.org/nessis07/James_OMalley.pdf), **not** the peer-reviewed JQAS 4(2) article (paywalled; presence in the article text unverified).
- **Non-load-bearing:** g is evaluated only at 0-0, so the break-point term is zero by construction; the direction (K&M 2001, **doi:10.1198/016214501753168217**; O'Malley 2008, **doi:10.2202/1559-0410.1100** — both verified) is what the design relies on.

## B3 — e-process construction for the paired Brier-skill differential

**Pinned construction (i):** per favorite 0-0 game form `d_i = B(g(p_0)) − B(g(p̂_t)) ∈ [−1,1]`; affinely rescale `u_i=(d_i+1)/2 ∈ [0,1]`; null "skill ≤ 0" ⇔ "mean u ≤ 1/2"; WSR 2024 betting capital process `K_t(1/2)=∏(1+λ_i(u_i−1/2))` (one-sided lower, `λ_i∈[0,2)`), betting fraction **aGRAPA** `λ_i=clip((μ̂_{i-1}−1/2)/(σ̂²_{i-1}+(μ̂_{i-1}−1/2)²), 0, c)` with truncation `c<2` data-selected on training folds. Promotion trigger: first `t` with lower CS on θ `= 2L_t^μ−1 > 0`.
- Verified DOIs: WSR 2024 **doi:10.1093/jrsssb/qkad009**; Howard-Ramdas-McAuliffe-Sekhon 2021 **doi:10.1214/20-AOS1991**; Grünwald-de Heide-Koolen 2024 **doi:10.1093/jrsssb/qkae011**.
- **Amendments (from verdict):** (a) state the validity condition is the **predictable-mean null** `E[u_i|F_{i-1}] ≤ 1/2`, NOT the marginal — under the project's calendar-block cross-sectional dependence the marginal null can inflate the anytime rejection rate (~0.46 vs α=0.05 under a strong daily common shock); **TEST-i (calendar-block-resampled no-skill null) is a blocking gate** that exits non-zero on inflation. (b) WSR's published ±0.6 clip is a growth/log-inequality convenience distinct from the [0,2) nonnegativity bound. (c) TEST-i/TEST-ii MC sample sizes + trigger persistence rule are Phase-0-instantiated, logged, data-driven.

## B4 — Politis–White automatic block length

**Correct verified DOI:** Politis & White 2004, "Automatic Block-Length Selection for the Dependent Bootstrap," *Econometric Reviews* 23(1):53–70, **doi:10.1081/ETC-120028836**; with correction Patton, Politis & White 2009, *Econometric Reviews* 28(4):372–375, **doi:10.1080/07474930802459016** (must be cited **together** — the 2009 correction revises the flat-top bandwidth rule).
- The doc's flagged candidate **doi:10.1081/ETC-120039382 is a Crossref 404 (nonexistent) — purge everywhere** (test-design lines 121, 169). config/multipletest_family.yaml `block_length_selection` references the corrected pair.

## B5 — Brier 1950 venue

Verified: Brier, G.W. 1950, "Verification of forecasts expressed in terms of probability," *Monthly Weather Review* 78(1):1–3, **doi:10.1175/1520-0493(1950)078<0001:VOFEIT>2.0.CO;2**; Murphy 1973, "A new vector partition of the probability score," *J. Applied Meteorology* 12(4):595–600, **doi:10.1175/1520-0450(1973)012<0595:ANVPOT>2.0.CO;2** (both resolve on Crossref).

---

## Residual (disclosed, non-blocking)
- B1: closed-form λ not located verbatim inside the paywalled full texts; presented as a derived extension (bibliographic identifiers verified). Step-4 additive-variance is an assumption.
- B3: exact aGRAPA clip/shift quoted from WSR supplement + derivative arXiv (2010.09686, 2605.30485), not page-anchored from qkad009 full text; to be locked in the inference-code dossier before Phase-1.
- B2: triple attributed to the grey-literature deck; unpooled test is a best-fit reconstruction of the source's unstated method.
