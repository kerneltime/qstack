---
name: qstack-s0-intake
description: "Read a design document into actors, messages, state, failure assumptions and atomic steps, each tied to a design section, and turn every silence into a finding for the property owner."
---

# S0 — Design intake

Read [Layer 0: shared operating rules](../../docs/layer-0.md), this stage and the assigned input bundle. This is the design-first S0. The code-first route uses [S0 census](../qstack-s0-census/SKILL.md).

## Role and write scope

Intake workers own separate output directories. The design document is read-only. The coordinator settles the intake and sends every silence to the property owner. Nobody writes Quint, properties or runs in this stage.

## 1. Input

A design document at a fixed hash, and the property owner's earlier answers when available.

## 2. Procedure

1. Brief each intake unit from the [design intake template](../../templates/briefs/design-intake.md). The method is the requirements intake of [from-requirements](../qstack-quint-modeling/guidelines/from-requirements.md); this card owns the order, the exit checks and the rollback.
2. Extract the actors, messages, state, failure assumptions and atomic steps into `INTAKE.tsv`. Each row names the design section that states it and quotes the sentence exactly.
3. Record each atomic step's guard, effect and grain: one indivisible step, or steps whose interleaving matters.
4. Write every silence to `SILENT.tsv`: something the design does not say that changes the state shape or what a step does. A silence is a finding for the property owner. Never fill it with a default.
5. Send the silences to the property owner. Record each answer with its date and add it to the intake as a cited row. A silence the property owner leaves open stays open and blocks every property that depends on it.
6. For a key design, have two workers write the intake independently and compare them as in [two writings](../qstack-mode/playbooks/coordinate.md#two-writings-for-key-units).

## 3. Exit checks

- Mechanical: the brief's done-evidence command reports `bad_kinds=0 untied=0 kinds=5`.
- Every row cites a design section and an exact quote. A row without them is a silence.
- Every silence has the property owner's recorded answer or is listed as open, with the properties it blocks.
- Partly manual: a non-author reads each row against its quoted section.

## 4. Rollback

A silence found later, in S1 to S5, returns here as a finding for the property owner. A wrong quote or a missing step returns here with the design section. Use [a rollback ticket](../../templates/rollback.md) with `Fault: design gap`.

## Concrete Examples

For two-phase commit, the design names the coordinator and the resource managers, the prepare, commit and abort messages, and each manager's state. If it never says what a manager does after the coordinator crashes, that is a silence for the property owner, not a timeout chosen by the worker.
