# build-provable-core

Build a new small core with a deductive proof and maintained regression.

Read [Layer 0: shared operating rules](../../../docs/layer-0.md). Use the following stage cards in order; inputs pass upstream exits and carry hashes.

1. [S0 — Census of existing code](../../qstack-s0-census/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
2. [S1 — Split obligations and select methods](../../qstack-s1-select/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
3. [S2 — Freeze specifications and contracts](../../qstack-s2-spec/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
4. [S3 — Build an anchored model](../../qstack-s3-model/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
5. [S4 — Calibrate and align traces](../../qstack-s4-calibrate-tv/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
6. [S5 — Attack model fidelity and gate strength](../../qstack-s5-redteam/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
7. [S7 — Upgrade to a proof](../../qstack-s7-prove/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
8. [S8 — Package and maintain regression](../../qstack-s8-package-maintain/SKILL.md). Deliver that stage's four-cell contract and exit evidence.

Use this S6 (find and repair bugs) omission only when the property concerns newly written code going to a Veil proof. Otherwise restore S6. Keep implementation conformance distinct from the design-model theorem. For new code with a design document, prefer [design-first](design-first.md).

Before proof work, freeze the model, the properties and the instance modules. S7 uses the Veil step route: `quint verify --backend veil --proofs`, with supporting invariants as a structure in the Lean proof file, never in the spec. Recheck integrations continuously and require all [Veil proof acceptance gates](../../../docs/gates.md#deductive-proof-acceptance) before packaging a proof claim.

On an upstream defect, send a rollback ticket to that stage; never edit its frozen artifact from a downstream role. The coordinator independently reviews the proof file under the proof gates and reruns the witness, hazard and trace checks.
