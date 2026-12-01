# CSL-001 outcome-blind feasibility pilot: implementation specification (P-1 to P-6)

Status: specification for GPT closure review. `pilot/run_pilot.py` is **not yet written**. It is written after this specification is accepted. Activation: NONE.

## 1. Purpose

Fix the frozen parameters that depend on data (h̃, k gate, notional, N_B) without computing any quantity that reveals ERG's or the strategy's economic performance.

## 2. Inputs

- **Pilot window:** the 90 UTC days ending at the probe end date. These are historical, exposed data.
- **Data:** canonical snapshots from the canonical feasibility pipeline (Codex-owned; read-only, no keys), stored outside the clone and hashed.
- **Code:** the same `grid`, `signals` and `erg` modules that the evaluation will use, at a pinned commit, so the pilot exercises the real definitions.

## 3. Computations

| ID | Computes | Uses | Output (whitelisted) |
|---|---|---|---|
| P-1 | Grid quality over the pilot window | Bars | Missing share, zero-volume share, longest gap, days > 20% missing |
| P-2 | v0.2 §4 opportunity timing | Bars, SMA sums | Opportunities per day (mean, quantiles, per-day counts); holding durations in slots (distribution); exit-reason counts; `GAP_EXPOSURE` count. **No prices at entry or exit are output.** |
| P-3 | v0.2 §5 quote rules at each P-2 entry and exit time; gating thresholds in P-3a below | Quotes | Valid-quote coverage; `NO_VALID_QUOTE` and `INSUFFICIENT_SIZE` shares at $500, $1,000 and $3,000; spread quantiles; **h̃ = median half-spread at λ**; exit-flag shares |
| P-4 | Dispersion of net episode returns, **from random episodes, not strategy trades** | Bars | σ_ep, excess kurtosis, number of episodes. Episodes: E = 20,000 start slots drawn uniformly (pilot seed) among slots preceded by 51 consecutive present bars; each duration drawn from the P-2 duration distribution; return = close-to-close bar return minus c_rt, then demeaned. The mean is computed internally for demeaning and is **not output** |
| P-5 | ERG labels at P-2 opportunity times | Bars | Acceptance rate a at k ∈ {0.5, 0.75, 1.0, 1.5, 2.0}; lag-1 autocorrelation ρ_A of the label sequence at k = 1.0; zero-volume share in ERG windows |
| P-6 | Synthetic power and size of the full v0.2 §11.2 rule | Outputs of P-2 to P-5 only | Power and size table by (n, ρ, θ); recommended N_B; n_feasible; feasibility verdict |

### P-3a: signal-time quote coverage requirements (SUB-001; level 3, execution-model validity)

Feasibility (PR-2, PR-5) measures quotes at 2,000 pre-set closes. **It does not establish coverage at strategy signal times**, which may cluster in volatile periods. P-3a measures signal times directly, against thresholds fixed now, before any pilot run.

**Population and timing:**
- **Entries:** every P-2 opportunity in the pilot window, measured at τ_t + λ.
- **Exits:** every P-2 exit time, measured at τ_exit + λ.
- Quote request window per time: [τ − 60 s, τ + 120 s].
- Prevailing-quote and validity rules: v0.2 §5.2 exactly. Causal boundary: v0.2 §5.0.

| ID | Measure (λ = 10 s gating; 0 and 60 s reported) | Denominator | PASS iff |
|---|---|---|---|
| P-3a.1 | Entry valid-quote coverage | All P-2 entry opportunities | ≥ 0.95 |
| P-3a.2 | Exit valid-quote coverage at τ_exit + λ (no delay) | All P-2 exits | ≥ 0.95 |
| P-3a.3 | Entry unfillable share (no valid quote, or ask size < q) at the chosen notional | All P-2 entry opportunities | ≤ 0.20 (matches v0.2 §10.1) |
| P-3a.4 | Median spread at valid entry quotes | Valid entry quotes | ≤ 25 bps |
| P-3a.5 (diagnostic) | Signal-time coverage minus feasibility PR-5 coverage at λ = 10 s | — | Reported. A shortfall above 5 percentage points is flagged as signal clustering in poor-quote periods |

