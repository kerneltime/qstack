# Layer 0: every role, every stage

These rules apply to verification work on concurrent, distributed and systems software. A project supplies its own resource guard, source snapshots and writable paths. The plugin does not grant execution or publication permissions.

| Rule | Requirement | Enforcement and limits |
|---|---|---|
| Output ownership | One task, one output owner. Write only the assigned paths. Parallel workers get separate output directories and merge only at the coordinator's report. Workers do not spawn workers or commit. | `scripts/scope_check.py` audits declared paths; it is not a filesystem sandbox and does not prove who wrote a file. The coordinator alone integrates changes. |
| Repeated mistakes | A mistake observed twice in hand-backs, reviews or audits becomes a mechanical check or a template field in the same round, with a row added to the [rule registry](rule-registry.md). Text alone is not a fix. | Documented protocol, reviewed by the coordinator at each batch end. |
| Resource and access limits | Put expensive work under the project's CPU, memory and time guard. Register roles before dispatch. Use script files instead of inline Python. External source access is read-only and rate-limited. | Resource guards and read-only access wrappers are environment-provided; none is bundled. `scripts/refuse_inline_python.py`, installed as a pre-command hook of the agent shell, refuses inline Python outside the guard ([inline Python hook](gates.md#inline-python-hook)). |
| Handoff continuity | Create a handoff at kickoff; refresh it at least every 15 minutes. Record conclusions on disk, not merely documents read. Keep bulk logs in assigned scratch space. | Documented protocol; no timer enforcement. Report paths and concise conclusions to the coordinator. |
| Fail-closed acceptance | For model checks, reject violations, timeout, unknown, errors, empty exploration, unreached witnesses and missing or zero required action coverage. For proofs, accept only a Lean kernel check with no `sorry` and no `--trust-smt`. Read complete final results. | `scripts/quint_gate.py` runs quint itself after the pin check and decides by exit code and leading tag; [the Quint gate](gates.md#quint-gate) lists each verdict. `scripts/trace_coverage.sh` checks required actions in ITF traces. |
| Independent review | Independently rerun model, trace and hazard checks from pinned inputs in a clean directory. For S7, independently rerun the Veil proof through the Quint gate on the pinned files and read its raw output. | Recompute verdicts and coverage from original evidence with independent checks. A worker summary alone cannot establish acceptance. |
| Frozen-input ownership | Only the coordinator owns the frozen inputs: the model, the properties, the proof file, instance modules, the hazard list, gold expectations, verdict scripts and pin manifests. Workers read them. While the toolkit itself is being changed, workers run the frozen copy of its scripts and templates that their brief names, not the live worktree. | `scripts/check_spec_pins.sh` checks bytes against a trusted manifest. It does not establish authorship, approval or semantic adequacy. Protect the manifest itself outside worker write scopes. `scripts/freeze_tools.py` writes and verifies the frozen tool copy ([frozen tool copies](gates.md#frozen-tool-copies)). |

## Stage contract

Assign each stage an owner, writable paths and four sections: **input**, **procedure**, **exit checks** and **rollback**. Require input hashes and a passed upstream exit. Label each exit check as mechanical, partly manual, documented-only or missing. Report PASS, ISSUES or BLOCKED at handoff; gaps do not count as PASS.

Workers read this document, their own stage skill and the inputs named in the task. Do not rederive upstream conclusions or silently edit upstream files.

## Per-property routing

Select stages for each property in S1. Require calibration and trace alignment in S4 and independent attacks in S5. S6 may be skipped only for newly written code whose property is headed for deductive proof. Proof is not required for every hardware-bounded problem; report the chosen tier and its limits.

The [model adequacy readout](model-adequacy.md) is a report, not an exit check: its denominators and scoring are partly mechanical, the rest documented-only, and it has no pass threshold. The playbook selects its track. Findings follow the [exposure gate](exposure-gate.md), whose gates are exit checks of S5, S6 and the coordinator.

## One-way rollback tickets

Report upstream defects through tickets; downstream workers cannot change frozen upstream outputs. Use `templates/rollback.md`: identify source and destination stages, artifact hashes, counterexample or trace evidence, proposed change and approver. After an accepted repair, re-enter the affected stage and rerun its downstream checks.

Changes to promises, properties or other frozen inputs require an explicit property-owner decision; the coordinator applies the change, independently checks it and re-pins. Gold and verdict changes require coordinator review. Never weaken the model or property merely to make a run green.

## Handoff and process record

Record completed paths, current work, remaining work, evidence locations and the next concrete action. Preserve an append-only UTC worklog and decision trail. For long checks, use isolated process groups under the project launcher, record their IDs, and verify termination before handing back; never kill other roles' processes by name.
