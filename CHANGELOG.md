# Changelog

All notable changes to this project are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); the project uses SKIE release tags
(`skie-v{MAJOR.MINOR}`) with Zenodo-minted DOIs at publishing stage (none yet — pre-release).

## [Unreleased]

### Added — Phases 0–3: substrate + pre-registration (2026-07-01)
- **Pre-freeze blocker resolution (B1–B5)** with adversarial verification
  ([docs/audits/audit_trail_pre-freeze-blockers_2026-07-01.md](docs/audits/audit_trail_pre-freeze-blockers_2026-07-01.md)):
  verified Kelly source pins + derived `λ = σ²/(σ²+Var(q̂))`; reconciled the O'Malley break-point
  triple; corrected the Politis–White DOI (the doc's candidate was a Crossref 404); verified Brier
  1950 venue; pinned the WSR/aGRAPA anytime-valid e-process construction.
- **Phase-0 reproducible substrate:** `uv`-pinned environment (`.python-version` 3.11.9,
  `pyproject.toml`, `uv.lock`); `config/reprolog.schema.json` (13-field core + P5 live/replay
  fields); `config/multipletest_family.yaml` (K = 90 primary / 540 secondary, α = 0.05, root seed
  20260701); the `tennis_stale` package (O'Malley game-hold map, EB shrinkage `p̂_t`, WSR e-process,
  decision layer `O_req`/`s_t*`/uncertainty-adjusted + simultaneous Kelly, ReproLog emit/validate,
  pinned `fetch`, live-feed adapter spec, idempotent `tennis-stale-reproduce` entrypoint); 28 unit
  tests, `ruff` clean.
- **Pre-registration:** frozen `research/01_hypothesis_register/H001/design.md`
  (SHA-256 `502ac01e735e…`), `hypothesis_backlog.md`, and `power_analysis_2026-07-01.md`
  (required n ≈ 3,723/cell at the g-map-derived MDE).
- **Operator hand-off:** [docs/memo_operator-interfacing_2026-07-01.md](docs/memo_operator-interfacing_2026-07-01.md)
  (data-substrate decision, registration items, Sportradar Tennis API onboarding + ToU flags).
- **Audit:** 5-auditor `audit-remediate-loop` round 1, all criticals/majors remediated
  ([docs/audits/audit_trail_phase0-3_2026-07-01.md](docs/audits/audit_trail_phase0-3_2026-07-01.md)).

### Changed
- README reproducibility + residual-risk sections updated to reflect the built substrate and the
  data-sourcing re-scope.

### Discovered / gating
- **Data-sourcing re-scope (blocks P1+):** the plan's primary substrate
  (`tennis_slam_pointbypoint`, `tennis_atp`, `tennis_wta`) is **404** as of 2026-07-01; only
  `tennis_MatchChartingProject` (commit `2c59eef1`) survives. The entrypoint halts per the Phase-0
  kill criterion; re-scope to the Match Charting Project requires operator authorisation
  (`--substrate mcp`) with a documented coverage-bias caveat, or an alternative Slam-data mirror.

### Security / identity hygiene
- `.gitignore` excludes `docs/audits/session_trail_*.md` (SessionEnd hook trails embed the absolute
  cwd / OS username; never committed).

### Not yet built (pre-verdict, gated on data)
- The fetch→fold→fit walk-forward orchestration and the Phase-4 calendar-block-dependence
  size-correctness + optional-stopping-coverage tests (required before any scored result).
