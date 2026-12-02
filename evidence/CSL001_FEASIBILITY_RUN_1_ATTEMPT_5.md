# CSL-001 feasibility Run 01, attempt 5: ended by window closure (founder-reported)

**Operation:** SUBUTAI SUB-016. **Activation: NONE.** **Canonical status: none.** Never promoted, resumed or merged.

| Item | Value |
|---|---|
| Collection engine | `97b743f8cb9a9e2ce307b63513c0b02160d95e79` (report_version 5) |
| Supervisor | Inline PowerShell relay, Codex `c3ff4d3` (`execution/CSL001_FEASIBILITY_SUB015_SUPERVISOR.md`) |
| Outcome | **Ended by closure of the window (founder-reported, SUB-016).** CLAIM_BASIS OBSERVED by the founder; not observed by Claude |
| Supervisor lifecycle record, request count, last request, seal or failure | **Not relayed to Claude** |
| Classification | **INCOMPLETE** (no completed sealed collection was reported). If artifacts are relayed later, they will be recorded here without changing the attempt's noncanonical status |

**Relevance (DERIVED; not a root-cause finding for attempt 4):**
- Window closure ends both the collector and the inline supervisor, because they share the console session. The handoff names this limit: "Session or machine termination can also stop the wrapper."
- Window closure is one of the candidate paths listed for attempt 4 (`CSL001_FEASIBILITY_RUN_1_ATTEMPT_4.md` §3). Attempt 4's root cause stays **UNVERIFIED**; attempt 5 neither confirms nor excludes it.

**Preservation:**
- Keep the attempt 5 output and the `.supervisor` directories in place, unmodified.
- Record a post-termination custody inventory (file list with SHA-256), labelled "not a probe seal."
- Keep a read-only copy.
