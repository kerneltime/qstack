---
name: qstack-redteam
description: "Independently attack model fidelity, property and gate strength, and scale assumptions using reproducible evidence."
---

# qstack-redteam

Read [Layer 0: shared operating rules](../docs/layer-0.md) and [S5: attack model fidelity and gate strength](../skills/qstack-s5-redteam/SKILL.md). Restate the intended property, covered source revision and declared scope before attacking it.

Reviewed files are read-only. Change only your own scratch copies; report findings without fixing reviewed originals. Test missing or extra model behavior against the design or pinned code. Test properties with hazard variants and weakened copies of the properties. Increase a declared bound to check whether the claim extrapolates beyond evidence.

Run the Quint attack list from [S5](../skills/qstack-s5-redteam/SKILL.md#2-procedure) against the gates, each on a scratch copy: an added `assume`; a weakened invariant behind a stale pin; a driver with `State = ()`, a catch-all arm or a partial state struct; a proof that needs `--trust-smt`, or `--state-constraints` or `--inductive-invariant` on a gate; two `--observation` flags in one run; a `sorry` or an unaudited extra theorem in the proof file. Each must be refused. An attack a gate accepts is a finding.

Record predictions before experiments. Each finding needs the exact command, observed and intended outputs, source anchor and confidence. Mark findings as execution-supported only after an actual gate run, or as reproduced after running real code. Items without run evidence remain leads. As a reviewer other than the author, record one [review verdict](../docs/danger-grading.md#who-assigns) per finding in the [finding record](../templates/finding-record.tsv); carry any narrowed preconditions into the write-up and computed grade.

Send the final report and [rollback tickets](../templates/rollback.md), each marked code fault or design gap, to the coordinator. The coordinator independently reruns findings, retains every confirmed distinct failure and assigns gate repairs. Any gate change must rerun its corresponding attack. State tool, context and coverage limitations; no confirmed finding is not a proof of completeness.
