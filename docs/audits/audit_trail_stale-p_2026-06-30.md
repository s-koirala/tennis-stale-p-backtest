# Audit Trail — stale-p backtest research dossier

Date: 2026-06-30
Scope: research dossier for `tennis-stale-p-backtest` (`docs/00_scope_and_hypothesis`, `docs/research/research_{data-sourcing,mechanism-stale-p,market-microstructure,test-design}`).
Loop: audit-remediate-loop, 3 rounds, multi-auditor (literature-check, format-auditor, quant-auditor, reproducibility-verifier).

Disposition key: blocking (critical/major) findings are marked **remediated**; round-3 blockers are **remediated (round 3, unverified)** because no post-fix re-audit pass ran after them; minor findings are **noted**.

## Per-round severity counts

| Round | Critical | Major | Minor | Total |
|-------|----------|-------|-------|-------|
| 1 | 2 | 14 | 26 | 42 |
| 2 | 3 | 9 | 24 | 36 |
| 3 | 0 | 9 | 28 | 37 |
| **Total** | **5** | **32** | **78** | **115** |

## Findings

| Round | Doc | Auditor | Severity | Issue | Disposition |
|-------|-----|---------|----------|-------|-------------|
| 1 | mechanism-stale-p | literature-check | major | Break-point save-rate empirics (54.9% BP save vs 66.6% elsewhere) misattributed to O'Malley 2008, whose scope is iid game/set/match probability derivation; figures unconfirmed in that source (likely Klaassen & Magnus 2001). | remediated |
| 1 | mechanism-stale-p | quant-auditor | major | Symbol overload in the Bayesian update: shrinkage estimator p_hat^stats fed into its own posterior numerator, double-shrinking toward p0; should use raw count w_t. | remediated |
| 1 | mechanism-stale-p | quant-auditor | major | Plain single-series Newey-West HAC does not cover the two dependence sources invoked (within-match overlapping windows + cross-match calendar overlap); regression unit and clustering unspecified. | remediated |
| 1 | market-microstructure | literature-check | critical | Klaassen & Magnus 2003 point-by-point model misattributed to JRSS-A with non-resolving DOI 10.1111/1467-985X.00295 (404); correct venue is EJOR 148(2):257-275, DOI 10.1016/S0377-2217(02)00682-3. | remediated |
| 1 | market-microstructure | literature-check | critical | O'Malley 2008 (iid closed-form paper) cited as evidence for a non-iid break-point underperformance claim — attributes the opposite of what the source assumes; result belongs to Klaassen & Magnus 2001. | remediated |
| 1 | market-microstructure | literature-check | major | '54.9% break-point save vs 66.6% elsewhere' presented as fact, not locatable in either cited source, inconsistent with published Grand Slam empirics (~58% non-break baseline). | remediated |
| 1 | test-design | literature-check | major | Spline serve-advantage model misattributed to 'Kovalchik & Reid-style splines (arXiv:1909.03802)'; that arXiv paper is Montagna, Orani & Argiento (2019), SMA, DOI 10.1007/s10260-020-00535-5. | remediated |
| 1 | test-design | literature-check | major | Load-bearing O'Malley figures (54.9%/66.6%/p≈0.005) unverifiable from accessible source text; PDF body not machine-readable. | remediated |
| 1 | test-design | format-auditor | major | Cross-artifact citation collision: bare token 'Klaassen & Magnus 2003' resolves to two different papers/DOIs (EJOR vs JRSS-A) across the dossier. | remediated |
| 1 | test-design | quant-auditor | major | Multiple-testing correction not applied to the primary metric: gate-3 CLV CI reported unadjusted while m* is chosen over a data-defined grid; primary verdict escapes the SPA/RC snooping correction. | remediated |
| 1 | test-design | quant-auditor | major | One-sided deflation δ(p) ≥ 0 imposed on the unconditional 0–0 hold map is a non-data-driven sign prior; cited evidence supports heterogeneity only at important points, not a net negative whole-game effect. | remediated |
| 1 | test-design | quant-auditor | major | Identifiability gap: p_0 recovered by inverting the non-iid map on a single match price is under-identified (needs two serve rates); s_t and edge_t inherit the identification error, which can bias the sign of s_t. | remediated |
| 1 | test-design | reproducibility-verifier | major | No runnable end-to-end entrypoint specified (no make/uv/nox target); src/config/logs empty, repo not git-initialized. | remediated |
| 1 | test-design | reproducibility-verifier | major | Environment named 'uv-pinned' but no concrete Python version, no uv.lock/pyproject.toml, system/native deps (BLAS, parquet engine) unenumerated. | remediated |
| 1 | test-design | reproducibility-verifier | major | model_hash mandated in ReproLog but semantics undefined for a non-ML statistical pipeline; could silently log a constant/null. | remediated |
| 1 | test-design | reproducibility-verifier | major | §7 asserts the strategy family is frozen with cardinality K, but config/multipletest_family.yaml does not exist; nothing to freeze or hash, leaving the multiple-testing gate without a fixed K. | remediated |
| 2 | mechanism-stale-p | literature-check | critical | Kovalchik & Reid 2019 cited with wrong DOI 10.1016/j.ijforecast.2018.11.012; correct is 10.1016/j.ijforecast.2017.11.008. Load-bearing for the anchoring argument. | remediated |
| 2 | mechanism-stale-p | literature-check | critical | Angelini, De Angelis & Singleton 2022 cited with wrong DOI 10.1016/j.ijforecast.2021.05.005; correct is 10.1016/j.ijforecast.2021.05.012. Empirical backbone of the anchoring evidence. | remediated |
| 2 | mechanism-stale-p | literature-check | major | 'Spanias & Knottenbelt 2013' described as in-play/live-forecasting line, but the resolvable 2013 paper is a pre-match hierarchical point model (IMA JMM 24(3)). | remediated |
| 2 | mechanism-stale-p | format-auditor | major | Cross-artifact conflict: mechanism doc retracts the 54.9%/66.6% O'Malley figures while scope doc (:20) and microstructure doc (:39) still assert them. | remediated |
| 2 | market-microstructure | literature-check | major | Break-point mis-signing and 54.9%/66.6% figures attributed to both K&M 2001 and O'Malley 2008; heterogeneity belongs to K&M 2001 alone; O'Malley is iid. | remediated |
| 2 | test-design | literature-check | critical | Fabricated/non-resolving 'K&M 2003-JRSS-A' citation (DOI 10.1111/1467-985X.00295, 404 from doi.org and CrossRef); no such paper exists. Load-bearing for p_0 inversion architecture. | remediated |
| 2 | test-design | literature-check | major | Montagna, Orani & Argiento miscited as SMA 30:225-247; correct pages are 30(2):573-604 (2021). | remediated |
| 2 | test-design | format-auditor | major | O'Malley 2008 figures retracted here but asserted as fact (with p≈0.005) in scope and microstructure docs — dossier internally contradictory. | remediated |
| 2 | test-design | quant-auditor | major | §7/§11 gate 1 specify plain NW HAC for the beta regression, omitting match_id clustering (within-match overlap) and Driscoll-Kraay (cross-match calendar overlap); understates SEs. | remediated |
| 2 | test-design | quant-auditor | major | SPA/RC output (a family-wise p-value) conflated with a 'K-aware studentized interval' on the selected mean; these are different objects, mis-stating what gate 3 certifies. | remediated |
| 2 | test-design | reproducibility-verifier | major | 13-field ReproLog exists only as prose; the §10a exit contract validates against a non-existent, unpinned schema artifact. | remediated |
| 2 | test-design | reproducibility-verifier | major | Single scalar rng_seed logged without a pinned literal value or a deterministic sub-seed derivation across the many stochastic components. | remediated |
| 3 | data-sourcing | literature-check | major | Signed-trading conclusion ('within-game break-point deficit is mis-signed') attributed inline to K&M 2001 and O'Malley 2008, which support the premises but not the author's trading conclusion. | remediated (round 3, unverified) |
| 3 | mechanism-stale-p | quant-auditor | major | O'Malley triple is mutually inconsistent: 118/208 = 56.73% ≠ cited 54.9%; cited p≈0.0053 matches neither numerator. 'Verified' claim fails its own arithmetic (sign unaffected). | remediated (round 3, unverified) |
| 3 | mechanism-stale-p | quant-auditor | major | p_0 identifiability caveat present only in test-design (:29), not surfaced in the mechanism doc where g(.) and the inversion are stated; sign of s_t depends on the unstated opponent-rate pin. | remediated (round 3, unverified) |
| 3 | test-design | format-auditor | major | Significance level alpha (gate-3 decision threshold) never given a value or selection rationale, contradicting the doc's 'zero arbitrary thresholds' claim. | remediated (round 3, unverified) |
| 3 | test-design | quant-auditor | major | SPA/RC fed through a 1-D Politis-Romano stationary bootstrap, which cannot reproduce contemporaneous cross-sectional (calendar) correlation; same dependence corrected for HAC SEs left uncorrected in the headline gate. | remediated (round 3, unverified) |
| 3 | test-design | quant-auditor | major | Cross-referenced O'Malley basis states 118/208 = 54.9% (actual 56.7%); quoted p≈0.0053 does not match recomputation (~0.0037). Cited magnitudes self-inconsistent. | remediated (round 3, unverified) |
| 3 | test-design | reproducibility-verifier | major | Every named reproducibility artifact is non-existent: not a git repo; config/, src/, logs/ empty; no .python-version/pyproject.toml/uv.lock. Envelope is a forward promise gated behind unmet Phase-0. | remediated (round 3, unverified) |
| 3 | test-design | reproducibility-verifier | major | §10 cross-reference to a system/native-dependency enumeration (BLAS, pyarrow, C-extensions) in the data-sourcing doc is broken — that enumeration does not exist; parquet engine unpinned. | remediated (round 3, unverified) |
| 3 | test-design | reproducibility-verifier | major | Data provenance not runnable-from-repo: no committed retrieval/ingest script; upstream Sackmann repos referenced by URL, not pinned commit SHA/tag, so snapshot_date alone does not reproduce input bytes. | remediated (round 3, unverified) |

