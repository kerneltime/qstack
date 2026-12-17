---
name: qstack-s7-prove
description: "Prove pinned design-model properties for every size with a Veil step-route Lean proof checked through quint verify, after calibration and red team."
---

# S7 — Upgrade to a proof

Read [Layer 0: shared operating rules](../../docs/layer-0.md), this stage and the assigned input bundle.

## Role and write scope

Proof workers own the proof file and its helper Lean files in the assigned workspace. The coordinator owns the property statements, the `--invariants` list and the pin file. The model and the properties are read-only.

## 1. Input

The calibrated model selected in S1, after S4 and S5, with no unclassified mismatch between model and code. The pin file covers the model `.qnt`, the properties `.qnt` and every imported module. The property owner has approved the properties to prove.

## 2. Procedure

The method reference is [Writing Lean proofs](../qstack-quint-verification/references/lean-proofs.md). This card owns the order, the exit checks and the rollback.

1. Use the [step route](../qstack-quint-verification/references/lean-proofs.md#the-step-route). The proof file loads the pinned spec with `quint_module` and states its steps with `#gen_steps`. Do not offer the SMT route: it needs supporting invariants in the spec's main module, which would change a pinned file.
2. Write the supporting invariants as one Lean `structure` in the proof file, with the approved property as one field. Prove `Init` gives the structure and each step preserves it, then project the property out. Never move a supporting invariant into the `.qnt` files to ease the proof.
3. Run the proof through the [Quint gate](../../docs/gates.md#quint-gate):

   ```sh
   qstack gate quint-gate --pins PINS --require model.qnt --timeout 1800 \
     verify props.qnt --backend veil --main props --invariants <approved properties> --proofs Proof.lean
   ```

   Add `--temporal <names>` only for approved temporal properties. `--invariants` names exactly the approved properties. The gate refuses `--trust-smt`, `--state-constraints` and `--inductive-invariant`; never ask for them.
4. Close lemmas with `grind` where it works, and split a step by action as the reference shows when it does not. A `sorry` anywhere in the proof file fails the run.
5. State each extra theorem, such as an [every-size witness](../qstack-quint-verification/references/lean-proofs.md#every-size-witnesses), in the proof file. Put `#guard_msgs in #print axioms <name>` beside each one. The expected text lists only `propext`, `Classical.choice` and `Quot.sound`.
6. Once the run passes and an independent reviewer (a `qstack-redteam` subagent, or a person other than the author) accepts the result, the coordinator adds the proof file to the pin file, after the property owner's recorded approval. From then on the proof file is read-only like the spec.

## 3. Exit checks

- Pass every gate of [Veil proof acceptance](../../docs/gates.md#deductive-proof-acceptance): pinned statement, approved premises, kernel check, audited extra theorems and result identity.
- `VERDICT PASS` from the Quint gate. A timeout, an unknown, an error, a `sorry` or a missing audit line is incomplete, never PASS.
- Report the root statement verbatim: the property names passed to `--invariants`, their text in the pinned properties file and every approved `assume`.
- Bounded stays bounded. A `quint run` or a bounded model check is "checked" on its instance and bounds; it never becomes a premise of the proof and is never called "proved".
- The proved object is the design model. Describe implementation evidence as validation against that model, with its alignment limits.
- The proof file is in the pin file, and the pin check passes.

## 4. Rollback

Send a reachable counterexample to an invariant to S6. Return a missing premise or a property change to S2, where the property owner decides and the coordinator re-pins; do not inherit the old acceptance result. If no supporting invariant closes the proof, revisit S3 or report the property as checked only. Use [a rollback ticket](../../templates/rollback.md) and fill its `Fault: code fault / design gap` field.

## Concrete Examples

The two-phase-commit example's [`spec/Proof.lean`](../../examples/verify-two-phase-commit/spec/Proof.lean) proves `consistency` for every set of participants on the step route, and proves the every-size witness `aborted_witness` with its `#guard_msgs in #print axioms` audit. The [example card](../../examples/verify-two-phase-commit/SKILL.md) gives the command. A theorem about an atomic model step does not establish atomicity in the implementation.