**Outcomes:** PASS / FAIL / UNVERIFIED, with the semantics of `FEASIBILITY_REQUIREMENTS.md` §3. Any FAIL in P-3a.1 to P-3a.4 means the v0.2 §5 fill model is not supported at signal times. The founder decides (notional via FD04, λ via FD10, or termination) **before freeze**.

**Label separation:** P-3a statistics are computed over **all** opportunities. They are **never** split by ERG label. Spread, size or fillability split by label would be a cost component of the C-versus-B contrast, which is outcome-adjacent and prohibited before the evaluation. (This tightens v0.2 §13, which allows such splits only in the frozen evaluation.)

### Prohibited computations

The pilot code MUST NOT compute, store, print or log any of the following:

- any strategy trade's price-based return or P&L;
- any statistic that combines ERG labels with any return (including the P-4 episode returns, which are never labelled);
- any B, C or D outcome, or any contrast between them.

A test scans the code for these, and a second test checks that the output JSON keys are exactly the whitelist.

## 4. P-6 synthetic generator

For each grid point (n, ρ, θ) with n ∈ {150, 200, …, 1,000}, ρ ∈ {1.0, 1.5, 2.0} and θ ∈ {0, MEI}:

1. **Days and counts.** Build a day sequence by stationary resampling (L = 5) of the pilot's per-day opportunity counts until n opportunities exist. Truncate the last day.
2. **Labels.** Use a two-state Markov chain over the opportunity sequence with stationary acceptance rate a and lag-1 autocorrelation ρ_A, both from P-5 at the chosen k.
3. **Noise.** Draw ε for each opportunity by stationary day-block resampling of the demeaned P-4 episode returns, which are grouped by their start day.
4. **Heteroskedasticity.** Scale accepted ε by s_acc and rejected ε by s_rej, with s_acc/s_rej = ρ and a·s_acc² + (1 − a)·s_rej² = 1, so pooled dispersion stays at σ_ep.
5. **Means.** μ_rej = −c_rt/2 (base scenario, declared assumption) and μ_acc = μ_rej + θ/(1 − a), so that E[r | A = 1] − E[r] = θ. Stress scenario: μ_rej = −c_rt/4.
6. **Decision.** Apply the full §11.2 rule including the §10.1 adequacy gate (non-simulable items are taken as passing), with reduced replicate counts disclosed: J = 199 uniform draws, exhaustive circular shifts, and R = 199 bootstrap replicates.

**Replication.** 200 replicates per grid point for screening, then 2,000 at the candidate N_B and at the next grid point below it.

**Binding rule (v0.2 §10.3).** N_B is the smallest n with power ≥ 0.80 at θ = MEI for every ρ (base scenario), and size ≤ 0.05 + 2 × MC SE at θ = 0. Report both scenarios.

**Feasibility.** n_feasible = (P-2 mean daily opportunities) × 180 × (1 − P-3 entry-unfillable share at the chosen notional). If N_B > n_feasible, the verdict is INFEASIBLE_AS_SPECIFIED and the case goes to the founder (FD05).

**Declared model limits.** Random-episode dispersion stands in for crossover-trade dispersion. ρ is bounded by a grid, not measured. The μ_rej scenario is an assumption, and it drives the power of the C − B component of the rule (see freeze blocker FB-11).

**Dependencies.** numpy is permitted for P-6 only, pinned in `pilot/requirements.txt` and hash-locked. Everything else is standard library.

## 5. Tests required before the pilot runs

- **Whitelist:** output keys equal the specification table exactly.
- **Prohibition scan:** no function in `run_pilot.py` receives both an ERG label array and a return array.
- **No look-ahead:** perturbing bars after t leaves P-2 opportunities and P-5 labels at t unchanged.
- **Determinism:** the same snapshot and seed give byte-identical output.
- **Generator checks:** realised a, ρ_A, ρ and θ in synthetic ledgers match their targets within MC error.
- **Size check:** with θ = 0 and ρ = 1, simulated size is within 0.05 ± 0.02.

## 6. Commit

Outputs are sealed outside the clone. Only the whitelisted `PILOT_REPORT.json`, its seal and `PILOT_REPORT.md` are committed (commit Q, v0.2 §12.1).
