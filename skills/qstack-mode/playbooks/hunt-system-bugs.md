# hunt-system-bugs

Find and confirm defects in existing system code.

Read [Layer 0: shared operating rules](../../../docs/layer-0.md). Use the following stage cards in order; inputs pass upstream exits and carry hashes.

1. [S0 — Census of existing code](../../qstack-s0-census/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
2. [S1 — Split obligations and select methods](../../qstack-s1-select/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
3. [S2 — Freeze specifications and contracts](../../qstack-s2-spec/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
4. [S3 — Build an anchored model](../../qstack-s3-model/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
5. [S4 — Calibrate and align traces](../../qstack-s4-calibrate-tv/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
6. [S5 — Attack model fidelity and gate strength](../../qstack-s5-redteam/SKILL.md). Deliver that stage's four-cell contract and exit evidence.
7. [S6 — Find and repair bugs](../../qstack-s6-hunt-fix/SKILL.md). Deliver that stage's four-cell contract and exit evidence.

Stop at the S6 deliverable: classified, reproducible findings and validated repairs. S7 (upgrade to a proof)/S8 (package and maintain regression) are subsequent work, not implicitly completed.

The [exposure gate](../../../docs/exposure-gate.md) is checked per stage: Gates 1 and 3 at S6, Gate 2 at S5, Gate 4 by the coordinator. Only a finding that holds every gate applying to its method is listed as verified (`@github_handle`).

This playbook takes the hunt track of the [model adequacy readout](../../../docs/model-adequacy.md#tracks): one input-enabled `observation` per branch of each environment stimulus, every witness reached one `--observation` per run, the anchor map and the [S4 agreement record](../../../docs/model-adequacy.md#readout-1-trace-and-baseline-agreement) are required; no historical denominator or blind matrix. `TAR = N/A` is allowed only with the `model only` evidence level under that agreement rule.

On an upstream defect, send a rollback ticket to that stage; never edit its frozen artifact from a downstream role. The coordinator reruns accepted outputs independently.
