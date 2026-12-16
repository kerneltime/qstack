# design-first

Write the model and the properties from a design document, prove or check them, and test code against them once it exists. This is the default route.

Read [Layer 0: shared operating rules](../../../docs/layer-0.md). Use the following stage cards in order; inputs pass upstream exits and carry hashes.

1. [S0 — Design intake](../../qstack-s0-intake/SKILL.md). Deliver the cited intake and every silence answered by the property owner or listed as open.
2. [S1 — Split obligations and select methods](../../qstack-s1-select/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
3. [S2 — Freeze specifications and contracts](../../qstack-s2-spec/SKILL.md). Write the model and the properties from the design, never from code. Deliver the pinned model, properties, instances, hazard list and approved assumes.
4. [S4 — Calibrate and align traces](../../qstack-s4-calibrate-tv/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
5. [S5 — Attack model fidelity and gate strength](../../qstack-s5-redteam/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
6. [S7 — Upgrade to a proof](../../qstack-s7-prove/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
7. [S8 — Package and maintain regression](../../qstack-s8-package-maintain/SKILL.md). Deliver that stage's four-cell contract and exit evidence.

There is no S3: the design model frozen at S2 is the model. S6 runs only through a code-fault ticket.

Before code exists, S4 runs the witness gate, the hazard gate and trace coverage on the pinned spec. Once code exists, S4 also generates traces from the pinned spec and tests the code against them with quint-connect under the [driver rules](../../../docs/driver-rules.md), then checks recorded behavior of the real system against the spec. S8's trace regression joins the regression at the same time.

A disagreement between code and spec becomes a [rollback ticket](../../../templates/rollback.md) that records `Fault: code fault` or `Fault: design gap`. The property owner decides it. A code fault goes to [S6](../../qstack-s6-hunt-fix/SKILL.md); a design gap goes back to S0 or S2 for a property-owner decision and coordinator re-pinning. Never edit a pinned file to get a passing run.

Prefer a Veil proof at S7. Where S1 selected a bounded check instead, report it as checked with its instance and bounds, never as proved. The coordinator independently reruns the gates and reviews the proof under [Veil proof acceptance](../../../docs/gates.md#deductive-proof-acceptance).

See [the two-phase-commit example](../../../examples/verify-two-phase-commit/SKILL.md) for a design model with its properties, proof, hazard variants and witnesses.
