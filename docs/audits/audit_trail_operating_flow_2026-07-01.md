# Audit Trail — Operating-Flow Conceptual Doc + Flowchart SVG

This document records the audit-remediate loop over the **conceptual** operating-flow
artifact pair:

- [../operating_flow_2026-07-01.md](../operating_flow_2026-07-01.md) — conceptual/tentative operating-flow description (not a frozen spec, not a pre-registration)
- [../diagrams/operating_flow_2026-07-01.svg](../diagrams/operating_flow_2026-07-01.svg) — standalone operating flowchart SVG

Both artifacts are explicitly conceptual/tentative design sketches. Freezing is
deferred to the plan's pre-registration / design-SHA / new-HID procedure. This trail
covers 2 rounds of multi-auditor review (format, quant, literature-check,
reproducibility-verifier).

Disposition legend:
- **remediated** — blocking finding (round 1) fixed and re-audited.
- **remediated (round 2, unverified)** — round-2 blocking finding fixed; fix not re-audited (loop cap reached).
- **noted** — minor finding recorded, not blocking.

## Findings

| Round | Auditor | Severity | Issue | Disposition |
|---|---|---|---|---|
| 1 | format-auditor | major | Terminal go/iterate/shelve gated SOLELY on secondary CLV metric (SVG:105-109, MD:21), inverting the reframe's primary/secondary ordering; the primary price-free calibration/resolution verdict has no terminal gate node in the live loop. | remediated |
| 1 | quant-auditor | critical | Terminal decision node makes secondary CLV the sole go/shelve gate (SVG:105-115, MD:21); price-free calibration/resolution PRIMARY verdict absent from the terminal decision; contradicts plan P5 decision rule (calibration-pass/CLV-null routes to GO-as-advisory, not shelve). | remediated |
| 1 | quant-auditor | critical | Flow mis-states the signal object: introduces a "standardized outlier signal z_t" (SVG:22-23, MD:17,28) that exists nowhere in scope/plan/test-design; the canonical signal is the LEVEL difference s_t = p̂_t − p_0, and standardizing would silently re-scale the calibration gate, dominance floor, and margin-m selection. | remediated |
| 1 | quant-auditor | major | Persistent-state rationale stated as an UNCONDITIONAL tolerance ("a ~30 s feed lag is immaterial", MD:18), overstating what plan/research license and introducing an unjustified numeric literal; feed tolerance is conditional on measured latency being inside the empirical edge half-life. | remediated |
| 1 | quant-auditor | major | Kelly sizing rule presented as settled (MD:21,35; SVG:69-70) while the plan flags "full Kelly excluded" and "lambda shrinks in Var(q̂)" as UNVERIFIED / pre-freeze-blocking (citation-gated); the "NOT fixed" section omits this load-bearing caveat. | remediated |
| 1 | reproducibility-verifier | major | Revision-tracking claim only partially backed (MD:3): dated-notes half satisfied, but the ADR half references docs/decisions/ which is empty (no ADR, no index, no template); over-states change-control maturity on an otherwise-conceptual doc. | remediated |
| 2 | format-auditor | major | Standalone SVG carries NO conceptual/tentative status banner (SVG:2-3); its `<title>`/`<desc>` describe definitive mechanics, so detached/embedded it presents as a frozen spec, violating the conceptual-framing invariant. | remediated (round 2, unverified) |
| 2 | quant-auditor | major | SVG monitoring box "capture closing line → CLV" (SVG:95-97) has no manual/no-auto-capture qualifier; read in isolation "capture" implies automated price capture, contradicting the manual/advisory-only invariant ("never places or captures anything automatically", MD:20). | remediated (round 2, unverified) |
| 2 | quant-auditor | major | Persistent-state "lagging ok" rationale (MD:18, SVG:42) not reconciled against still-live upstream fast-timescale language (data-sourcing §6a; market-microstructure §2/§3) from the abandoned automated-exchange frame; a cross-checking reader sees an apparent contradiction with no pointer resolving it. | remediated (round 2, unverified) |
| 1 | — (format/quant) | minor | 8 minor items (round 1): label/format nits, SVG annotation polish, and framing refinements noted alongside the blocking findings. | noted |
| 2 | — (format/quant/repro) | minor | 13 minor items (round 2): SVG box wording precision ("capture" vs "records"), missing in-artifact inline citation for Murphy 1973 on the detachable SVG, unpinned "Sportradar frontier" latency attribution (MD:18), empty docs/decisions/ ADR directory, and residual label nits. | noted |

