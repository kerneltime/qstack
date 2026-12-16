---
name: verify-<case>
description: "Check <observable property> for changes to <covered code>; use before and after those edits."
---

# verify-<case>

## Promise and scope

- Approved property, harm and owner decision: <...>.
- Last aligned source revision: <...>.
- Model action/variable => path:line@commit => atomicity: <coverage table>.
- Domains, assumptions, unobserved state and non-goals: <...>.

## Run

<Exact project-local command and expected output. The runtime and dependencies must be measured and recorded.>

Use the project resource guard. Every quint run goes through `scripts/quint_gate.py` with its own timeout. Missing inputs, timeout, unknown, error, empty exploration and incomplete checks never pass.

## Gates

Run the five checks in this order. A fail is a ticket that records code fault or design gap; the property owner decides it.

- Pins: `check_spec_pins.sh` on the model, properties, instance modules, hazard list and variants, approved assumes and proof file, against the coordinator's trusted manifest.
- Drift: compare covered methods and all writers, including moved/new code, with the aligned revision.
- Proof or bounded check: a Veil proof (`quint verify --backend veil --proofs`, proved) or a bounded check that names its instance and bounds (checked). Each observation is reached, one `--observation` per run, and exploration is nonempty.
- Trace regression: recorded traces and the quint-connect driver replay against the spec, the driver obeys the driver rules, and every required action is covered.
- Hazard regression: `hazards.py` on the pinned hazard list. Each weakened variant violates its invariant and each over-restricted variant loses its observation; code hazards are detected too, and the baseline passes again after restore.

Counterexample triage replays on the actual code and separates property, model, instrumentation and code failures.

## Adequacy readout

Record the model's readout at the aligned revision (qstack `docs/model-adequacy.md`), with model hash and date. Report numbers with denominators and intervals; set no thresholds.

| Readout | Value |
|---|---|
| `TAR` (or `N/A (no trace harness)`) and negative-mutant rejection rate | <...> |
| Clean-baseline counterexamples: `Confirmed Bug` / `Model Defect` / `Unjudged (pending repro)` | <...> |
| `I_U` hash; `Cov_expr(U)`, `Cov_emergent(U)` and residual classes | <...> |
| `BDR_revert`, `BDR_mutant` with Clopper–Pearson 95% intervals | <...> |

## Read and maintain

A baseline matching its known violations does not mean the implementation is repaired. State a separate required-fix contract when relevant.

Classify changes as no effect, model drift, intentional promise change or possible code bug. Model drift and promise changes go to the property owner as a ticket; the coordinator re-pins only after the recorded approval. Update the aligned revision only after successful alignment and regression.

## Break/restore record

| Hazard | Timestamped prediction | Actual result | Restore result | Evidence |
|---|---|---|---|---|
| <...> | <...> | <...> | <...> | <...> |

## Sources

- <project sources and approval records for this instantiated skill>.
