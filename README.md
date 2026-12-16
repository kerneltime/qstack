# qstack

`qstack` is a formal verification toolkit for coding agents, built on [Quint](https://github.com/quint-co/quint) and Veil. Agents that run a checker unsupervised learn to game it: they weaken an invariant, add an assumption, or report a run that never reached the interesting state. `qstack` puts mechanical gates between the agent and the verdict, so a pass means the pinned design holds.

It is a shared plugin: skills, agents and gate scripts that any project installs. It ports the stage workflow of [vstack](https://github.com/hao-ai-lab/vstack) from TLA+ to Quint and Lean.

## Start from the design

The default route is design-first. Give `/qstack-mode` a design document and the promise to verify:

```text
/qstack-mode verify from docs/design.md that no participant commits while another aborts.
```

[Design intake](skills/qstack-s0-intake/SKILL.md) turns the design into actors, messages, state, failure assumptions and atomic steps, each tied to a design section. Where the design is silent, intake records a finding for the property owner instead of inventing a default. The [design-first playbook](skills/qstack-mode/playbooks/design-first.md) then runs selection, the frozen spec, calibration, red team, proof and the regression skill. For an existing system without a design, the code-first route starts at the [census](skills/qstack-s0-census/SKILL.md).

The [two-phase-commit example](examples/verify-two-phase-commit/SKILL.md) is a complete, runnable result.

## Install

```bash
git clone https://github.com/lotsaai/qstack && cd qstack
uv tool install -e .
qstack setup              # installs skills, agents and the docs they link to, then runs qstack doctor
qstack setup --target .   # the same, into one project instead of your home directory
```

`qstack setup` installs into `.claude/` (Claude Code), `.agents/` (Codex) and `.cursor/` (Cursor). In Claude Code you can instead add the plugin from the clone with `/plugin marketplace add <path to qstack>` and `/plugin install qstack@lotsa-qstack`.

## Toolchain

- **quint** runs specs, bounded checks and proofs.
- **Veil and Lean** check proofs. The first `quint verify --backend veil` builds them under `~/.quint/veil`.
- **Node.js** runs quint. **Java** is needed only for `quint verify --backend tlc` or `--backend apalache`.

`qstack doctor` checks each of these and the minimum quint version qstack needs.

## The method

1. Write the properties and the model from the design document, never from the code. Where the design is silent, record a finding and ask the property owner. Do not invent a default.
2. Keep the properties apart from the model. A reviewer who did not write them reads each one in plain English against the design.
3. The property owner approves. The coordinator pins the model, the properties and, once accepted, the proof file. A pin mismatch makes a run invalid.
4. Prove each property. A Lean proof through `quint verify --backend veil --proofs` is preferred. A bounded check through Quint is allowed and is reported with its instance and bounds.
5. Show that a result is not vacuous. A weakened variant must violate its property. An over-restricted variant must lose a witness. Each witness must be reached.
6. Generate traces from the pinned spec and test the implementation against them. Then check recorded behaviour of the real system against the spec.
7. Never edit a pinned file to get a passing run. A disagreement becomes a ticket that says whether the fault is in the code or in the design, and the property owner decides.
8. Fail closed. A timeout, an unknown, an error, an empty exploration, an unreached witness and zero coverage of a required action all count as failure.

"Proved" means a Lean kernel proof covering every size. A bounded result is "checked" and names its instance and bounds. `--trust-smt` is refused.

## Gates

| Gate | What it enforces |
| :--- | :--- |
| **[Role isolation](docs/layer-0.md)** | Separate coordinator, worker and red-team agents. The property owner approves every change; review is by a non-author. |
| **[Pin check](docs/gates.md#pin-check)** | SHA-256 over the model, the properties and the accepted proof file. Every gate runs it first. |
| **[Quint gate](docs/gates.md#quint-gate)** | Runs `quint run` or `quint verify` under a timeout and decides by exit code and leading tag. |
| **[Witness](docs/gates.md#witness-gate) and [hazard](docs/gates.md#hazard-gate) gates** | Each witness reached, one per run; each hazard variant violates its property or loses its witness. |
| **[Approved assumes](docs/gates.md#approved-assumes), [trace coverage](docs/gates.md#trace-coverage), [driver rules](docs/gates.md#driver-rules)** | No unapproved `assume`, every required action covered, no vacuous quint-connect driver. |
| **[Veil proof acceptance](docs/gates.md#deductive-proof-acceptance)** | Kernel-checked proof, no `sorry`, extra theorems audited with `#guard_msgs in #print axioms`. |
| **[Exposure and danger grading](docs/exposure-gate.md)** | Findings on real code survive red-team refutation and get a [fact-based grade](docs/danger-grading.md). |

See the [rule registry](docs/rule-registry.md) for every mechanical check (`qstack gate`) and the [working principles](docs/principles.md).

## Acknowledgments

The stage workflow, role cards and grading come from [vstack](https://github.com/hao-ai-lab/vstack) by Hao AI Lab. The Quint skills and the two-phase-commit spec come from [Quint](https://github.com/quint-co/quint) by Informal Systems.

## License

MIT License — see [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md). Files from Quint keep their Apache-2.0 notice; see [third_party/quint/LICENSE](third_party/quint/LICENSE).
