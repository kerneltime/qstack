<!-- Copied from quint-co/quint skills/quint-verification/references/methods.md at 18a70955. Changed by qstack. Apache-2.0, see [LICENSE](../../../third_party/quint/LICENSE). -->
# Verification methods

Each property is verified by one of three methods. This reference gives the commands that probe and
run each method. It also gives the claim that a result of each method makes, and what rules the
method out.
In the commands below, `<spec>` is the spec's path, `<main>` is its main module, and `<instance>` is
the module that gives the constants values. Every probe and run goes through `scripts/quint_gate.py`
([Quint gate](../../../docs/gates.md#quint-gate)) with the cap or budget as `--timeout`; the commands
below are the quint arguments that the gate passes on.

| Method         | Ledger method | Verifies                                | Probe                 | Run budget            |
|----------------|---------------|-----------------------------------------|-----------------------|-----------------------|
| model checking | `model_check` | invariants, temporal properties, observations | 120 s on the instance | 10 minutes for each run |
| lean           | `veil_proof`  | invariants, temporal properties, observations as every-size witnesses, pure function contracts | none                  | 30 minutes for the check of the proofs |
| simulation     | `simulation`  | invariants, observations                | 30 s, 1000 traces     | 10 minutes, 10000 traces |

Induction through the SMT solver is not a method. Its answer is not checked by Lean's kernel, and
the Quint gate refuses `--inductive-invariant`.

## Probes

A probe is a short run of a method, which tells whether the method can verify the spec at all. Each
probe is stopped at its cap, for example with `timeout 60`. A probe that is stopped did not finish,
and a probe that did not finish does not rule its method out, since a run has a larger budget.

- Model checking, once for all invariants and observations:
  `quint verify <spec> --backend veil --main <instance> --search-observations`. The first check of a
  spec compiles Veil's checker, which takes from 20 seconds to more than a minute on a busy machine.
  That is why this probe gets 120 seconds. The instance must be finite: Veil's model checker ignores
  `--max-steps` on an infinite state space.
- Veil's invariant synthesizer, for each invariant that the plan may prove in Lean, for up to 10
  minutes:
  `quint verify <spec> --backend veil --main <main> --synthesize-invariant <invariant>`.
  It prints `[ok] Found an inductive invariant that proves <invariant>` and the clauses, or that Veil
  found none. The clauses can differ from run to run, so keep the clauses of the probe for the proof.
  They are candidates for the fields of the proof's invariant structure, not a proof, and they never
  go into the spec.
- Simulation, once for all invariants:
  `quint run <spec> --main <instance> --max-samples 1000`.

A command ends in one of these ways:

| Ending                                     | Outcome of the probe |
|--------------------------------------------|----------------------|
| `[ok]`                                     | passed, or a strengthening found for the synthesizer |
| `[violation]`                              | violated |
| an error that says that something `is not supported` | refused |
| any other error                            | failed |
| stopped at the cap                         | not finished |

## Options

Every method gets an option for every property, in the order of the table above. An option is
one of these:

- `yes`, which means that the method is possible;
- `no`, which means that it is impossible;
- `not yet`, which means that the method could verify the property once Quint supports it;
- `maybe`, which means that the method works only if the run finds what the probe was missing within
  its budget.

A possible option has a drawback, and an option that is not possible has a reason, which is called its
"why not". An option that is possible, `not yet` or `maybe` also states the claim that a result of the
method would make, since the claim tells the user what the method would add. An option that is not
possible has no claim.

Methods that never verify a property of the kind are not possible, with these reasons:

- simulation, for a temporal property: "Simulation does not check temporal properties."

When the spec declares constants and no module gives them values, model checking and simulation are
not possible: "No module gives the constants values, and <method> runs on given values." Offer to
write an instance.

The probes decide the rest:

| Probe outcome  | Model checking or simulation |
|----------------|------------------------------|
| passed         | yes, with the states or traces that the probe covered |
| violated       | yes, "The probe found a violation in <time>." |
| not finished   | yes, with the drawback "The run gets <budget>, and it may not finish either." |
| refused        | no, "Veil's model checking does not support this spec: <error>" |
| failed         | no, "<Method> failed: <error>" |

Lean is possible for an invariant, a temporal property or an observation unless the model-checking
probe was refused, since a proof loads the spec as model checking does. Its drawback is "You or your
agent write the proof, which can take hours. The theorem is stated for you, and the proof is checked by
`quint verify --proofs`." For a temporal property, the drawback adds "The proof is longer than a proof
of an invariant, and it needs a proof of each invariant that it assumes." For an invariant, the
synthesizer's probe adds its evidence: "Veil's synthesizer found <n> strengthening clauses in <time>",
or "Veil's synthesizer found none, so the proof needs a strengthening found by hand." For an
observation, the drawback adds "The witness proof unfolds names that Veil generates, which a Veil
upgrade may rename."

A temporal property is not probed, since each temporal property is model checked in a run of its own.
Its model-checking option is possible unless the probe refused the spec.

Two drawbacks are added where they apply:

- model checking and simulation, when the spec declares constants: "It covers only <the values of the
  instance>, not <every value>."
- simulation: "A violation that none of the traces reaches is missed", or for an observation, "A state
  that none of the traces reaches is missed."

## Claims

A claim is written in the spec's terms. `<every value>` names the constants, such as "any number of
participants" for a set `participants`, or "any value of `N`" for another constant. `<the instance>`
names the values that the instance gives, such as "3 participants (p1, p2, p3)".

| Kind        | Method         | Claim |
|-------------|----------------|-------|
| invariant   | model checking | `p` holds in every reachable state with <the instance>. |
| invariant   | lean           | `p` holds in every reachable state, for <every value>. |
| invariant   | simulation     | No violation of `p` is seen in the 10000 traces that are run with <the instance>. |
| invariant   | bounded symbolic check | `p` holds in every execution of up to 8 steps, for <every value>. |
| temporal    | model checking | `p` holds on every execution with <the instance>. |
| temporal    | lean           | `p` holds on every execution, for <every value>. |
| observation | model checking | Either an execution with <the instance> reaches a state where `p` holds, or no execution does. |
| observation | lean           | For <every value> that the module's assumptions accept, some reachable state satisfies `p`. |
| observation | simulation     | An execution with <the instance> that reaches a state where `p` holds may be found in the 10000 traces that are run. When none is found, nothing is claimed. |

## Runs

A run uses the commands of the probes with the run budgets, and with the properties that the plan
gave to each method:

- Model checking, for the invariants and observations:
  `quint verify <spec> --backend veil --main <instance> --invariants <invariants> --search-observations`.
  With no invariant, `--no-invariant` replaces `--invariants`. The command stops at the first violated
  invariant. Each violation is a ticket, and the run is repeated without that invariant until no
  invariant is violated, so that every property has a result.
- Model checking, for each temporal property in a run of its own:
  `quint verify <spec> --backend veil --main <instance> --temporal <property> --no-invariant`.
- The fallback, for an invariant `p` that the plan gave to it: model check `p` on the instance, in the
  same run as the other invariants and the observations. Unless the model-checking probe was refused,
  also run the bounded symbolic check:
  `quint verify <spec> --backend veil --main <main> --invariants <p> --symbolic --max-steps 8`. It
  checks every execution of 0 to 8 steps, and it prints `✓ <p> holds in every execution of up to 8
  steps` for each invariant. A query that the solver doesn't answer is reported as undecided, which is
  a fail. The result of `p` is `checked` on the instance, and `bounded` for every value of the
  constants when the bounded symbolic check finds no violation.
- Simulation, for the invariants and observations:
  `quint run <spec> --main <instance> --max-samples 10000 --invariants <invariants> --verbosity 2`.
  With no invariant, `--no-invariant` replaces `--invariants`. Each observation is checked in a run of
  its own with one `--observation <name>`, since quint stops at the first observation that a trace
  reaches. The gate fails a run whose observation is never reached.
- Lean: see [the obligations](#lean-obligations) for system properties or
  [pure function theorems](#pure-function-theorems) for a standalone contract.

A strengthening that a run finds is never added to the spec. It becomes fields of the proof's
invariant structure. A property that the property owner wants stated differently is a
[ticket](../../../templates/rollback.md).

Each result is reported in one word, and each word has one meaning:

| Word                    | Meaning |
|-------------------------|---------|
| `proved`                | a Lean proof, checked by Lean's kernel through `quint verify --backend veil --proofs`, shows that the property holds for every value of the constants |
| `checked`               | model checking found no violation on the named instance, within the named bounds |
| `tested`                | simulation found no violation in the traces that it ran |
| `reached`               | an execution reaches the observation |
| `unreachable`           | model checking showed that no execution of the instance reaches the observation |
| `not seen`              | simulation reached no state of the observation, which proves nothing |
| `violated`              | a trace breaks the property |
| `bounded`               | the bounded symbolic check found no violation in executions of up to 8 steps, for every value of the constants |
| `undecided`             | the solver gave no answer within the budget |
| `not finished`          | the budget ran out |
| `cannot be checked yet` | the command refused the spec or the property |

Only `proved` is a proof. Every other word except `violated` names its instance and bounds. A
`tested`, `checked` or `bounded` result is never called proved. `unreachable`, `not seen`,
`undecided`, `not finished` and `cannot be checked yet` fail, as `violated` does.

## What each result relies on

| Method         | What the result relies on |
|----------------|------------------------|
| model checking | the embedding of Quint in Lean, Veil's model checker, and the Lean and C compilers that build the checker |
| lean           | the embedding, Veil's definitions, and Lean's kernel, which checks every step of the proof |
| bounded symbolic check | the embedding, Veil, and the SMT solver, for executions of up to 8 steps |
| simulation     | Quint's simulator, and only for the traces that it ran |

## Clauses of the synthesizer

The synthesizer prints a strengthening as clauses over the encoding's view of the state, after a line
such as `Veil found 8 strengthening clauses, at frame 5:`. Each clause is written in
Quint this way:

- `messages_X` is `messages.contains(X)`, and `messages_X x0` is `messages.contains(X(x0))`.
- A map `stages x0` is `stages.get(x0)`, and a set `votes x0` is `votes.contains(x0)`. A constant set
  is written the same way, so `participants x0` is `participants.contains(x0)`.
- `∀ (x0 : str), …` ranges over the set that the keys of the map equal, as in
  `participants.forall(x0 => …)`.
- `x0 = x1` and `x0 ≠ x1` are `x0 == x1` and `x0 != x1`.

The line that starts with `Certified:` says that Lean's kernel checked the strengthening in Lean, on
the axioms that it lists. The certificate covers the clauses in Lean, not their Quint reading, so the
clauses still go into the proof's invariant structure and the proof checks them.

## Pure function theorems

Load the module that defines the function with `quint_library` and state the contract directly.
For example, if module `clamp` defines `clampTo` to return the smaller of its two integer arguments,
write the theorem about the generated definition:

```lean
import Quint

quint_library "clamp.qnt" (main := clamp)

theorem clamp_below_limit (limit x : Int) : clamp.clampTo limit x ≤ limit := by
  change min limit x ≤ limit
  omega

#print axioms clamp_below_limit
```

Put the file beside the spec or use an absolute spec path. From a built Lean workspace that can
`import Quint`, run `QUINT_BIN=/absolute/path/to/quint lake env lean /absolute/path/to/Proof.lean`.
`QUINT_BIN` names the executable CLI for the integration under test. It can be omitted if that CLI
is already on `PATH`. Record the workspace and command in the report. Count the theorem as proved
only if Lean accepts it without `sorry` or unapproved axioms. Inspect `#print axioms` for each
reported theorem. Don't use `--proofs`, which checks named system properties, for this file.

The claim covers all arguments under the theorem's premises. Read any module constants that the
embedded definition takes as additional arguments. No execution of a caller proves this claim.
The result relies on Quint's Lean embedding and Lean's kernel. To reuse the theorem in a system
proof, import the compiled library proof before `quint_module`. Check that the caller reuses the
same generated definition rather than emitting a different one.

## Lean obligations

The properties that the plan proves in Lean are stated in one Lean file, which is named
`<spec name>_proofs.lean`. The file states one theorem for each property, with `sorry` in place of the
proof. For example, a plan that proves `consistency` of `two_phase_commit.qnt` in Lean gets this file:

```lean
module

public import Quint

/-! The proof obligations of the verification plan of `two_phase_commit.qnt`. Each theorem states
`holds% p`: the invariant `p` holds in every reachable state, for every value of the constants. A
theorem of a temporal property `p` states `holds_temporal% p`: every behavior satisfies `p`, for every
value of the constants. A proof counts when this command accepts it, on Lean's standard axioms alone.
A `sorry` or an SMT answer does not count, and `--trust-smt` is never added:

    quint verify two_phase_commit.qnt --backend veil --main two_phase_commit --proofs <this file> --invariants consistency

The command loads the spec itself, whatever path `quint_module` names, and refuses an option that
changes the spec. `invariants`, `temporalProps` and `declared` are kept. `invariants` names every
invariant that a theorem proves, and the command checks none that it does not name. `temporalProps`
names exactly the temporal properties that a theorem proves, since they decide the actions of the
module. A proof may import other Lean
files of the folder of this file, and each of them that loads the spec loads it with the options of
this file. -/

quint_module "two_phase_commit.qnt" (main := two_phase_commit) (invariants := [consistency])

/-- `consistency` holds in every reachable state, for any number of participants. -/
theorem consistency_holds : holds% consistency := by
  sorry

end two_phase_commit
```

The theorem of a property `p` is named `p_holds`, which is how the check finds it. A temporal property
`q` is named in `(temporalProps := [q])` of `quint_module`, and its theorem states `holds_temporal% q`. A name that is not
a Lean identifier is written between guillemets, as `«p»`. The comment above each theorem is the
claim of the Lean option.

The proofs are checked by this command, with the path of the file and every property that it proves:

```sh
quint verify <spec> --backend veil --main <main> --proofs <file> --invariants <invariants> --temporal <temporal properties>
```

`--invariants` or `--temporal` is left out when the file proves no property of its kind.

`--trust-smt` is never added, and the Quint gate refuses it. A property whose proof rests on an SMT
answer is `not proved`.

The command answers `proved` or `not proved` for each property, with the reason. An error in any file
of the proof leaves every property `not proved`, since the proof is not finished. Lean's errors are
given at the path and the line of the file that has them.
