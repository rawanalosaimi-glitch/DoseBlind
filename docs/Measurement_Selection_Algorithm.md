# Measurement-Selection Algorithm (`ai/selection.py`)

**Physical action.** The complete rigid array is translated by t = (Δx, Δy); individual detectors never move.
Candidates: all t on a 1 mm grid in [0, m)² except (0, 0), m = min(spacing, permitted shift). Because the lattice
is periodic, [0, s)² contains every distinct sampling pattern. Equal budget: one supplementary measurement.

| Strategy | Weight w(x) used in J(t) = Σ w(x) K_t(x) | Uses residuals | Learned |
|---|---|---|---|
| single | – (no supplementary measurement; 1 measurement total) | – | – |
| random | uniform random candidate (seeded per scenario) | no | no |
| fixed_half | t = (s/2, s/2) (closest feasible) — the established shifted-measurement practice | no | no |
| heuristic_geom | (g/s)·(1 + ‖∇D_ref‖ / median gradient) | no | no |
| heuristic_resid | heuristic_geom · (1 + |IDW residual| / τ) | yes | no |
| **ai** | p(x) + 0.01·g/s, p = calibrated ensemble probability of an *undetected* out-of-tolerance deviation | yes | **yes** |
| ai_gated | uses the `ai` shift t* only if its status is `ok`, otherwise the half-spacing shift (pre-specified in `Confirmatory_Protocol.md`) | yes | **yes** |
| oracle | 1[|δ(x)| ≥ τ] (ground truth) — **evaluation-only upper bound, not deployable** | – | – |

**Kernel.** K_t(x) = exp(−d_t(x)²/2ρ²), ρ = 2 mm + a/2, d_t computed analytically from the lattice periodicity.

**Inconclusive output.** For the AI strategy the recommendation carries a status:
* `low_evidence` if max p < 0.10 — no region-specific evidence; the choice is effectively geometric;
* `not_distinguishable` if J(t*) / J(half-shift) < 1.05 — not clearly better than the standard shift;
* `ok` otherwise.
The status is shown in the app; the experiment still executes t* so that all strategies are evaluated identically,
and the distribution of statuses is reported. On the confirmatory set the status was inconclusive in 586/600
scenarios (see `Validation_Report.md` §5). `ai_gated` is the conservative way to act on the status.

**Why the trained model is separate from the optimiser.** The optimiser (risk-weighted coverage) is a transparent,
deterministic rule. The *learned* part is p(x); the ablation (`heuristic_geom`, `heuristic_resid` vs `ai`) isolates
whether learning p(x) adds value over hand-crafted weights with the same optimiser. On the confirmatory set it did
not: AI 0.906, geometry heuristic 0.908, residual heuristic 0.904.
