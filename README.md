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
| `docs/memo_operator-interfacing_*.md` | Operator hand-off: data-substrate decision, registrations, Sportradar onboarding |
| `docs/decisions/` | ADRs |
| `CHANGELOG.md` | Keep-a-Changelog release log |
| `hypothesis_backlog.md`, `research/01_hypothesis_register/H001/` | Hypothesis register + frozen `design.md` + power analysis |
| `pyproject.toml`, `uv.lock`, `.python-version` | Pinned environment |
| `config/reprolog.schema.json`, `config/multipletest_family.yaml` | ReproLog schema + frozen multiple-testing family |
| `data/{raw,interim,processed}` | Data (gitignored at Phase 0) |
| `src/` | Pipeline code (Phase 0+) |
| `config/` | `multipletest_family.yaml`, run configs |
| `artifacts/`, `logs/` | Run outputs + ReproLogs |
| `references/` | Consolidated bibliography |

## AI-assistance statement

Compiled with Claude (Opus 4.8) acting as orchestrator and via specialized subagents (general-purpose research writers; `quant-auditor`, `literature-check`, `format-auditor`, `reproducibility-verifier` auditors) under the `audit-remediate-loop` QC pattern (3-round cap). Role: literature retrieval, drafting, statistical-method specification, audit. All citations are author-verifiable; items not verified against a primary source are flagged "unverified" in the source docs.

## Reproducibility (Phase 0 task)

Repo is git-initialised and hosted at [github.com/s-koirala/tennis-stale-p-backtest](https://github.com/s-koirala/tennis-stale-p-backtest). The Phase-0 reproducibility envelope is **built** (branch `phase0-3-preregistration`): `uv`-pinned env (`.python-version` 3.11.9, `pyproject.toml`, `uv.lock`), committed [config/reprolog.schema.json](config/reprolog.schema.json) (13-field core + P5 live/replay fields) and [config/multipletest_family.yaml](config/multipletest_family.yaml) (K=90 primary / 540 secondary, α=0.05, root seed 20260701), the `tennis_stale` package + tests (27 passing, `ruff` clean), and the idempotent entrypoint `uv run tennis-stale-reproduce` that emits a schema-validated ReproLog per stage (git HEAD, env-freeze SHA-256, dataset checksums, RNG seed, model hash) and exits non-zero on any gate/schema failure. Pre-registration `design.md` is frozen (SHA in the freeze ReproLog).

## Residual risk

Audit-remediate loop converged in 3 rounds — see [docs/audits/audit_trail_stale-p_2026-06-30.md](docs/audits/audit_trail_stale-p_2026-06-30.md). Severity by round: R1 2C/14M, R2 3C/9M, R3 0C/9M. **No critical findings and no fabricated citations survive.** Core probability math (game-hold map, deuce term `p²/(p²+q²)`) is verified exact; sign discipline (0–0-only entry; the down-a-break-point bet is mis-signed and excluded) is held by construction.

**Phase-0–3 update (2026-07-01, branch `phase0-3-preregistration`).** Pre-freeze blockers B1–B5 are resolved + adversarially verified ([docs/audits/audit_trail_pre-freeze-blockers_2026-07-01.md](docs/audits/audit_trail_pre-freeze-blockers_2026-07-01.md)); the substrate is built and passed a 5-auditor round ([docs/audits/audit_trail_phase0-3_2026-07-01.md](docs/audits/audit_trail_phase0-3_2026-07-01.md)). Surviving residual, all disclosed:

1. **DATA-SOURCING RE-SCOPE (new, gating P1+).** The plan's primary offline substrate — Sackmann `tennis_slam_pointbypoint`, `tennis_atp`, `tennis_wta` — is **gone** (HTTP 404; the `JeffSackmann` account exposes only `tennis_MatchChartingProject`, verified this session). Per the Phase-0 kill criterion the entrypoint **halts**; the re-scoped substrate is the Match Charting Project point files (pinned commit `2c59eef1`) with a **coverage-bias caveat** (charted matches, non-systematic) and `p_0` reconstructed within-repo. This is the binding item for P1+ and needs operator authorisation (`--substrate mcp`) plus a re-audit of the re-scope's external validity. **See the operator hand-off:** [docs/memo_operator-interfacing_2026-07-01.md](docs/memo_operator-interfacing_2026-07-01.md) (substrate options A/B, registrations, Sportradar onboarding).
2. **O'Malley break-point triple — RECONCILED** to a self-consistent quadruple (118/208 = 56.7% vs 2,101/3,156 = 66.6%; unpooled two-proportion p = 0.0054), attributed to the **grey-literature (tier-5)** NESSIS 2007 deck (substance not independently re-extractable from the compressed PDF; **non-load-bearing** — g is evaluated only at 0-0). The direction (K&M 2001) is robust.
3. **Empirical no-look-ahead + calendar-block anytime-size** cannot be verified until the fold-driving orchestration (fetch→fold→fit) and the Phase-4 dependence-aware size test run on real data; the shipped i.i.d. size baseline passes but does not certify size under the project's cross-sectional dependence. Fast-moving venue/fee facts remain self-flagged unverified.
