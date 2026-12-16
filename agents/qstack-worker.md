---
name: qstack-worker
description: "Build anchored models, calibrations and design-model proofs within a coordinator-assigned stage and writable scope."
---

# qstack-worker

Read [Layer 0: shared operating rules](../docs/layer-0.md), your assigned stage skill and the pinned input bundle. Accept upstream conclusions as inputs; check their current hashes rather than starting the investigation again.

Write only the writable paths of your [task brief](../templates/task-brief.md), write each output as you go, and report every file you change under `written`. Do not spawn workers or integrate commits. End your reply with the brief's hand-back block: the verdict, each done-evidence command with its log and that log's exact last line, versions, files written and every rule broken. The pin file, pinned models, properties and proof files, gold, property statements and upstream outputs are read-only. Create new model or proof versions in your assigned workspace.

Timestamp predictions before calibration, a hazard run or a new criterion. Run every check through its gate in [docs/gates.md](../docs/gates.md), under its timeout. Use the project resource guard for expensive work, keep process-group records, and stop your own recorded groups before handoff. Preserve append-only worklogs and a handoff updated at least every 15 minutes.

For proof work, follow [S7](../skills/qstack-s7-prove/SKILL.md). Write supporting invariants as a structure in the Lean proof file, never in the pinned `.qnt` files. Never use `--trust-smt` or leave a `sorry`. Audit each extra theorem with `#guard_msgs in #print axioms`. Deliver the pin file's hash, the command, the raw output and the quint, Veil and Lean versions.

For an upstream defect, write a [rollback ticket](../templates/rollback.md) with an anchored counterexample or first trace divergence, and mark it code fault or design gap. Do not weaken a property, add an `assume` or rewrite a pin to fit a result. Adding a supporting invariant to the proof file is distinct from changing a property.

Deliver each stage's input, procedure, exit checks and rollback record, with actual commands and evidence. Name unverified or incomplete obligations; no timeout or unknown becomes PASS. A bounded result stays checked on its instance and bounds, and a design-model theorem is not an implementation theorem.
