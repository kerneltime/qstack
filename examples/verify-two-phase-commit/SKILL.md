---
name: verify-two-phase-commit
description: "Run the S8 (package and maintain) regression checks on Quint's two-phase commit: pins, drift, proof and bounded check, trace regression and hazard regression. Use as a worked, runnable example of a qstack regression skill."
---

# Two-phase commit: regression skill example

A runnable example of the five regression checks on a design model with no implementation. The spec is Quint's two-phase commit (quint-co/quint `18a70955`, Apache-2.0, Informal Systems), changed by qstack: the model and the properties are separate files, and the proof file carries an every-size witness. Each changed file names its source; see [the licence](../../third_party/quint/LICENSE).

## Observable promise

No participant commits while another aborts (`consistency`). The coordinator can abort (`abortedReached`), and every participant can commit (`allCommitted`), so the promise does not hold just because nothing happens.

| File in `spec/` | Role |
|---|---|
| `model.qnt` | The design model. `participants` stays open. |
| `props.qnt` | The properties: `consistency` and the two witnesses. It imports the model without an instance and exports it, because quint does not export an instantiated import. |
| `instance.qnt` | The bounded instance: three participants |
| `Proof.lean` | The Veil step-route proof of `consistency` for every set of participants, and the every-size witness `aborted_witness`, audited by `#guard_msgs in #print axioms` |
| `hazards.tsv`, `hazards/*.qnt` | Two hazard variants of `model.qnt` and the result each must give |
| `APPROVED.tsv` | The approved `assume` list. The model declares none. |
| `actions.txt` | The actions every trace set must take |
| `PINS` | The pin file over all of the above. The coordinator writes it after the property owner approves. |

Run every command from `spec/`. `S` is the scripts folder: `S=../../../scripts`.

## Five-step regression

| Step | Command | Passes when |
|---|---|---|
| pins | `bash $S/check_spec_pins.sh . PINS model.qnt props.qnt instance.qnt Proof.lean hazards.tsv APPROVED.tsv actions.txt` and `python3 $S/check_assumes.py . PINS APPROVED.tsv` | every file is pinned and unchanged, and every `assume` is approved |
| drift | none here: the example has no implementation | see [Code changes](#code-changes) |
| proof | `python3 $S/quint_gate.py --pins PINS --require model.qnt --timeout 1800 verify props.qnt --backend veil --main props --invariants consistency --proofs Proof.lean` | `VERDICT PASS`: `consistency` is proved for every set of participants, and the witness audit holds |
| bounded check | `python3 $S/quint_gate.py --pins PINS --require model.qnt --require props.qnt --timeout 600 run instance.qnt --invariant=consistency --max-steps=20 --max-samples=10000 --seed=1` | `VERDICT PASS`, checked on three participants, 20 steps, 10000 samples, seed 1 |
| trace regression | the three runs below, then `bash $S/trace_coverage.sh actions.txt "$OUT"/*.itf.json` | every action in `actions.txt` occurs |
| hazard regression | `python3 $S/hazards.py --pins PINS --spec instance.qnt --timeout 600 hazards.tsv --max-steps=20 --max-samples=10000 --seed=1` | `commit_without_votes` violates `consistency`, and `no_coordinator_abort` loses `abortedReached` |

Trace regression writes ITF traces to a scratch folder `OUT` outside `spec/`. Sampled traces alone never take the commit path: in 200 traces of 20 steps no trace reached `decidesOnCommit`. So the two witness runs also write the trace that reached them:

```sh
G="python3 $S/quint_gate.py --pins PINS --require model.qnt --require props.qnt --timeout 600"
$G run instance.qnt --invariant=consistency --mbt --out-itf="$OUT/sampled_{seq}.itf.json" --n-traces=50 --max-steps=20 --max-samples=50 --seed=1
$G run instance.qnt --observation=abortedReached --mbt --out-itf="$OUT/aborted_{seq}.itf.json" --n-traces=1 --max-steps=20 --max-samples=10000 --seed=1
$G run instance.qnt --observation=allCommitted --mbt --out-itf="$OUT/committed_{seq}.itf.json" --n-traces=1 --max-steps=20 --max-samples=20000 --seed=1
```

Each witness run must give `VERDICT OBSERVED`. `allCommitted` is a bounded witness: it needs the commit path for all three participants, which about one sampled trace in 3000 takes.

## Code changes

With an implementation, drift classifies each covered code change as no effect, model drift, an intentional promise change or a possible code bug, and a quint-connect driver replays the traces against the code under the [driver rules](../../docs/driver-rules.md). A change to the promise is a ticket to the property owner. Nobody edits a pinned file to make a check pass.

## Break and restore drill

Predict each result before running it.

1. Weaken `consistency` in `props.qnt`. The pin check must fail, and no quint run happens.
2. Drop `votes == participants` from `decidesOnCommit` in a copy of the spec and pin the copy. The bounded check must give `VERDICT VIOLATION consistency`, and the proof must fail.
3. Restore the files. All five checks must pass again.

`tests/example_two_phase_commit` in the qstack repository runs the five checks and the first two drills.

## Result boundary

`consistency` and `abortedReached` are proved for every set of participants: the Veil proof is checked by Lean's kernel, with no `sorry` and no SMT answer. `allCommitted` and the bounded check are checked on three participants with the bounds above, never proved. Report the result with the pin file's hash, the bounds, the seed and the quint version.