Minor findings across all three rounds (26 + 24 + 28 = 78) are **noted**; per the per-auditor residual notes they are precision/source-tier/presentation improvements (missing DOIs relative to siblings, journal-italics style drift, harness-side `undefined` path-substitution artifacts) and do not block loop exit.

## Residual risk

Synthesis of the per-auditor residual_risk notes across all three rounds, by theme.

### Citation hygiene (literature-check)
Bibliographic-level citation hygiene is strong and improved monotonically across rounds. By round 3, all academic citations across the four docs resolve to correct primary sources on author/year/venue/volume/issue/pages/DOI — verified via the CrossRef REST API and arXiv. The fabricated 'K&M 2003-JRSS-A' DOI (404) is removed and the point-by-point/forecasting role is correctly carried by the EJOR 2003 paper (DOI 10.1016/S0377-2217(02)00682-3). The two round-2 wrong-DOI criticals (Kovalchik & Reid 2019; Angelini et al. 2022) are corrected. The serve-advantage spline method is re-attributed to Montagna, Orani & Argiento (correct pages 30(2):573-604).

Residual citation exposure is narrow and disclosed:
- The O'Malley break-point statistic (118/208 vs 2,101/3,156; ~54.9% vs ~66.6%; p≈0.0053) rests on the NESSIS 2007 deck, which could not be machine-parsed (binary PDF); corroboration is via search, not a direct page-image read. The internal arithmetic inconsistency (118/208 = 56.7%, not 54.9%; p≈0.0053 vs recomputed ~0.0037) must be reconciled to one self-consistent triple before freeze. The direction (server saves fewer break points than iid) is robust to any plausible numerator, so the load-bearing sign discipline is unaffected.
- Several publisher landing pages returned 403/405; bibliographic fields are triangulated through CrossRef/RePEc/Tilburg/Semantic Scholar rather than full-text reads, so in-text page-level content is corroborated qualitatively, not byte-verified.
- The round-3 data-sourcing finding (premises-vs-conclusion overclaim) is an attribution-framing fix, not a fabricated reference.
- Fast-moving secondary claims (US prediction-market venue status, CFTC rule items dated within weeks of the doc, liquidity/spread/volume magnitudes) are self-flagged UNVERIFIED/secondary and should be re-confirmed before any downstream reliance.

