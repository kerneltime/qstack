---
name: qstack-s3-model
description: "Code-first only: build a Quint model anchored to pinned code, without hiding interleavings or adding unapproved assumes."
---

# S3 — Build an anchored model

Read [Layer 0: shared operating rules](../../docs/layer-0.md), this stage and the assigned input bundle. This stage is code-first only. On the design-first route the design model frozen at S2 is the model, and there is no S3.

## Role and write scope

The worker owns a new model version and append-only notes, never upstream pins, the frozen properties or gold expectations.

## 1. Input

Frozen properties, instance modules and the hazard list from S2, and maps from [S0 census](../qstack-s0-census/SKILL.md), with hashes.

## 2. Procedure

1. Fill [the case playbook](../../templates/case-playbook.md). Follow [from-code](../qstack-quint-modeling/guidelines/from-code.md) for the modelling method; this card owns the exit checks. Write each modelled guard and state update as a named Quint action, and bind it to source lines and revision in the [anchor map](../../docs/model-adequacy.md#anchor-map). List every write site of in-scope state and its status in `anchors.tsv`.
2. Extract constants from pinned source when possible; do not let a correct verdict hide a transcribed constant error.
3. Preserve atomicity as the code has it: two separately visible shared writes are two actions. Name every action; make `step` their `any`; keep an explicit legitimate terminal action so a stuck state shows as an empty or short trace.
4. Use `nondet` for every choice the code leaves to the scheduler, the network or the environment. Do not narrow a `nondet` domain below what the code allows.
5. Write historical bugs and repairs as hazard variants of the model, one per file, with the expected result in the hazard list. A historical variant needs a real historic revision; any other is an ordinary hazard variant.
6. Give critical paths witnesses as Quint `observation`s ([witness gate](../../docs/gates.md#witness-gate), [anti-vacuity checks](../../docs/exposure-gate.md#anti-vacuity-checks)). When a property concerns concurrent requests or actors, one witness must show two in flight at once; if no passing run reaches it, report the result as `serial only`.
7. Add no `assume`. An assumption the model needs goes to the property owner as a ticket; once approved it is listed in `APPROVED.tsv` and pinned.
8. Model the environment by the rules below.

### Open environment

Model each external stimulus `E` (cancel, disconnect, session close, admin pause, cache flush, weight update, timeout expiry) as an `env_*` action and the engine's responses as `engine_*` actions; one action may carry both when the code dispatches them together.

| Rule | Requirement |
|---|---|
| Input enabled | For each `E`, while the environment's own finite budget lasts and the object exists from the client's side, some action takes `E`: handles it now, records it as pending, or rejects it by a code branch. Give each branch an `observation` and run each as its own witness, so a branch the model never takes fails. |
| Guard rule | Every guard of every action, `engine_*` included, is either the condition the code evaluates at its `file:line@commit` anchor or a registered finite bound in an instance module. Anything else is illegal pruning; keep real failure paths, such as a full allocator raising or asserting. |
| Caller contracts | Restrict a call order only when the engine's documentation forbids it and the code rejects it. Name the restriction `envContract_<name>`, quote the documentation verbatim with its source in the anchor map, and run a control without it. Report a violation in that control as a robustness finding outside the documented contract. |
| Fairness | Temporal properties assume fairness on `engine_*` actions only. Environment actions get none except in a named control. Every liveness check bounds the environment: a finite total of arrivals, or a named constant after which it stops. |
| Restrictions | Named environment timing restrictions follow the [asymmetric rule](../../docs/run-review.md#environment-restrictions-and-freedoms): hunt and control runs only, never a run reported as passing. |

## 3. Exit checks

- Mechanical: [scripts/check_anchors.py](../../scripts/check_anchors.py) validates citations in [anchors.tsv](../../templates/anchors.tsv) and, with `--fields` and `--paths`, lists Python writes missing from the reverse map. Writer completeness outside its supported syntax remains partly manual; review the documented limits.
- Mechanical: the model and every instance pass the [Quint gate](../../docs/gates.md#quint-gate) on the frozen properties. Report each run as checked with its instance and bounds.
- Mechanical: `scripts/check_assumes.py ROOT PINS APPROVED` passes; the model adds no `assume` ([approved assumes](../../docs/gates.md#approved-assumes)). The scan is lexical, not a Quint parser.
- Review action boundaries, named actions and the terminal action manually. Review each guard against its anchor or registered bound; this is partly manual.
- Confirm that frozen inputs remain unchanged; the pin check passes before every run.

## 4. Rollback

A missing writer returns to S0 census with its source location. A contract defect returns to S2. Do not patch upstream artifacts to fit the new model. Use [a rollback ticket](../../templates/rollback.md).

## Concrete Examples

In a PD KV slot lifecycle, dequeue accounting and the following status check may be separately visible. Preserve that interleaving as two Quint actions instead of merging both into one.
