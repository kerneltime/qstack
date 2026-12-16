---
name: qstack-quint-verification
description: >
  Plan how each property of a Quint spec is verified, and run the plan: model checking, a Lean
  proof or simulation, picked for each property together with the property owner. Use when the user
  asks how the properties of a `.qnt` spec should be checked or proved, asks to plan or run the
  verification of a spec, or wants a property proved for every value of the spec's constants or
  every argument of a pure Quint function. For
  writing the spec itself, use qstack-quint-modeling.
---
<!-- Copied from quint-co/quint skills/quint-verification/SKILL.md at 18a70955. Changed by qstack. Apache-2.0, see [LICENSE](../../third_party/quint/LICENSE). -->

# Verification plans

A plan picks one method for each property of a spec, together with the property owner, and a run
verifies each property by its method. Use the `quint` CLI for system properties and Lean in a
workspace with Quint for standalone function theorems. [references/methods.md](references/methods.md)
gives the commands, claims and limits of each method.

This skill is the method reference. The stage cards of [qstack mode](../qstack-mode/SKILL.md) own the
workflow: S1 selects the methods, S2 records the property owner's approval and pins the spec, S4 runs
the checks and S7 the proofs. Every run goes through `scripts/quint_gate.py`
([Quint gate](../../docs/gates.md#quint-gate)), which checks the [pins](../../docs/gates.md#pin-check)
first and fails closed.

Do not edit the project while planning or running verification. The only exceptions are the report
and the Lean file of obligations. Follow the user's `AGENTS.md` or `CLAUDE.md` for where to put those
files. Ask the user if the instructions do not specify a location. A pinned file is never edited. A
change to the spec, an invariant or an `assume` is a [ticket](../../templates/rollback.md) that records
a code fault or a design gap, and the property owner decides it.

For the Veil checks, `quint verify --backend veil` downloads Lean and Veil at its first run.
A standalone function proof needs a Lean workspace that can import Quint, but no model check.

Only a Lean kernel proof is `proved`. qstack never runs `--trust-smt`, and the Quint gate refuses it,
because it lets SMT answers count without Lean's kernel checking them. An induction check through the
SMT solver is not a proof, and the gate refuses `--inductive-invariant`. A bounded result is
`checked`, and it names its instance and bounds.

## Plan

1. **Read the spec.** The system properties are the `invariant`, `temporal` and `observation` definitions of
   the main module, which is the module that the user names, or else the module that is named after
   the file. List the constants of the main module, and the instances: the modules that import the
   main module with a value for every constant, such as
   `import two_phase_commit(participants = Set("p1", "p2", "p3")).*`. Model checking and simulation run
   on one instance, and the smallest one is picked unless the user names another.
   Also inventory the contracts the user requests or the spec explicitly states about pure
   functions. Follow imports to the defining module, and read the contract even when it appears
   only in documentation. List a contract about all arguments as a **function theorem**, not as a
   state invariant. Don't invent a contract for every helper. This step ends when every property
   and contract in scope is listed with its kind.
2. **Probe.** Run the probes of [methods.md](references/methods.md#probes) one at a time, since a
   model-checking probe can use every core. Probe state properties only. An instance can exercise
   calls to a pure function but cannot probe its universal contract. This step ends when every
   applicable probe has passed, failed, or been stopped at its cap.
3. **Report a violation first.** When a probe found a violation, name the property that was violated
   before anything else. Say that the violation points to a bug in the spec, or in the code that the
   spec models, and show its trace. The violation is a ticket. Never change the property or its guard
   to make the probe pass.
4. **Show the options.** For each property, show a table with one line for each method. The line
   gives the following:
   - whether the method is possible;
   - its claim;
   - its drawback, or why it is not possible;
   - what its probe found.

   For a function theorem, list direct Lean as the proof method. Name the defining module in the
   `quint_library` declaration and give the `lake env lean` check command, even in a plan made
   before probes. Explain why execution of the caller cannot prove the contract for all arguments.

   [methods.md](references/methods.md#options) gives the words of each cell.
5. **Recommend.** Under each table, recommend one possible method, with a reason of one or two
   sentences. A claim for every value of the constants, which only Lean makes, is stronger than
   a claim for one instance, which model checking makes. Both are stronger than a claim about the
   traces that simulation ran. The recommendation follows this procedure for each property:
   - A temporal property gets model checking. Lean is offered as well, for a property owner who wants
     a claim for every value of the constants.
   - An observation gets model checking. An observation that must hold for every value of the
     constants also gets an [every-size witness](references/lean-proofs.md#every-size-witnesses) in
     Lean.
   - A function theorem gets a [direct Lean proof](references/methods.md#pure-function-theorems)
     over the embedded definition. Quantify over the contract's arguments and write its premises
     explicitly. Don't add state, wrap the contract in `holds%` or model check a caller as a
     substitute. A separate proof about a caller can reuse the theorem.
   - A functional invariant that is stated as a named state property gets Lean too. Prove the pure
     fact first and use it to discharge the reachable-state statement.
   - An invariant that must hold for every value of the constants gets Lean, by the
     [step route](references/lean-proofs.md#the-step-route). When the synthesizer's probe found
     strengthening clauses, the plan says that they become fields of the proof's invariant structure,
     and the spec is left as it is.
   - An invariant that Lean cannot load, or that the property owner does not want proved, gets the
     [fallback](#the-fallback).
   - Simulation is recommended only when no stronger method is possible or likely to finish. Say what
     it leaves unchecked.

   A spec looks small enough for a step-route proof by the agent when these hold:
   - it has few state variables and few kinds of actions;
   - its types are sets and maps over enumerations and names;
   - its model checking finished with thousands of states rather than millions;
   - the synthesizer found a strengthening, or the property is inductive on its own.

   Lists, arithmetic on unbounded integers, nested collections and many interleaving actions make the
   proof a lot of work. These are signals, not thresholds. The plan says in one sentence which way the
   spec looks.

   When no option of a property is possible, say that the property cannot be checked yet, and quote
   each reason.
6. **Approval.** Nothing runs before the property owner approves the method of each property. The
   approval is recorded and the spec pinned in S2 of [qstack mode](../qstack-mode/SKILL.md). A
   property that the property owner leaves out is not checked.

For example, the options of `consistency` in a two-phase commit could be shown as this table:

| Method | Possible | Claim | Drawback, or why not | Probe |
|---|---|---|---|---|
| model checking | yes | `consistency` holds in every reachable state with 3 participants (p1, p2, p3). | It covers only 3 participants, not any number of participants. | 288 states in 22.7 s |
| lean | yes | `consistency` holds in every reachable state, for any number of participants. | You or your agent write the proof, which can take hours. It is not inductive on its own, so the proof states the strengthening as fields of its invariant structure. | Veil's synthesizer found 8 strengthening clauses in 6.7 minutes. |
| simulation | yes | No violation of `consistency` is seen in the 10000 traces that are run with 3 participants. | A violation that none of the traces reaches is missed. | 1000 traces in 0.8 s, no violation |

Lean would then be recommended, with the strengthening that the synthesizer found as the fields of
the proof's invariant structure.

### The fallback

The fallback makes two bounded claims, which cover each other's gap. Model checking covers executions
of any length for the values of the instance. The bounded symbolic check covers every value of the
constants, for executions of up to 8 steps. Both are `checked`, never `proved`, and the report names
the instance and the bound of each. [methods.md](references/methods.md#runs) gives the commands of
the fallback.

## Run

1. **Run the checks.** Run the command of each approved method through the Quint gate, with its
   budget as `--timeout`, as [methods.md](references/methods.md#runs) gives it. When a check finds a
   violation, tell the property owner at once, with the property and the length of its trace, file a
   ticket, and go on with the other checks. This step is done when every property of the plan has a
   result. A timeout, an error, an empty exploration or an unreached witness is a fail.
2. **Summarize.** Give each result in its word from [methods.md](references/methods.md#runs). A
   `tested` or `checked` result is never called proved.
3. **Write the report.** The report has one table, with a line for each property. The line gives the
   method, the result, what the result holds for in the spec's terms, and the time of the final check.
   Below the table, each result gets a section that is written from this template:

   ```
   ### <property>: <result>, by <method>

   Claim: <the claim of the method, in the spec's terms>.

   Trust surface: <what the result relies on besides the spec, from methods.md>.

   How the strengthening was found: <only for a proof with one: by Veil's invariant synthesizer, or
   by the agent, with the time it took>.

   To check it again:

       <the command>
   ```

   For example:

   ```
   ### consistency: proved, by lean

   Claim: consistency holds in every reachable state, for any number of participants.

   Trust surface: the embedding of Quint in Lean, Veil's definitions, and Lean's kernel, which checks
   every step of the proof.

   How the strengthening was found: by Veil's invariant synthesizer, which found 8 clauses in 6.7
   minutes.

   To check it again:

       python3 scripts/quint_gate.py --pins SPEC_PINS --timeout 1800 verify two_phase_commit.qnt --backend veil --main two_phase_commit --proofs two_phase_commit_proofs.lean --invariants consistency
   ```

   The report names the commit of the spec, and whether the spec had changes that were not committed.
   A spec that is in no commit is named by the SHA-256 of its contents. Place the report as described
   above.

For example, a run of a plan for two-phase commit could be reported as this table:

| Property | Method | Result | Holds for | Time |
|---|---|---|---|---|
| `commitStays` | model checking | checked | 3 participants | 44.4 s |
| `consistency` | lean | proved | any number of participants | 15.9 s |
| `allCommitted` | model checking | reached | 3 participants | 38.8 s |

## Lean proofs

The properties that the plan proves in Lean wait for their proofs. For a standalone function
contract, state a theorem in a library proof file and use the
[direct Lean check](references/methods.md#pure-function-theorems). The `holds%` obligations and
`quint verify --proofs` below are for state and temporal properties only.

1. Write the file of obligations, as [methods.md](references/methods.md#lean-obligations) shows it,
   and place it as the report is placed. Suggest that it is put next to the spec.
2. Ask the user who writes the proofs: you, or another agent of the user's choice. The proofs are
   written by following [lean-proofs.md](references/lean-proofs.md), and another agent is given the
   path of that file.
3. A proof replaces a `sorry`. The statement of a theorem is never changed. Neither are the options of
   `quint_module`, except `invariants` and `declared`. The names of the properties stay in
   `(invariants := [...])` and `(temporalProps := [...])`, since the check refuses a property that the file
   does not name there. A temporal property is proved with `prove_temporal_by`, as
   [lean-proofs.md](references/lean-proofs.md#temporal-properties) says, and its theorem needs a proof of
   each invariant that the file names.
   A proof goes over the steps that `#gen_steps` states, and `grind` closes them, as
   [lean-proofs.md](references/lean-proofs.md#choose-the-route) says. A proof over the steps calls no
   SMT solver. A proof names an invariant that states the keys of a map, such as
   `stages.keys() == participants`, as a field of its invariant structure, since
   `quint verify --proofs` adds none by itself. A `sorry` that is written in a file of the proof never
   counts.
4. Check the proofs through the Quint gate with the command that the file names. The first check of a
   spec loads the spec into Lean, which takes minutes for a large spec. A later check with the same
   spec and the same `quint_module` options takes only the time of the proofs. Fix the proofs until
   every property is proved. A property whose proof does not close is a ticket; its statement is never
   weakened to close it.
5. Update the report: each proved property is now `proved`. Once accepted, the proof file is pinned
   ([pin check](../../docs/gates.md#pin-check)).
