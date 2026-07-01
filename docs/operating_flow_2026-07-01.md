# Operating flow — service-game advisory toolkit

> **Status: conceptual and tentative.** This is a design sketch of how the toolkit is intended to operate end-to-end — not a frozen specification and not a pre-registration. It will be revised as information accumulates, including the project's own hypothesis testing (the offline calibration/resolution gate and any prospective runs). Treat every box as provisional until the corresponding phase in the [phased plan](plan/plan_phased-implementation_2026-06-30.md) is built and validated. Material design changes are tracked by dated notes here and, once instantiated, by ADRs under [docs/decisions/](decisions/) (directory currently empty — the ADR convention is forward-looking; the upstream freeze mechanism is the design-SHA / new-HID procedure in the plan's pre-registration note).

Date: 2026-07-01
Applicable rules: `rules/quant-project.md` (cwd matches `**/*backtest*/**`)
Upstream: [scope & hypothesis](00_scope_and_hypothesis_2026-06-30.md) · [phased plan](plan/plan_phased-implementation_2026-06-30.md)

## Diagram

![Operating flow: an offline calibration/resolution gate that must pass first, a live advisory tool driven by a lagging stat feed and user-input odds, manual execution, and an anytime-valid monitoring loop whose terminal decision is two-stage — a primary price-free calibration/resolution gate deciding go vs shelve, and a separate secondary CLV gate governing only stake scaling](diagrams/operating_flow_2026-07-01.svg)

## How to read it

Several load-bearing decisions are encoded in the layout and are easy to miss:

- **The offline gate (top) is the real experiment and needs no live feed.** It runs on Sackmann history: build the fair-value map `g(p̂_t)`, form the level-difference signal `s_t = p̂_t − p_0` against the skill prior `p_0` (a difference of probabilities, not a standardized/dimensionless statistic), and test calibration plus resolution of `g(p̂_t)` vs `g(p_0)` beyond the opening line. Fail → shelve, and nothing downstream is built. Everything below the divider is conditional on this passing.
- **The lagging feed enters only in the live tier, and that is by design.** The edge is a *persistent state* (a favorite serving above prior for a stretch), so a lagging feed is tolerable **provided its measured latency is inside the empirically estimated edge half-life** (see [data-sourcing §5/§6](research/research_data-sourcing_2026-06-30.md); an automated feed is licensed only after its point-level latency is measured against the Sportradar frontier and shown to sit inside that half-life). Latency-arbitrage / courtsiding is out of scope. The guard is `timestamp-align stat & price`: never score a stale stat read against a fresh price, or you become the adverse-selected side.
    - **Reconciling "lagging ok" with the upstream fast-timescale language.** Two distinct timescales are in play and must not be conflated. (i) The *price-repricing / order-book race* — the per-game mispricing that "opens and closes on a seconds-to-points timescale" and where the off-venue account is "the slow side" against courtsiders/market-makers ([market-microstructure §2](research/research_market-microstructure_2026-06-30.md), §3; [data-sourcing §6a](research/research_data-sourcing_2026-06-30.md)) — is fast, and is the concern of the **abandoned automated-exchange execution frame** where the tool would race a live Betfair book. (ii) The *match-level level error in `p`* — the signal `s_t = p̂_t − p_0`, a level error in the per-point serve probability the market carries because it anchors to `p_0` ([mechanism §Mechanism-vs-sign](research/research_mechanism-stale-p_2026-06-30.md)) — persists across the match, and is what the **manual, price-free, user-input-odds** tool trades on. The manual reframe does not race an order book, so those fast-timescale upstream statements pertain to the superseded execution frame and do not contradict the "lagging ok" label here.
- **The no-bet branch still feeds the shadow-log.** Every favorite 0–0 game is logged whether or not it clears the `edge > break-even + m` gate, keeping the calibration/resolution sample unbiased and letting the entry rule be judged counterfactually.
- **Execution is manual and advisory-only** (the heavy-bordered human box). The tool never places or captures anything automatically; the price side is user-input odds.
- **The dashed feedback loop must not short-circuit.** The stake fraction `λ_t` rises only as the anytime-valid monitor *confirms* calibration and CLV — driven by evidence accumulation, not by recent wins. The terminal decision is **two-stage**, mirroring the primary/secondary ordering the reframe rests on. The **primary** go / iterate / shelve is decided on the prospective **calibration/resolution** re-check (reliability slope covers 1, intercept covers 0, Brier skill of `g(p̂_t)` vs `g(p_0)` > 0): pass → ship as a validated advisory; fail → iterate/shelve. The **secondary** CLV confidence-sequence lower bound gates *only* whether `λ_t` is scaled / a betting-edge is claimed — if calibration passes but CLV never separates from 0, the model is **honest-but-not-tradable** (ship advisory, do not raise `λ_t`). Neither gate keys off realized P&L.
- **The structure is front-loaded.** The cheapest, feed-free test (the offline gate) can end the project before a single live point is sourced or a single paper wager is placed.

## Correspondence to the phased plan

| Diagram region | Phase(s) |
|---|---|
| Offline gate (`g(p̂_t)`, `s_t = p̂_t − p_0`, calibration + resolution) | P1 precondition + P4 verdict (leakage canary, multiple-testing) |
| Live advisory tool (fair value, edge, stake) | P2 fair-value model + P3 decision/cost layer + P5 live tool |
| Data sources (offline point data, live stat feed, price) | P0 offline substrate + the live-feed (§6/§6a) and price-venue (§7) surveys in [data-sourcing](research/research_data-sourcing_2026-06-30.md) |
| Logging & monitoring loop | P5 shadow-log + anytime-valid monitor |

## What is deliberately NOT fixed here

The diagram encodes design *decisions*, not empirical *results*. Whether the offline gate passes — whether early serve outperformance resolves past the opening line — is unknown, and the base-rate expectation remains **shelve**. The gates drawn (`edge > break-even + m`; `CLV lower bound > 0`) are decision *structures*, not tuned values: the margin `m` is walk-forward-CV-selected and the significance level is frozen only at pre-registration. The **stake box is likewise provisional**: the plan flags both "full Kelly excluded" and "`λ` shrinks in `Var(q̂)`" as **`[UNVERIFIED / pre-freeze-blocking]`** — a verified Kelly source (DOI/ISBN) must be pinned and the specific `λ(Var(q̂))` functional *derived*, not asserted, before the design SHA is minted (see the plan's P3 Key-citations and pre-registration note). Sign discipline holds throughout (service-game entry at 0–0 only; the within-game break-point-deficit bet is excluded). Nothing in this document constitutes a frozen pre-registration; see [scope §6](00_scope_and_hypothesis_2026-06-30.md) and the plan's pre-registration note for the freeze procedure.
