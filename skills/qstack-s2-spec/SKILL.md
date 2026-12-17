---
name: qstack-s2-spec
description: "Derive observable contracts, calibrate both legal and illegal behavior, then freeze the owner-approved Quint model, properties, instances and hazard list under pins."
---

# S2 — Freeze specifications and contracts

Read [Layer 0: shared operating rules](../../docs/layer-0.md), this stage and the assigned input bundle.

## Role and write scope

The coordinator writes top-level promises and the pin file, the pin file only after the property owner's recorded approval. The property owner approves them. Workers supply anchored evidence and staged proposals.

## 1. Input

The approved S1 design and obligation matrix. On the design-first route, also the settled intake from [S0 intake](../qstack-s0-intake/SKILL.md).

## 2. Procedure

1. Write a short, reviewable statement of observable consequences and explicit non-goals. Use [contract discovery](../../docs/contracts.md) and [the card template](../../templates/contract-card.md). Name each property clause's pillar and formal class from [property classes](../../docs/method-selection.md#property-classes-and-the-seven-pillars); the class decides the checker and whether fairness is needed.
2. Require top-level decomposition plus historical bugs or consumer requirements. Scan all seven consumer-precondition categories.
3. Write the model and the properties as two Quint files: the model `.qnt` and a properties `.qnt` that imports it. On the design-first route, write both from the design, never from code; this model is the model, and no S3 follows. Follow [qstack-quint-modeling](../qstack-quint-modeling/SKILL.md) for the how-to. Write instance modules that fix the constants for bounded runs. Add no `assume` the property owner has not approved by name.
4. Write the hazard list: one row per hazard variant with its expected result, `violates` its property for a weakened variant or `loses` its witness for an over-restricted variant, in the [hazard gate](../../docs/gates.md#hazard-gate) format. Write each witness as a Quint `observation`.
5. Calibrate negative examples, legal edge behavior, witnesses and minimum scale before freezing. S4 repeats calibration on the complete model. A clause that will be checked on real code carries the [four parts of a clause check](../../docs/contracts.md#checks-derived-from-a-clause): its input dimensions, a second oracle, refusal of a documented operation counted as failure, and triage before counting.
6. Expose environment assumptions and ambiguous semantics as sourced switches. State which interpretation each claim requires. A design silence goes back to the property owner, never into a default.
7. A non-author reads each property in plain English against the design or contract card and records the reading: a `qstack-redteam` subagent, or a person other than the author.
8. Freeze after the property owner's recorded approval: the model `.qnt`, the properties `.qnt`, the instance modules, the hazard list with every variant, the approved-assume list and, once S7 accepts it, the Lean proof file. The coordinator writes the pin file and passes every required file to `check_spec_pins.sh`. On the code-first route, S3 builds the code-anchored model against the frozen properties and the ideal model of the [three artifacts](../../docs/contracts.md#three-artifacts). Supporting invariants for a proof go in the Lean proof file, never in the spec. Every gate checks pins before it runs.

## 3. Exit checks

- Check approval, provenance, consumer scans and calibration records for completeness. This is partly manual.
- Require `scripts/check_spec_pins.sh ROOT PINS FILE...` to succeed on every required file ([pin check](../../docs/gates.md#pin-check)); it compares pinned bytes mechanically.
- Mechanical: `scripts/check_assumes.py ROOT PINS APPROVED` passes ([approved assumes](../../docs/gates.md#approved-assumes)).
- Mechanical: before freezing, run `scripts/check_names.py SOURCE CLAUSES.tsv --column SENTENCE_COLUMN` on every table whose clauses or instance sentences name code; it refuses a sentence naming a class, function or field that does not exist in the pinned source, such as an abbreviated class name ([name check](../../docs/gates.md#name-check)). Correct the sentence from the source, never the other way round.
- Run the [hazard gate](../../docs/gates.md#hazard-gate) on the frozen list: every weakened variant violates its property, every over-restricted variant loses its witness, and the unaltered model passes. These runs do not grant approval.

## 4. Rollback

Report an overly strong property or missing assumption with [a rollback ticket](../../templates/rollback.md); a finding reviewed as `spec_defect` ([review verdicts](../../docs/danger-grading.md#who-assigns)) arrives the same way, as `Fault: design gap`. Stage the change, compare full regressions, obtain a new property-owner decision, then let the coordinator independently rerun and re-pin. A property change requires the proof to be rerun in full and accepted again. Old proof results do not carry over. Never edit a pinned file to get a passing run.

## Concrete Examples

For two-phase commit, the [example](../../examples/verify-two-phase-commit/SKILL.md) freezes `model.qnt`, `props.qnt`, `instance.qnt`, `hazards.tsv` with its two variants, `APPROVED.tsv` and `Proof.lean` in one pin file. A posted commit must not disappear from the model; revise it only through the property owner and coordinator.
