# Review a checker result

Before running, timestamp the sentence you expect to report. Record input hashes, tools, settings and resource limits. Do not interpret a process exit code as a correctness theorem.

## Run order and budget

Run in this order and stop at the first failure: pin check, `quint typecheck`, `quint run` at the smallest instance
with safety properties only, the real-code check with a small seed budget, then larger instances. Start a bounded
model check or a liveness run only when the property's [formal class](method-selection.md#property-classes-and-the-seven-pillars)
needs it: a model check for an exhaustive answer on a finite instance, liveness for `Progress`, never by default.

Collect action coverage once, at the smallest scale reaching the [concurrency witness](../skills/qstack-s3-model/SKILL.md).
Larger scales may run without recollecting it, but this does not relax [Layer 0](layer-0.md): a configuration
whose required action coverage was never collected, or is zero, still cannot pass. Retain the evidence and its
configuration identity; coverage from another scale does not establish an unmeasured configuration's pass.

Budget one hour of exhaustive search per unit at the smallest scale reaching that witness. A run hitting the
limit is `TIME_LIMIT`, never a pass; record the unit as over budget. It may continue with sampled runs reported
as samples. These run-order and budget checks are documented-only.

## Quint runs

Every run goes through the [Quint gate](gates.md#quint-gate). Record the instance (constants), `--max-steps`, `--max-samples`, `--seed`, the gate's `--timeout`, the properties and the quint version. Ask seven questions:

1. Which state-space dimension or resource limits the result?
2. Are compared models using the same constants, constraints and properties?
3. Does the state count make sense, or did Init or the constraints prune the behavior?
4. Were there errors, warnings, memory failures, timeouts or exploration caps?
5. Is the result reproducible? For measurements used to choose between alternatives, alternate at least five runs per side and report the median and range.
6. Does the range include the smallest known trigger?
7. Were fault actions actually explored? Supply [trace coverage](gates.md#trace-coverage) and reached observations. For liveness, name the fairness (on the system's own actions only, never the environment's), the bound after which the environment stays quiet, and each assumption about a neighbouring subsystem, with the deployment switches under which that neighbour's contract fails.

Report **violation found**, **checked within stated bounds** or **INCONCLUSIVE**. Use **no measurable difference** only for measurements. Missing error or coverage evidence, zero required action coverage, unmatched comparison instances or an unexplained bottleneck prevents acceptance. Unfinished work, unknown and timeout are never success.

Read the gate's `VERDICT` line and quint's final statistics, not a progress line.

A hazard variant must violate the expected property **and follow the expected mechanism**: the pinned model passes that property at the same instance and bounds, and the counterexample takes the changed action. Compare the historic switch combination to the actual pinned revision. A repair component outside the abstraction's reach is unverified, not proved unnecessary. Pair each positive run with its observation under the same constants.

### Environment restrictions and freedoms

| Rule | Requirement |
|---|---|
| Asymmetric restrictions | A named environment timing restriction only removes behaviour. A safety violation found under it, or a liveness violation when fairness is on the system's own actions only, is still a violation without it. Use restrictions in hunt and control configurations; never in a configuration reported as **passed within stated bounds**, a fix check, a [trace-acceptance](model-adequacy.md#readout-1-trace-and-baseline-agreement) run or a [blind-detection](model-adequacy.md#readout-3-blind-detection-recall) baseline. |
| Pairwise freedom coverage | When opening every environment and fault freedom together exceeds the budget (for example a 60-minute wall), split configurations by fault tier so that every pair of freedoms is open together in at least one finished run. List the higher-order combinations that did not finish. Pairwise runs cannot see a defect that needs three freedoms or a specific event order; state that limit. |
| Walls | A run stopped by a timeout, a state cap or a wall is **INCONCLUSIVE**, never passed. |
| Assume-guarantee across subsystems | Circular discharge between neighbouring subsystems (A assumes B while B assumes A) is sound for safety only (Lamport, COMPOS 1997). Discharge liveness assumptions in an acyclic order. |

## Proof runs

Use [Veil proof acceptance](gates.md#deductive-proof-acceptance). Run `quint verify --backend veil --proofs` through the Quint gate with a timeout. Record the pin manifest hash, the quint, Veil and Lean versions, the command, the Lean build output and the elapsed time. A proof run that the gate killed is `TIMEOUT`, never a pass.

### Diagnose a failed proof

1. Read the `✗` lines and the Lean errors. A `sorry`, an unproved obligation and a build error all fail the run.
2. For an unproved consecution obligation, decide whether the predecessor state is reachable. Run `quint run` or a bounded model check with the failing invariant on a small instance. A reachable predecessor is a bug or a model defect; open a ticket. An unreachable one needs a strengthening lemma in the proof file.
3. Never change the pinned model, the properties or the `assume`s to make a proof pass. A change to them is a property-owner decision through a ticket.

Keep at most one active proof run per pinned tree. Retire a superseded run and confirm its process group has exited before starting its replacement.
