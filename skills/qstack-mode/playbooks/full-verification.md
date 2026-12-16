# full-verification

Complete the code-first verification route for an existing system with no design to start from.

Read [Layer 0: shared operating rules](../../../docs/layer-0.md). Use the following stage cards in order; inputs pass upstream exits and carry hashes.

1. [S0 — Census of existing code](../../qstack-s0-census/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
2. [S1 — Split obligations and select methods](../../qstack-s1-select/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
3. [S2 — Freeze specifications and contracts](../../qstack-s2-spec/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
4. [S3 — Build an anchored model](../../qstack-s3-model/SKILL.md). Build the Quint model from code against the frozen properties. Deliver that stage's four-cell contract and exit evidence.
5. [S4 — Calibrate and align traces](../../qstack-s4-calibrate-tv/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
6. [S5 — Attack model fidelity and gate strength](../../qstack-s5-redteam/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
7. [S6 — Find and repair bugs](../../qstack-s6-hunt-fix/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
8. [S7 — Upgrade to a proof](../../qstack-s7-prove/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
9. [S8 — Package and maintain regression](../../qstack-s8-package-maintain/SKILL.md). Deliver that stage's four-cell contract and exit evidence.

If a Veil proof is not justified, record the S7 selection and the bounded guarantee with its instance and bounds; do not manufacture a proof requirement. S6 may only be skipped under the new-code rule.

Findings from S6 follow the [exposure gate](../../../docs/exposure-gate.md) per stage: Gates 1 and 3 at S6, Gate 2 at S5, Gate 4 by the coordinator. Only a finding that holds every gate applying to its method is listed as verified (`@github_handle`).

Report all three parts of the [model adequacy readout](../../../docs/model-adequacy.md): S0 census freezes `I_U` and seals the blind set, S3 keeps the anchor map, S4 reports readout 1 and coverage, S5 confirms hazard variants on real code. Grade findings with [danger grading](../../../docs/danger-grading.md) and keep them in the finding-record ledger.

On an upstream defect, send a rollback ticket to that stage; never edit its frozen artifact from a downstream role. The coordinator independently reviews the proof file under the proof gates and reruns the witness, hazard and trace checks.