### Format and compliance (format-auditor)
No critical or major in-file format violations persisted. Filenames conform to `{type}_{description}_{YYYY-MM-DD}.md`; no identity-hygiene leakage (no real name, OS username, email, or notebook metadata in committed content) — and the cwd matches the quant-project glob `**/*backtest*/**`, not the publishing globs, so the strict pseudonym gate is advisory here regardless. No unsubstituted `<<KEY>>`/`<<TODO>>` template markers. Magic-number discipline is exemplary: every project tunable (κ, margin m, Kelly fraction f, HAC bandwidth, bootstrap block length, de-vig method) is empirical-Bayes- or walk-forward-CV-selected and registered in the multiple-testing family; bare numeric literals are external facts (algebraic hold-map constants, Betfair fee bands, cited empirics). The one residual format item is alpha (round 3): the gate-3 family-wise error rate must be pinned and registered in the design SHA like the RNG seed. The recurring `undefined` tokens in invocation paths are a harness-side substitution failure, not an artifact defect. Cross-artifact figure consistency (the O'Malley 54.9%/66.6% retract-vs-assert split) is the only format theme that crossed file boundaries and is resolved by propagating one canonical disposition through a shared references list.

### Statistical / quant method fidelity (quant-auditor)
Core numerics are verified exact: the g_iid game-hold map (deuce term p²/(p²+q²)) matches a direct Markov computation to machine precision, and sign discipline is correct (g monotone increasing ⇒ s_t > 0 ⇒ back the favorite's 0–0 hold; the mis-signed down-a-break/break-point bet is excluded by the 0–0-only entry restriction). The Beta-Binomial shrinkage is correctly prior-anchored without double-counting; walk-forward (not k-fold) is mandated; no look-ahead is built into s_t. Inference was hardened across rounds to recognize that plain Newey-West HAC cannot span within-match overlapping-window MA dependence or cross-match contemporaneous correlation (now match-clustered / one-obs-per-match plus Driscoll-Kraay), and SPA/RC (Hansen 2005 / White 2000) outputs were disentangled from confidence intervals.

Residual quant risk is empirical and implementation-time, not formal:
- The price-implied p_0 inversion is under-identified from a single match price; sign-robustness of s_t to the opponent-serve-rate prior must clear an explicit identifiability gate against real data.
- The SPA/RC family-wise gate must resample by calendar block (tournament-week/day) so the family-wise null inherits the same contemporaneous dependence required of the HAC SEs — otherwise the family-wise p-value is understated and gate 3 over-passes.
- The economic verdict still hinges on an unproven, vendor-internal anchoring assumption and on a beta precondition the literature suggests may be near zero; both are resolvable only once the project's own point-level and tape data are in hand.
- The O'Malley count/percentage/p-value triple must be reconciled, though it does not flip the trade sign.

### Reproducibility (reproducibility-verifier)
The dossier is reproducible-by-construction at the specification level only. All five CLAUDE.md envelope keys (git HEAD, pip-freeze/uv SHA, dataset SHA-256, RNG seed, model/fit hash) are named, and the design rigorously redefines model_hash as the SHA-256 of a canonically serialized fitted-parameter bundle {κ, δ(p), de-vig params, m*, f*} bound to the producing commit. Seed handling (single root seed + SeedSequence.spawn per named stage) and the dataset-checksum mechanism (canonical LF/parquet SHA-256 with vendor + snapshot) are sound by design.

The dominant residual risk is that the entire envelope remains a forward promise gated behind an unmet Phase-0: the project is not a git repository; config/, src/, logs/ are empty; there is no `.python-version`, `pyproject.toml`, `uv.lock`, `config/reprolog.schema.json`, or `config/multipletest_family.yaml`; the entrypoint `tennis_stale.reproduce` is unimplemented, so `entrypoint_runs` cannot be attempted and the verdict gate (alpha, K) is not yet construction-deterministic. Concrete (non-promise) defects to close before Phase-0 sign-off: the broken §10 cross-reference to a system/native-dependency enumeration that does not exist in the data-sourcing doc (pin BLAS provider, pyarrow version, any C-extension; pin the parquet engine so the canonical-parquet SHA-256 is machine-stable), and the missing committed retrieval script with upstream commit-SHA pins for the continuously-mutated Sackmann repos (snapshot_date alone is not byte-reproducible). The 68.3% out-of-the-box failure base rate applies in full to the eventual Phase-0 implementation. A re-audit of the BUILT repo (after git init + committed schema + lockfiles + scaffolded entrypoint + K-family config) is required to convert the pass-by-design checks into pass-verified; the round-3 blockers above are remediated-by-design but unverified against running code.

### Overall residual posture
No fabricated citations, no mis-signed headline, and exact core probability math remain after three rounds. The unresolved risk is concentrated in (1) implementation-time correctness that can only be checked against running Phase-0 code (entrypoint, lockfiles, schema, K-family config, leakage canary, identifiability gate, calendar-block SPA/RC), and (2) a handful of disclosed empirical verification gaps (O'Malley triple reconciliation, paywalled full-text page-level checks, fast-moving secondary venue/regulatory facts). All round-3 blockers are method-faithful by design but were not re-audited against an executable pipeline, hence marked remediated (round 3, unverified).