## Residual risk

Round-1 blocking findings (2 critical, 4 major) were remediated and re-audited in
round 2, which confirmed the core reframe invariants are now faithfully encoded: the
offline price-free calibration/resolution (Murphy 1973 Brier decomposition) is the
PRIMARY gate that runs first and can shelve the project; the terminal decision is
two-stage (primary go/shelve on calibration; secondary CLV lower-bound gating only
λ_t scaling, with an explicit honest-but-not-tradable branch); CLV is
secondary/prospective; the signal is the correctly-signed level difference
s_t = p̂_t − p_0; 0–0-only sign discipline (mis-signed break-point bet excluded) holds;
execution is manual/advisory-only. The primary load-bearing citation (Murphy 1973,
*A New Vector Partition of the Probability Score*, J. Appl. Meteorol. 12(4):595-600,
doi:10.1175/1520-0450(1973)012<0595:ANVPOT>2.0.CO;2) is attributed and used correctly
(reliability ↔ calibration, resolution ↔ Brier skill over g(p_0)), with no
reliability/resolution conflation and no malformed-DOI remnant.

Round-2 blocking findings (3 major) were remediated but **not re-audited** (the
3-round agentic-iteration cap was reached), so their fixes are recorded as
"remediated (round 2, unverified)". These were representation defects, not method
defects: the standalone SVG's missing conceptual banner, the "capture closing line"
label's automated-capture ambiguity, and the unreconciled fast-vs-persistent feed-lag
framing.

Remaining residual exposure, none blocking at the conceptual stage:

1. **Upstream unresolved items.** Even method-faithful, the flow depicts a design that
   cannot yet be frozen or executed as drawn: the placeholder (unverified) Kelly
   source, the under-identified p_0 inversion, the un-pinned e-process / betting-fraction
   construction, and an entirely unbuilt reproducibility envelope all remain open in the
   plan and are pre-freeze-blocking there. The λ(Var(q̂)) functional is asserted by
   direction, not derived.

2. **Change-control substrate.** docs/decisions/ remains an empty ADR directory; the
   revision-tracking promise is honestly disclosed as not-yet-instantiated but is
   unbacked until seeded (ADR-0000 template) or the sentence is softened to
   forward-looking intent.

3. **In-artifact citation traceability.** The doc and its explicitly-standalone SVG
   carry the Murphy 1973 anchor only by conceptual reference / markdown link to upstream
   docs; detached, the load-bearing citation is not resolvable from the artifact. Inlining
   a compact citation at first use of the decomposition (and mirroring it into the SVG
   caption/desc) is recommended before any standalone distribution.

4. **Unpinned empirical anchors.** The "Sportradar frontier" latency attribution (MD:18)
   is a named-vendor claim not pinned in-artifact; test-design flags the live-feed finding
   as a placeholder stub, so the latency frontier may not be pinned anywhere — verify
   before relying on it. The drawn gates' empirical anchors (margin m, α) live in the
   plan's pre-registration/multiple-testing config, flagged there as pre-freeze-blocking.

5. **Verification limits.** The SVG was checked as well-formed XML/text, not
   pixel-rendered, so geometric layout fidelity (box overlap, arrow routing) is
   uncertified. Upstream cross-referenced dossiers were taken as-cited, not re-verified
   in this asset-level audit.

Because both artifacts are explicitly and repeatedly framed as conceptual/tentative
(status block MD:3; closing "Nothing in this document constitutes a frozen
pre-registration" MD:35), residual consequence is low at this stage. These residuals
become load-bearing only if the diagram or doc is later cited as the operating contract,
frozen toward a spec, or distributed standalone — at which point the round-2 fixes
should be re-audited and the upstream open items closed.
