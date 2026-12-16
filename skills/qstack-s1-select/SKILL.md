---
name: qstack-s1-select
description: "Choose verification tools and assurance tiers per property using state, scale, ownership and consequences."
---

# S1 — Split obligations and select methods

Read [Layer 0: shared operating rules](../../docs/layer-0.md), this stage and the assigned input bundle.

## Role and write scope

The coordinator owns the design and obligation matrix; the property owner approves the scope.

## 1. Input

Design-first: the settled intake and the property owner's answers from [S0 intake](../qstack-s0-intake/SKILL.md). Code-first: control, data and boundary maps, the settled resource matrix and verified anchors from [S0 census](../qstack-s0-census/SKILL.md). Both with hashes.

## 2. Procedure

1. Read each [unit](../../docs/method-selection.md#units-planes-and-edges) from a resource-matrix row group, or on the design-first route from the intake's state and the atomic steps that change it. Record it in the [unit table](../../templates/unit-table.tsv): resource, writing or holding subsystems, their distinct count `k`, plane, property clauses, pillars, formal classes and methods. Start from the resources, never from combinations of subsystems: a resource with `n` writers or holders has `n(n-1)(n-2)/6` triples, and a census that reaches three-subsystem resources does not call for a model of every triple. Choose each resource's units by steps 4 and 5.
2. Use the [method-selection table](../../docs/method-selection.md#property-classes-and-the-seven-pillars) by plane and formal class. Split by property, not module or processor type: route control questions to a Quint state machine; route data questions to an exhaustive sweep, a pure-function theorem or a differential test on real functions. Give every boundary a [contract card](../../templates/contract-card.md).
3. Pick each property's method from the [Quint methods](../../docs/method-selection.md#quint-methods) and the [method reference](../qstack-quint-verification/references/methods.md): `veil_proof` (a Lean proof through `quint verify --backend veil --proofs`), `model_check` (bounded, naming its instance and bounds), `simulation` (`quint run`), `exhaustive_sweep` or `experiment`. Only `veil_proof` is proved. Every other method is checked and names its instance and bounds. Induction through `--inductive-invariant` does not count as proved, because it rests on SMT without a kernel check.
4. Plan `k <= 3` by default. For resources with more writers, split by deployment tier: default-on writers form the unit; declare the rest as environment or separate units adding one feature each, so a resource yields units per feature added, not per pair or triple of writers. A unit with `k >= 4` is allowed under the [search budget](../../docs/run-review.md#run-order-and-budget). If exhaustive search at the smallest scale reaching the concurrency witness does not finish within that budget, record `over_budget` and do not report an exhaustive result.
5. Order units by the [two danger axes](../../docs/danger-grading.md#use-when-choosing-units), recording `entry_kind` and deployment `tier`; ordinary client traffic under the default configuration comes first.
6. Record each obligation's difficulty, finite or unbounded scale, code ownership, change rate and failure severity.
7. Map ledger, protocol, computation, alignment and fallback guarantees. Identify which row supports each promise and which is weakest.
8. Record each property's method, rationale, available tools and skipped stages. Require S4 and S5. On the design-first route, S3 is skipped because the design model frozen at S2 is the model, and S6 runs only through a code-fault ticket. On a code-first route, skip S6 only for new code destined for a Veil proof.

## 3. Exit checks

- Manually check that every hazardous transition and consumer precondition has an obligation.
- Documented-only: review unit rows against the settled resource matrix, including `k`, plane, property/method routing, boundary contracts, deployment splits and priority order. Record the search budget and `within` / `over_budget` / `not_run` result in the [case playbook](../../templates/case-playbook.md#frame-before-running); keep the unit table consistent with run evidence. `scripts/check_unit_table.py` checks status, evidence, one unit first and gaps against the plan; no budget checker is bundled.
- Account for every gap in the guarantee matrix; no generic checker is bundled.
- Record scope and design approval. Limit each guarantee to its weakest supporting evidence.

## 4. Rollback

Missing maps return to S0 census; a missing intake item or an open silence returns to S0 intake. If no small clean proof core exists, propose the smallest interface separation before proving tangled orchestration code. Use [a rollback ticket](../../templates/rollback.md).

## Concrete Examples

PD KV slot reuse is a state-machine obligation: a bounded `model_check` finds interleavings and is reported as checked with its instance and bounds; an every-size claim needs a `veil_proof` of the design model plus explicit model/code alignment.
