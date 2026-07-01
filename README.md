# tennis-stale-p-backtest

Research project: test the **stale in-play `p`** mispricing hypothesis in elite tennis — that a live serve-win probability anchored to a pre-match prior lags a favorite who is demonstrably outperforming that prior on early in-game statistics, transiently under-pricing the favorite's service-game holds.

Status: **design / dossier compilation** (pre-data). Cwd matches `**/*backtest*/**` → `rules/quant-project.md` applies.

## Deliverable at finale

1. `docs/plan/plan_phased-implementation_*.md` — the phased implementation plan (primary deliverable of this stage).
2. `docs/research/` — audited research dossier (4 docs: data sourcing, stale-`p` mechanism, market microstructure/feasibility, statistical test design).
3. `docs/audits/audit_trail_*.md` — every audit finding + disposition across rounds.
4. Eventual project output (later stages): a **real-time, human-in-the-loop advisory tool** (dashboard + notification that prices the favourite's 0–0 service-game hold `q̂ = g(p̂_t)` with a CI and outputs minimum acceptable odds + uncertainty-adjusted fractional-Kelly stake against **manually entered** odds; manual execution only, no auto-betting) + a hypothesis-disposition **report card**, **primary verdict first**. The **PRIMARY** verdict is **price-free**: calibration of `g(p̂_t)` against realized 0–0 holds (reliability slope ≈ 1, intercept ≈ 0) and resolution beyond the opening line — positive Brier skill score vs `g(p_0)` (Murphy 1973 decomposition). Post-cost **CLV is SECONDARY** and captured **prospectively** (no historical per-service-game price tape exists); realized **Sharpe with bootstrap CI is TERTIARY** (a KPI, not a headline gate). Then a go / iterate / shelve decision.
5. `docs/operating_flow_*.md` + `docs/diagrams/operating_flow_*.svg` — a **conceptual, tentative** flowchart of the end-to-end operating flow (offline gate → live advisory tool → manual execution → monitoring loop), revised as hypothesis testing proceeds.

## Repository map

| Path | Purpose |
|---|---|
| `docs/00_scope_and_hypothesis_*.md` | Frozen scope, formal H1, sign discipline, constraints |
| `docs/research/` | Audited research dossier |
| `docs/plan/` | Phased implementation plan |
| `docs/operating_flow_*.md`, `docs/diagrams/` | Conceptual operating-flow doc + flowchart SVG (tentative) |
| `docs/audits/` | Audit trail |
| `docs/decisions/` | ADRs |
| `data/{raw,interim,processed}` | Data (gitignored at Phase 0) |
| `src/` | Pipeline code (Phase 0+) |
| `config/` | `multipletest_family.yaml`, run configs |
| `artifacts/`, `logs/` | Run outputs + ReproLogs |
| `references/` | Consolidated bibliography |

## AI-assistance statement

Compiled with Claude (Opus 4.8) acting as orchestrator and via specialized subagents (general-purpose research writers; `quant-auditor`, `literature-check`, `format-auditor`, `reproducibility-verifier` auditors) under the `audit-remediate-loop` QC pattern (3-round cap). Role: literature retrieval, drafting, statistical-method specification, audit. All citations are author-verifiable; items not verified against a primary source are flagged "unverified" in the source docs.

## Reproducibility (Phase 0 task)

Repo is git-initialised and hosted at [github.com/s-koirala/tennis-stale-p-backtest](https://github.com/s-koirala/tennis-stale-p-backtest). The remaining Phase-0 reproducibility envelope is pending: pin deps via `uv` (`uv.lock`), instantiate `config/reprolog.schema.json` + `config/multipletest_family.yaml`, and log git HEAD + `pip freeze` SHA-256 + dataset checksums + RNG seed per run (ReproLog).

## Residual risk

Audit-remediate loop converged in 3 rounds — see [docs/audits/audit_trail_stale-p_2026-06-30.md](docs/audits/audit_trail_stale-p_2026-06-30.md). Severity by round: R1 2C/14M, R2 3C/9M, R3 0C/9M. **No critical findings and no fabricated citations survive.** Core probability math (game-hold map, deuce term `p²/(p²+q²)`) is verified exact; sign discipline (0–0-only entry; the down-a-break-point bet is mis-signed and excluded) is held by construction.

Surviving residual is concentrated in two areas, both disclosed:
1. **Forward-promise reproducibility** — the envelope is reproducible *by design* but every artifact (git repo, `uv.lock`, `config/reprolog.schema.json`, `config/multipletest_family.yaml`, the `tennis_stale.reproduce` entrypoint, pinned upstream Sackmann commit SHAs) is gated behind an unbuilt Phase 0. Round-3 reproducibility blockers are `remediated (round 3, unverified)` and require a re-audit of the *built* repo to convert pass-by-design into pass-verified.
2. **Empirical verification gaps** — the O'Malley break-point save-rate triple (118/208, ~54.9% vs ~66.6%, p≈0.005) is internally inconsistent (118/208 = 56.7%) and rests on a non-machine-readable NESSIS 2007 deck; it must be reconciled to one self-consistent triple before design freeze. The *direction* (server saves fewer break points than i.i.d.) is robust and load-bearing sign discipline is unaffected. Fast-moving secondary facts (US prediction-market venue status, 2025–2026 fee/regulatory items) are self-flagged unverified.
