# Operator Interfacing & Access Memo

Date: 2026-07-01
Status: hand-off — Phases 0–3 built, audited, and frozen (pre-registration `design.md` SHA
`502ac01e735e…`); Phase 1+ (the empirical verdict) is gated on the data-substrate decision below.
Scope: every operator-required external action — data-sourcing decision, online registrations, and
the Sportradar Tennis API onboarding — recorded so a reader can act without re-deriving context.

---

## 1. GATING DECISION — data substrate (blocks P1+; not a registration)

The plan's designated primary offline substrate no longer exists. Verified 2026-07-01 against the
live GitHub API **and** an independent Anthropic-side fetch: the `JeffSackmann` account exposes
**only `tennis_MatchChartingProject`** (`public_repos == 1`); `tennis_slam_pointbypoint`,
`tennis_atp`, `tennis_wta` all return **HTTP 404**. This is the Phase-0 kill criterion ("Slam files
absent → halt and re-scope"). The entrypoint halts by design; `src/tennis_stale/data/fetch.py`
encodes the finding and the re-scope path.

**Option A — re-scope to Match Charting Project (`uv run tennis-stale-reproduce --substrate mcp`).**
- Upside: proceeds now; free (CC BY-NC-SA); genuine point-by-point data; pinned/reproducible
  (commit `2c59eef1`).
- Downside: coverage is volunteer-driven and **non-systematic** → the population becomes "charted
  favorite 0-0 games" (skewed to marquee matches) → **limited external validity**; `p_0` must be
  **reconstructed within-repo** (leave-one-match-out serve aggregates) since no rating/aggregate
  source survives → weaker, near-circular prior, stresses the P1 identifiability gate; the
  high-signal cell may **not reach the ~3,723 required n** (power memo); it is a **substrate change
  from the frozen design** → defensible under H001 with the disclosed caveat, but a purist reading
  warrants a **new HID (H002)**.
- Net: fastest path to a *provisional / robustness* verdict, explicitly caveated.

**Option B — supply the Slam point data (mirror `tennis_slam_pointbypoint` + `tennis_atp`/`wta`).**
- Upside: restores systematic, complete-coverage substrate (no selection/survivorship bias),
  `p_0` identifiable from intended sources, matches the frozen design exactly (**no HID change**),
  required n far more reachable.
- Downside: operator must **locate and host** a faithful mirror/archived snapshot (upstream gone);
  re-record + re-checksum the pin; stalls if no faithful mirror exists.
- Net: the statistically clean path — contingent on finding the data.

**Recommendation:** if a trustworthy Slam-data mirror can be found, **B**; otherwise run **A** as a
labeled robustness pass under a **new HID**.

---

## 2. Operator-required interfacing — summary

| # | Item | Where | Needed for | New registration? | Emergent blocker? |
|---|---|---|---|---|---|
| 1 | **Data substrate decision** | — | the P1+ empirical verdict | No (a decision) | Yes — gates P1+ |
| 2 | **Sportradar Tennis API** trial key | marketplace.sportradar.com | P0 feed characterization / P5 tool | Yes | No (P5) |
| 3 | **The Odds API** key | the-odds-api.com | P5 coarse price anchor (optional) | Yes | No |
| 4 | **OSF** external pre-registration | osf.io | tamper-evident external freeze (recommended) | Yes | No |
| 5 | **GitHub push** | github.com/s-koirala | publishing the repo | No (existing account) | No |
| 6 | **Zenodo** DOI | zenodo.org | release tagging (publishing stage only) | Yes, later | No |

No online registration was an emergent blocker to Phases 0–3; all of the above gate P4/P5/publishing.

---

## 3. Sportradar Tennis API — registration + what to hand back

Researched 2026-07-01 against `developer.sportradar.com` (confidence: medium — Marketplace
signup/product pages are JavaScript-rendered; the noted labels need live confirmation).

### 3.1 Register (self-service, ~5 min; no card / company required)
1. `https://marketplace.sportradar.com/signup` → **Sign Up**; enter the email verification code.
2. Log in → open the **Tennis API** product (`marketplace.sportradar.com/products/6501e20f236aba44b550bdae`).
3. Click **"Add Trial"** → provisions the **30-day Tennis v3** REST trial instantly (no sales step).
4. Open your **Application** (one **master key per Application**, shared across its products — keep
   Tennis on its own Application for quota isolation).
5. On the trial: **DOCS → Copy** the **40-character** key (or the clipboard icon).
6. *(Optional)* DOCS → Endpoints → paste key in the `x-api-key` **Header** field → **"Try It!"** on
   **Sport Event Timeline** for a live `sport_event_id` to confirm per-point data.

### 3.2 What to hand me (paste back)
| Item | Format | Where |
|---|---|---|
| **Master API key** (the one thing strictly needed) | **40-char** alphanumeric; a **24-char** key is legacy — flag, don't send | Application → **DOCS → Copy** |
| Package / access level | confirm **Tennis v3**, access level **`trial`** | trial entry in dashboard |
| Trial start/end dates | end = start + 30 days (hard cutoff) | trial listing |
| Actual rate limits shown | expected **1 QPS, 1,000 req / rolling 30 days** | trial listing |
| Push/streaming granted? | almost certainly **No** (sales-gated) | whether a Push feed is subscribable |

### 3.3 Technical (what the key gets)
- **Auth:** header `x-api-key: <key>` — **not** `?api_key=` (legacy form fails).
- **Base URL:** `https://api.sportradar.com/tennis/trial/v3/{lang}/…{.json|.xml}`.
- **Point-by-point (REST, in trial):** Sport Event Timeline —
  `…/sport_events/{sport_event_id}/timeline.json` ("point-by-point **or** game-by-game **depending
  on coverage**" — verify per-point coverage per match).
- **Push/streaming** (`…/v3/stream/events/subscribe`): **sales-gated, NOT in the self-service trial.**

### 3.4 Constraints / gotchas (load-bearing)
- **Trial is REST-only, 1 QPS, 1,000 calls / 30 days** — a polling budget, not a live push feed.
- **ToU: internal-evaluation-only — no publication, display, derivative works, or redistribution.**
  → **trial-sourced data cannot back a published SKIE backtest**; a paid commercial license is
  required before publishing anything built on this feed.
- **Hard 30-day cutoff**, no grace period; production is a separate paid contract with a **new** key
  (`trial`→`production` in the path).
- Point-level granularity is coverage-dependent — verify on a specific live match before assuming it.

### 3.5 How the trial fits the project
The trial is the right tool for **Phase 0's mandate** — characterize the feed (measure point-level
latency, confirm per-point coverage, wire and test `live/feed.py` against real Timeline JSON). It is
**not** sufficient for a live P5 tool (needs Push + production) or for any **published** result
(ToU). Register the trial to validate the adapter + latency; treat a paid production contract as a
separate later gate. Spend the 1,000-call quota deliberately on a handful of live matches.
Sources: developer.sportradar.com getting-started/{authentication,your-account,make-your-first-call},
tennis/{docs/ig-api-basics,reference/sport-event-timeline,docs/ig-live-match-retrieval,reference/push-feeds}.

---

## 4. Other registrations

- **The Odds API** (`the-odds-api.com`) — register → API key; `/scores` is match-level ~30 s
  (sanctioned coarse anchor only). P5, optional.
- **OSF** (`osf.io`) — register → create a private project → upload `design.md` (SHA
  `502ac01e735e…`) → capture the OSF DOI → set `design.md` `external_doi`. Gives a tamper-evident
  external timestamp for the pseudonymous pre-registration (recommended). Note the SKIE identity-
  hygiene rule: use the pseudonym account, strip real-name metadata.
- **GitHub push** — `git push -u origin main` under the existing `s-koirala` account (no new
  registration; auth = PAT/credential helper).
- **Zenodo** (`zenodo.org`) — register + link GitHub for DOI-minted release tags; publishing stage
  only.

---

## 5. Sequencing

1. **Resolve §1 data substrate** (blocks the empirical verdict).
2. Build the two still-missing pre-verdict pieces (auditor-flagged, not doable pre-data): the
   fetch→fold→fit **walk-forward orchestration**, and the **Phase-4 calendar-block dependence**
   size-correctness + optional-stopping-coverage tests.
3. **Sportradar trial (§3)** only at P5 — the offline P1/P4 gate does not need it.
4. Optional now: **OSF** external freeze (§4); **GitHub push** (§4).
