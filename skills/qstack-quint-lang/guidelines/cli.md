<!-- Copied from quint-co/quint skills/quint-lang/guidelines/cli.md at 18a70955. Changed by qstack. Apache-2.0, see [LICENSE](../../../third_party/quint/LICENSE). -->
# Quint CLI Reference

## Contents

- [Installation](#installation)
- [Commands Overview](#commands-overview)
- [`quint run` — Simulation](#quint-run--simulation)
- [`quint test` — Deterministic Tests](#quint-test--deterministic-tests)
- [`quint verify` — Veil](#quint-verify--veil)
- [Reading Output](#reading-output)
- [Verbosity Guide](#verbosity-guide)

## Installation

```bash
npm i @informalsystems/quint -g
```

---

## Commands Overview

| Command | Purpose |
|---|---|
| `quint` | Start REPL |
| `quint run` | Random simulation — find invariant violations fast |
| `quint test` | Run deterministic `run` tests |
| `quint verify --backend veil` | Model checking on a finite instance, and Lean proofs with `--proofs` |
| `quint typecheck` | Type-check without running |
| `quint parse` | Parse and resolve imports only |
| `quint compile` | Compile to TLA+ or JSON IR |

---

## `quint run` — Simulation

Randomly walks the state space. Finds obvious violations in seconds.

```bash
quint run spec.qnt \
  --main MyModule \
  --invariant myInvariant \
  --max-steps 100
  # --max-samples defaults to 10000; lower it only for quick debugging, not to confirm a property
```

### Key flags

| Flag | Default | Effect |
|---|---|---|
| `--main` | filename | Module to use |
| `--invariant` | `true` | Invariant name or expression to check |
| `--invariants` | `[]` | Space-separated list of invariant names (all checked with AND) |
| `--observation` | — | One declared observation to look for. qstack passes one per run: quint stops at the first observation a trace reaches. `--witnesses` is deprecated and the gate refuses it. |
| `--max-steps` | 20 | Max steps per trace |
| `--init` | `init` | Name of the init action in the module |
| `--step` | `step` | Name of the step action in the module |
| `--max-samples` | 10000 | Max number of runs before giving up |
| `--seed` | random | Seed for reproducibility |
| `--verbosity` | 2 | Output detail, **0–5**: 0=silent, 1=pass/fail, 2=example trace, 3=+`nondet` picks, 4–5=+evaluator internals |
| `--hide` | `[]` | Variable names to hide from terminal output |
| `--out-itf` | — | Write traces in Informal Trace Format (for ITF Viewer) |
| `--mbt` | false | Emit `mbt::actionTaken` and `mbt::nondetPicks` metadata for MBT |

### Reading output

| Output | Meaning |
|---|---|
| `[violation]`, `"An example execution"` | Invariant violated — counterexample found |
| `[ok] No violation found` | Invariant held across all sampled traces. Decide by exit code and this leading tag, never by a substring: the word "violation" is in the success line. |
| `[observed]` / `[not observed]` (with `--observation`) | The observation was reached / never reached in this sampling |
| `[warning]` | A declared observation no trace reached. quint exits 0; the gate fails it. |

### Verbosity guide

| Level | Shows | When to use |
|---|---|---|
| 0 | Nothing (silent) | Scripted/bulk runs where you only check the exit code |
| 1 | Pass/fail line only | Bulk runs |
| 2 (default) | Example trace (states) | Quick trace understanding |
| 3 | + `nondet` picks / state changes | Debugging failures |
| 4–5 | + evaluator internals | Deep debugging of the tool itself |

### Notifying the user about non-default actions

After calling `quint run` or `quint verify`, if a
non-default `init` or `step` was passed, always include a brief confirmation in your
reply, for example:

> Ran with `--init customInit --step myStep`.

If both are omitted (using Quint defaults), no confirmation line is needed.

### Reproducing a run

```bash
# Capture the seed from a violation, then replay
quint run spec.qnt --invariant myInv --seed 12345 --verbosity 3
```

---

## `quint test` — Deterministic Tests

Runs definitions whose names end in `Test`, or the names selected by `--match`.

```bash
quint test spec.qnt --main MyModule --match testName
```

### Key flags

| Flag | Default | Effect |
|---|---|---|
| `--main` | filename | Module to use |
| `--match` | names ending in `Test` | String or regex to filter test names |
| `--max-samples` | 10000 | Max runs for randomized tests |
| `--seed` | random | Seed for reproducibility |
| `--verbosity` | 2 | Output detail level |

### Reading output

```
[PASS] basicTest
[FAIL] transferTest
```

A `[FAIL]` shows which `.expect()` failed and the state at failure.

---

## `quint verify` — Veil

qstack runs every `quint verify` with `--backend veil`. The default backend is Apalache, which qstack
does not use. Veil downloads Lean and Veil at its first run. In qstack every check runs through
`scripts/quint_gate.py` ([Quint gate](../../../docs/gates.md#quint-gate)), which checks the pins,
applies a timeout and refuses `--trust-smt` and `--inductive-invariant`.

```bash
quint verify spec.qnt \
  --backend veil \
  --main MyInstance \
  --invariants myInvariant
```

Veil's model checker explores every reachable state of a **finite** instance. On an infinite state
space it ignores `--max-steps` and runs until it runs out of memory, so the instance must be finite
and the gate's timeout is required.

### Key flags

| Flag | Default | Effect |
|---|---|---|
| `--backend` | `apalache` | Always `veil` in qstack |
| `--main` | filename | Module to use: an instance for model checking |
| `--invariants` | — | Invariants to check |
| `--no-invariant` | — | Check no invariant, for observations or a temporal property alone |
| `--temporal` | — | Temporal property to check |
| `--search-observations` | — | Report whether each declared observation is reached |
| `--init` | `init` | Name of the init action in the module |
| `--step` | `step` | Name of the step action in the module |
| `--symbolic --max-steps N` | — | Bounded symbolic check of executions up to `N` steps, for every value of the constants |
| `--synthesize-invariant` | — | Ask Veil's synthesizer for clauses that make an invariant inductive |
| `--proofs` | — | Check a Lean proof file; the only route to `proved` |

The verification skill, [qstack-quint-verification](../../qstack-quint-verification/SKILL.md), says
which command each method uses and what its result claims.

### When to use verify vs run

| Tool | Coverage | Cost | Use when |
|---|---|---|---|
| `quint run` | Sampled | Seconds | Early design, quick sanity check |
| `quint verify --backend veil` | All states of a finite instance, or every size with `--proofs` | Minutes–hours | Checks and proofs that the plan approved |

---

## REPL

```bash
quint                           # start blank REPL
quint -r spec.qnt::ModuleName  # load file and import module
```

To drive the REPL **non-interactively** (piping commands from a script/agent), add
`--backend=typescript` — the default Rust backend evaluates nothing on piped stdin
(`ERR_USE_AFTER_CLOSE: readline was closed`). Interactive TTY use works on either backend.

```bash
printf 'init\nstep\nbalances\n' | quint -r spec.qnt::ModuleName --backend=typescript
```

### REPL commands

| Command | Effect |
|---|---|
| `.load spec.qnt` | Load (or reload) a file |
| `.clear` | Reset all session state |
| `.save kettle.qnt` | Save session to file |
| `.seed[=<n>]` | Set (or get) the random seed — makes `nondet`/`oneOf` picks reproducible: same seed, same trace |
| `.exit` | Exit REPL |
| `:type expr` | Show inferred type of expression |

### REPL workflow

```
>>> init              // apply init action (returns true if succeeded)
>>> step              // take one random step
>>> myInvariant       // evaluate an invariant in the current state
>>> myPureFunc(arg)   // call any pure def
>>> :type balances    // inspect type
```

Force a specific state with an anonymous action:

```quint
>>> all { balances' = Set("alice").mapBy(_ => 999), phase' = "ready" }
true
>>> balances
Map("alice" -> 999)
```

---

## Common Patterns

### Check a witness (reachability)

```bash
# One observation per run; [not observed] = unreachable in this sampling
quint run spec.qnt --observation canDecide --max-steps 100
```

### Check a safety invariant

```bash
# Invariant should be SATISFIED — violation means a bug.
# Keep --max-samples at its 10000 default (or higher) when confirming a property;
# don't lower it to go faster. See simulations.md "Choosing --max-samples and --max-steps".
quint run spec.qnt --invariant noNegativeBalances --max-steps 100
```

### Run a specific test

```bash
quint test specTest.qnt --main specTest --match happyPath
```

### Generate an ITF trace for the viewer

```bash
quint run spec.qnt --invariant myWitness --out-itf trace_{seq}.itf.json
```
