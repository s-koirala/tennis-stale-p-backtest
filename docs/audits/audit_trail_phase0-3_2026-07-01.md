# Audit Trail — Phase 0–3 substrate + pre-registration (round 1)

Date: 2026-07-01
Deliverable: Phase-0 reproducible substrate + P1–P3 estimators/decision code + `design.md` (H001).
Method: `audit-remediate-loop`, 5 parallel specialist auditors (quant-auditor, code-reviewer,
literature-check, reproducibility-verifier, format-auditor). Round 1 converged: all criticals and
majors remediated; residuals are minor/disclosed. No round 2 required (exit condition: only
minor/disclosed residuals remain).

Severity tally (round 1): **2 critical, 6 major, 12 minor** across the five branches; all critical
and major remediated in-round; verified by `ruff check` clean + 28/28 `pytest` (incl. hardened
least-favorable-null anytime-size gate).

## Critical (code-reviewer) — remediated
| ID | Location | Issue | Disposition |
|---|---|---|---|
| CR-crit-1 | eprocess.py capital_process | `m` parameter diverged from the aGRAPA center (hardcoded 1/2) → silently invalid supermartingale | **Fixed**: dropped `m`; center fixed at 1/2 matching `agrapa_lambda`; documented as non-free. |
| CR-crit-2 | sizing.py simultaneous_kelly | `lam=1.0` default = full Kelly (violates "full Kelly excluded"); no convergence/input checks | **Fixed**: `lam` now REQUIRED + validated (0,1]; `res.success` checked; qs∈(0,1)/shape/max_total guards. |

## Major — remediated
| ID | Branch | Location | Disposition |
|---|---|---|---|
| Q-1 | quant | eprocess aGRAPA clip `c=0.6` silent default | **Fixed**: named `WSR_REFERENCE_CLIP` with `# cv:` provenance; operational `c` is CV-selected (Phase-4). |
| Q-2 | quant | eprocess aGRAPA variance not seeded → λ₂ saturates | **Fixed**: 1/4-seeded, Laplace-smoothed running mean/var per WSR; λ₂ now data-varying (verified 0.60/0.20/0.04). |
| CR-3 | code | eprocess clip-as-error-mask | **Fixed**: non-positive factor now raises (invariant), never floored. |
| CR-4 | code | reproduce.py used private `repro._sha256_bytes` | **Fixed**: promoted to public `repro.sha256_bytes`. |
| CR-5 | code | feed.replay_fixture lexicographic t_recv compare | **Fixed**: parse to tz-aware UTC datetimes; UTF-8 read; eager header validation. |
| RV-1 | repro | pip_freeze_path used OS separator (Windows `\`) | **Fixed**: `.as_posix()` (OS-independent envelope). |
| RV-2 | repro | acquisition wrote data/raw before its ReproLog | **Fixed**: quarantine-to-`.staging`, emit+validate, then promote; delete on failure. |

## Minor — remediated or accepted
- Literature (all 18 DOIs verified on Crossref): Efron-Morris locator added; Montagna year → "2021 (online 2020)"; **B2 O'Malley triple softened to grey-literature (tier-5) reconstruction** (deck PDF not independently re-extractable; non-load-bearing at 0-0). WSR "2024" (online 2023) accepted.
- Format: **CRITICAL identity** `docs/audits/session_trail_*.md` leaks `C:\Users\<user>\...` path → **gitignored** (FA-1-1); `external_doi: null` set; `hypothesis_backlog.md` naming accepted as SKIE living-register convention.
- Repro: `validate()` now enforces date/date-time formats (FormatChecker); emit-overwrite is by-run_id (documented; internal git_head+timestamp disambiguate).
- Quant: `g_iid` clipped to [0,1] (IEEE overshoot); `fit_kappa_eb` bounds widened+justified with boundary-hit diagnostic + `0<=w<=n` guard; `uncertainty_shrinkage`/`simultaneous_kelly` docstrings qualified (λ=1 only in degenerate Var=0 corner; λ is a post-hoc cut, not a re-optimised shrunk optimum); size test hardened with two-point ±1 and uniform(-1,1) least-favorable nulls; `win_from_deuce` dead guard removed. `_blas_provider` except narrowed.

## Residual risk (disclosed, non-blocking for the pre-data freeze)
1. **Data-sourcing re-scope** is the binding P1+ item (see README): primary Sackmann repos 404; MCP substrate carries coverage bias; `p_0` reconstructed within-repo. Needs operator authorisation + a re-scope external-validity re-audit.
2. **Empirical no-look-ahead + calendar-block anytime-size** are unverifiable until the fold-driving orchestration (fetch→fold→fit) and the Phase-4 dependence-aware size/coverage tests run on real data. The shipped i.i.d. size baseline passes (incl. least-favorable nulls) but does not certify size under the project's cross-sectional dependence.
3. **B1 λ closed form** is a defensible extension of Baker & McHale 2013 (Step-4 additive-variance is a modeling assumption); **B3 aGRAPA** exact clip/seed to be page-anchored in the inference-code dossier before Phase-1. **B2** grey-literature, non-load-bearing.
