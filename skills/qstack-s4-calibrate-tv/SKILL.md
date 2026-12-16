---
name: qstack-s4-calibrate-tv
description: "Show the frozen model is not vacuous with the witness and hazard gates, cover required actions, and check real code against the spec with quint-connect and recorded traces."
---

# S4 — Calibrate and align traces

Read [Layer 0: shared operating rules](../../docs/layer-0.md), this stage and the assigned input bundle.

## Role and write scope

Model and trace workers own distinct outputs; the coordinator consolidates the checklist and independently reruns representatives. Nobody edits a pinned file. A failing gate is a ticket, never a fix.

## 1. Input

The pinned model, properties, instance modules, hazard list and approved-assume list from S2, and on the code-first route the anchored model and anchors from S3, with hashes. Real code and recorded traces when they exist.

## 2. Procedure

1. Timestamp predictions. Run every gate through its script; each checks pins first and fails closed.
2. **Witnesses.** Run each witness as its own `quint run --observation=<name>` through the [witness gate](../../docs/gates.md#witness-gate). Only `OBSERVED` passes. Report each as checked with its instance, `--max-steps`, `--max-samples` and seed. A witness that must hold at every size is a theorem in the pinned proof file, audited with `#guard_msgs in #print axioms` ([every-size witnesses](../qstack-quint-verification/references/lean-proofs.md#every-size-witnesses)).
3. **Hazards.** Run the pinned hazard list through the [hazard gate](../../docs/gates.md#hazard-gate). A weakened variant must violate its property; an over-restricted variant must lose its witness. Confirm from the counterexample that the violation takes the altered action. Aggregated over the frozen denominator `I_U`, historical hazard results give the numerators `Cov_expr` and `Cov_emergent` of the [adequacy readout](../../docs/model-adequacy.md#numerators).
4. Repeat two-sided contract calibration at the minimum instance and one increment above it. A component outside the abstraction is unverified, not a pass.
5. **Trace coverage.** Generate traces from the pinned spec with `quint run --mbt --out-itf` and run [trace coverage](../../docs/gates.md#trace-coverage) over the required actions. Zero coverage of a required action fails.
6. **Conformance.** Once code exists, test it against traces from the pinned spec with quint-connect. The driver follows the [driver rules](../../docs/driver-rules.md) and passes [check_driver.py](../../docs/gates.md#driver-rules): no `State = ()`, no catch-all arm, no partial state struct.
7. **Recorded traces.** Check recorded behavior of the real system against the spec with the [trace-conformance checklist](../../docs/trace-validation.md). Keep observation, instrumentation, completion and safety evidence separate. Classify every NOT_CONSUMED at the first divergence; never edit a trace to make it count as accepted. Report [readout 1](../../docs/model-adequacy.md#readout-1-trace-and-baseline-agreement) and clean-baseline counterexamples as `Confirmed Bug`, `Model Defect` and `Unjudged (pending repro)` counts.
8. Complete the [agreement record](../../templates/agreement.tsv) for the pinned baseline and every hazard variant, clause by clause, with `instance`, `backend` and `bounds` on each row. Each hazard row names in `hazard_of` the baseline or control row it alters, at the same instance and bounds, and sets `hazard_reached = yes` only when the counterexample takes the altered action. Resolve differing verdicts before S6 counts anything from this model. A model pass with a code violation is a ticket: code fault to S6, design gap to the property owner. A model counterexample the code does not reproduce needs a directed real-code check that builds its preconditions before it counts. Fix a harness defect and rerun the row.
9. Review every run with [the seven questions](../../docs/run-review.md). Follow [run order and budget](../../docs/run-review.md#run-order-and-budget).

## 3. Exit checks

- Mechanical: every witness `OBSERVED` through the [Quint gate](../../docs/gates.md#quint-gate), one `--observation` per run; every-size witnesses pass [Veil proof acceptance](../../docs/gates.md#deductive-proof-acceptance).
- Mechanical: every hazard row passes the hazard gate; the unaltered model passes.
- Mechanical: [trace coverage](../../docs/gates.md#trace-coverage) reaches every required action.
- Mechanical, once code exists: `check_driver.py` passes on every driver and quint-connect runs green. The rules no script checks are reviewed by hand.
- Mechanical: [scripts/check_agreement.py](../../scripts/check_agreement.py) checks the agreement TSV, including same-clause agreement and each hazard's passing unaltered row at the same instance and bounds. Reviewing `hazard_reached`, evidence and mismatch resolution is partly manual; a nonempty resolution alone does not establish agreement.
- Supply evidence and state covered and untested scope for every trace checklist item.
- Require agreement with the coordinator's clean reruns. Timeout, unknown, error, empty exploration, an unreached witness and zero coverage of a required action cannot pass.
- Complete S4 even when an S7 proof is planned.

## 4. Rollback

Return a wrong property to S2 as `Fault: design gap`, and an overly narrow or broad model to S3 on the code-first route or to S2 on the design-first route. Repair instrumentation errors and record new traces within S4. Send real code failures to S6 as `Fault: code fault`. Carry the trace hash, event index and source anchor. Use [a rollback ticket](../../templates/rollback.md).

## Concrete Examples

The [two-phase commit example](../../examples/verify-two-phase-commit/SKILL.md) runs its witnesses one per run and its two hazard variants: committing without votes violates `consistency`, and a coordinator that never aborts loses the `abortedReached` witness. A model can pass every gate while rejecting a real trace; diagnose the first divergence before using that model to justify a repair.

