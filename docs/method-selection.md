# Choose by the property

Use two independent axes: the mathematical difficulty determines the representation; scale and the assurance objective determine the verification tier. Execution hardware is not the decision boundary.

| Difficulty | Approach |
|---|---|
| Small owned state with severe consequences if corrupted | Isolate a small state-machine model; check its contracts and keep environment assumptions and the implementation-alignment gap explicit. |
| Asynchronous interleavings, messages, timeouts, faults, hardware interpretations | Quint state machine, `quint run` simulation, bounded model checking, trace alignment through quint-connect and reproduction; escalate the same model to a Veil proof when needed. |
| Stateless dispatch over input dimensions or modes | Exhaustive property sweep or differential test of the real functions over the declared input domain. |
| Algebraic correctness and floating-point reduction order | Separate formula correctness, reduction structure and dispatch; check composition. Handwritten descriptors remain an abstraction boundary. |

Record each obligation's difficulty, bounds, code ownership, change rate and failure severity. Map the obligation to ledger, protocol, computation, alignment and fallback guarantees. State the weakest link in every public claim.

## Units, planes and edges

Label subsystem responsibilities `control` when they decide who may touch what and when (ownership, order and lifecycle), `data` when they compute or move data given legal handles and parameters, or `both` with the slice of each stated. Many subsystems are `both`: these labels slice responsibilities; they are not a verified partition of the system.

A `state` edge has both sides read or write the same mutable resource, or lets one side's guard read the other's state; check the sides together. A `parameter` edge carries only a value, and the receiver's property holds for every value in a stated range, so it permits a cut. An edge that is both is a state edge. Record the criterion for each classification. A parameter cut depends on that value range actually holding; liveness also needs conditions on progress and fairness, and two-run properties need conditions relating the values and behavior across both runs.

A unit is one shared mutable resource together with the subsystems that write or hold it, read from a row group in the [resource matrix](../templates/resource-matrix.tsv). The resource matrix is the main table of the census: units are derived from its resources, never enumerated as combinations of subsystems. Count distinct participating subsystems as `k` and record the unit in the [unit table](../templates/unit-table.tsv). [S0](../skills/qstack-s0-census/SKILL.md#2-procedure) settles the census and edges; [S1](../skills/qstack-s1-select/SKILL.md#2-procedure) sizes and orders units and routes each property by plane and formal class using the table below.

## Property classes and the seven pillars

The bug ledger names each violated property by one of seven pillars. Route each by its formal class.

**Single-trace properties.** Every trace property is the intersection of a safety property and a liveness property (Alpern and Schneider, *Information Processing Letters* 21(4):181–185, 1985). A safety violation shows on a finite prefix; no finite prefix violates a liveness property. Check the two parts separately.

**Relational properties.** A property that compares two executions is a hyperproperty and in general not a trace property (Clarkson and Schneider, *Journal of Computer Security*, 2010).

| Pillar | Formal class | Form | Preferred route |
|---|---|---|---|
| `Isolation`, `Integrity`, `Conservation`, `Agreement` | State or action safety | `□I`, `□[A]_v` | `quint run`; a bounded model check on a finite instance; `quint verify --backend veil --proofs` for every-size claims |
| `Finality` | Bounded-response safety | `□(Pending ⇒ steps ≤ N)` over a step or lease counter | Invariant over the counter, checked like the safety rows; no fairness assumption |
| `Progress` | Liveness | `◇P`, `P ~> Q` | Temporal property through `quint verify` with TLC or Apalache on a finite instance, with explicit fairness on engine actions only (S3 [open environment](../skills/qstack-s3-model/SKILL.md#open-environment)) |
| `Invariance` | 2-safety hyperproperty or relational equivalence (`≡`) | Same output over two executions or two code paths | Exhaustive property sweep or differential test on the real functions; Quint self-composition only when concurrent interleavings matter |

As the ledger states it ("in bounded steps"), `Finality` is bounded response: the bad thing, the bound passing without termination, is visible on a finite prefix, so it is safety and needs no fairness. An unbounded "eventually reclaims" property is liveness; route it like `Progress`.

`Invariance` covers two shapes. Batch invariance (one request alone and with batch partners) is a 2-safety hyperproperty: a violation needs two executions (Terauchi and Aiken, SAS 2005), and self-composition reduces it to safety of the composed system (Barthe, D'Argenio and Rezk, CSFW 2004). Equivalence of two code paths or configurations (streaming vs. non-streaming, CUDA graph on vs. off) is a relational property between two programs, checked on a product program (Barthe, Crespo and Kunz, FM 2011); it becomes a hyperproperty only when the configuration is an input of one system. Either way, prefer real-code sweeps first.

## Quint methods

Each method is a ledger [method class](exposure-gate.md#method-classes). Run every one through the [Quint gate](gates.md#quint-gate).

| Method | Command | Claim |
|---|---|---|
| `simulation` | `quint run` with `--invariant`, `--max-steps`, `--max-samples` and `--seed` | Checked: no violation in the sampled traces at those bounds |
| `model_check` | `quint verify` with the Veil model checker on a finite instance, or with TLC or Apalache | Checked: no violation on that instance within those bounds |
| `veil_proof` | `quint verify --backend veil --proofs PROOF.lean` | Proved: every instance the assumptions accept, kernel-checked by Lean |
| `quint_connect` | A quint-connect driver replaying Quint traces against the real code, under the [driver rules](driver-rules.md) | Real-code agreement with the model on the replayed traces |

A bounded result is never called proved. Every run needs a finite instance and a timeout: Veil's model checker ignores `--max-steps` on an infinite state space. `--trust-smt` is refused, because an SMT result without a Lean kernel check is not proved.

Confirm tool availability before committing to a method. S4 and S5 still apply before a proof.

## Safety and inductive invariant are different artifacts

The property owner approves **Safety**, the observable promise; the coordinator freezes it in the properties module. Discover the inductive invariant with named strengthening facts before proof, then have the coordinator pin the model, the properties and the proof file. A forward run from `init` does not establish inductiveness. Later strengthening requires new pins and renewed full acceptance.

The proof must establish:

```text
Initiation:  init => IndInv
Consecution: IndInv and step => IndInv'
Implication: IndInv => Safety
```

For every consecution counterexample, decide whether the predecessor is reachable. If reachable, investigate a bug; if unreachable, record the named conjunct that excludes it and prove again. Follow [S7 — Upgrade to a proof](../skills/qstack-s7-prove/SKILL.md). Strengthening lemmas live in the proof file. Never cite a bounded result as a proof step.

Require all [proof acceptance gates](gates.md#deductive-proof-acceptance): pinned statement, approved premises, kernel check, audited extra theorems and result identity. Keep calibration and hazard evidence distinct from proof acceptance.
