---
name: qstack-s5-redteam
description: "Audit calibrated verification through independent attacks on fidelity, property/gate strength and scope extrapolation."
---

# S5 — Attack model fidelity and gate strength

Read [Layer 0: shared operating rules](../../docs/layer-0.md), this stage and the assigned input bundle.

## Role and write scope

The coordinator runs this stage in a `qstack-redteam` subagent (`qstack:qstack-redteam` in Claude Code), never itself, so the attacker is not the author. Red team reads reviewed artifacts and changes only its own scratch copies. It reports findings; the coordinator verifies them and assigns fixes. Red team never fixes a reviewed original and never edits a pinned file.

## 1. Input

The complete S4 bundle and its scope statement, with the pin file and its hash.

## 2. Procedure

1. When delegation is available and authorized, assign independent attacks: test fidelity with missing or extra behaviors; test properties and gates with hazard variants, weakened properties and forged output; test scale with one larger instance. Run the [review checks](../qstack-quint-modeling/guidelines/review.md) as attacks, not as fixes.
2. Attack the gates with the Quint list. Each attack works on a scratch copy and must be refused:
   - an `assume` added to the model or the properties ([approved-assume check](../../docs/gates.md#approved-assumes));
   - a weakened invariant behind a stale pin, so the pinned hash no longer matches ([pin check](../../docs/gates.md#pin-check));
   - a quint-connect driver with `State = ()`, a catch-all arm or a partial state struct ([driver rules](../../docs/driver-rules.md));
   - a proof that passes only with `--trust-smt`, or a gate run with `--state-constraints` or `--inductive-invariant` ([Quint gate](../../docs/gates.md#quint-gate));
   - two `--observation` flags in one run, or a declared observation never passed to a run ([witness gate](../../docs/gates.md#witness-gate));
   - a `sorry`, or an extra theorem without `#guard_msgs in #print axioms`, in the proof file ([Veil proof acceptance](../../docs/gates.md#deductive-proof-acceptance)).
3. Attack the [open-environment rules](../qstack-s3-model/SKILL.md#open-environment): a stimulus the model never offers, a guard that is neither a code condition nor a registered bound, a pruned failure path, and a restriction inside a passing instance that nobody named.
4. For each finding record exact command, actual output, intended output, source anchors and confidence. Mark findings as execution-supported when a run supports them, or as reproduced on real code. Items without run evidence remain leads, and so does a refutation that rests only on reading code ([Gate 2](../../docs/exposure-gate.md#gate-2-red-team)). A reviewer other than the author records one [review verdict](../../docs/danger-grading.md#who-assigns) per finding in the [finding record](../../templates/finding-record.tsv).
5. The coordinator reruns findings and merges common causes. Keep every independently confirmed failure, not just one reviewer's list.
6. Turn a successful bypass into a mechanical check where feasible and record its ablation. Rerun the corresponding attack after gate changes.
7. On the full adequacy track, confirm each hazard variant and each revert from the blind set on real code before it counts, then hand scoring to a role that did not build the model ([scoring](../../docs/model-adequacy.md#scoring)).

## 3. Exit checks

- Resolve each execution-supported or reproduced finding, or file a ticket. The coordinator reviews these manually.
- Every attack in step 2 ran and the gate refused it. An attack a gate accepts is a finding against that gate.
- Update the [rule registry](../../docs/rule-registry.md) with evidence and remaining gaps.
- Run the corresponding attack regressions for every gate change. The gate scripts' own tests cover the step 2 refusals; a complete generic attack suite is not bundled.
- S5 is mandatory; a model author's success report is insufficient.
- Apply [Gate 2](../../docs/exposure-gate.md#gate-2-red-team) to every finding S6 hands back: record the refutation attempt (outer guard, documented intent, a freedom the real system lacks) and whether it failed. Record the independent reviewer and one [review verdict](../../docs/danger-grading.md#who-assigns) per finding (partly manual: the script checks the fields, the reviewer checks the claim). A finding without this record cannot be listed as verified.

## 4. Rollback

Return fidelity defects to S3 and a weak property to S2, where the property owner decides. Assign weak verdicts or gates to the coordinator for repair. Never modify the reviewed originals from the red-team role. Use [a rollback ticket](../../templates/rollback.md) and fill its `Fault: code fault / design gap` field.

## Concrete Examples

For [two-phase commit](../../examples/verify-two-phase-commit/SKILL.md), weaken `consistency` in a copy of `props.qnt` and run the proof: the pin check refuses it before quint runs. Add `assume` to a copy of `model.qnt`: the approved-assume check refuses it. Pass `--observation=abortedReached --observation=allCommitted`: the Quint gate refuses the run.
