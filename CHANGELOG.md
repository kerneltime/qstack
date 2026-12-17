# Changelog

Releases of the qstack toolkit: skills, templates, documents and scripts. The version is the one carried by the
six manifests: `plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`,
`.cursor-plugin/plugin.json`, `pyproject.toml` and `package.json`.

## 0.1.0

- Imported from hao-ai-lab/vstack at commit `c1398e26` (vstack 0.126.0) without its history, and renamed to qstack:
  skills `qstack-*`, agents `qstack-worker`, `qstack-redteam`, the `qstack` CLI and `QSTACK_*`
  environment variables.
- `qstack doctor` checks Node.js, Quint 0.35.0 or later and the Veil build, with Java only for the TLC and Apalache
  backends.
- Development checks run through hk and mise tasks: `mise run check` (hk's linters and formatters, the document
  check and the hygiene scan), `mise run format`, `mise run test` (every self-test under `tests/`) and
  `mise run verify`. The document check moved from `scripts/check_docs.py` to the `docs:check` task, skips paths
  that git ignores when its root is the top of a git work tree, and is no longer a `qstack gate`. GitHub Actions
  (`.github/workflows/ci.yml`) installs the mise tools and Veil, then runs `mise run verify` on every push and pull
  request.
- The self-tests moved from `scripts/tests/` to `tests/`, so the plugin no longer installs them.
- Removed the GPU job packer (`scripts/gpu_pack.py`, `docs/gpu-jobs.md`) and vstack's logo, workflow animation and
  contributor images.
- New Quint gates: `qstack gate quint-gate` runs `quint run` or `quint verify` after the pin check, under its own
  timeout, and fails a timeout, an error, empty exploration, an unreached witness and a `[warning]` that exits 0;
  it refuses `--trust-smt`, `--state-constraints`, `--inductive-invariant`, `--witnesses` and a second
  `--observation`. `hazards` checks that each hazard variant violates its invariant or loses its witness; each
  variant runs in a scratch copy of the pinned files with only the file it replaces swapped, so the properties
  stay the pinned ones. `check-assumes` fails an `assume` missing from the pinned approval list, `trace-coverage`
  counts required actions
  in ITF traces, and `driver-rules` fails a quint-connect driver with `State = ()`, a catch-all case or a partial
  state struct. The pin check also fails a named file that the pin file does not list.
- Removed the TLA+ gates `tlc-verdict`, `run-tlc` and `assumptions` with their scripts.
- Quint's skills are included as `qstack-quint-lang`, `qstack-quint-modeling` and `qstack-quint-verification`
  (Apache-2.0, from quint-co/quint `18a70955`). They never recommend `--trust-smt`, weakening an invariant or
  fixing without a ticket, and they verify through Veil only.
- Methods are `veil_proof`, `model_check`, `simulation`, `exhaustive_sweep` and `experiment`; `smt` is gone.
  "Proved" means a Lean kernel proof; a bounded result names its instance and bounds.
- `templates/agreement.tsv` has 21 columns: `instance`, `backend` and `bounds` are new, and the mutant columns are
  now `hazard_of` and `hazard_reached`. `templates/briefs/design-intake.md` is new, and `templates/rollback.md`
  requires `Fault: code fault / design gap`.
- The bug ledger starts empty; vstack's 42 SGLang and vLLM rows and the Google Sheet sync are removed.
- `examples/verify-two-phase-commit` replaces the PD KV slot example: a runnable regression on Quint's
  two-phase commit with a Veil proof, an every-size witness, two hazard variants and trace coverage.
- `package.json` makes qstack a pi package. Its `pi` section lists `skills/` and the `extensions/qstack` extension,
  which registers `agents/` with pi-herdr-agents as a role pack. omp reads the same `pi` section and finds
  `skills/` and `agents/` by convention.
- The coordinator is the session that runs `qstack-mode`, not a subagent: vstack's `main` role card is folded into
  the skill, because a subagent cannot ask the property owner for approval. The skill, the coordination loop, S2,
  S5 and S7 name the `qstack-worker` and `qstack-redteam` subagents to start.
- The pi/omp extension also carries the inline-Python refusal that Claude Code gets as a `PreToolUse` hook: with
  `QSTACK_PYTHON_GUARD` set, a `bash` tool call that `scripts/refuse_inline_python.py` refuses is blocked with its
  reason. `QSTACK_PYTHON_HINT` adds the hint.
