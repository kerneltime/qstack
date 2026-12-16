# Contract: <ID>

## Observable promise

- When <concurrent, exceptional or boundary event> occurs, prevent <caller-visible harm>.
- Promise and parent requirement: <WHAT, not HOW>.

## Sources

- Design section, mandatory on the design-first route: <document and section the promise comes from; a design silent on the case is a finding for the property owner, not a gap to fill>.
- Top-level decomposition, mandatory: <approved top-level promise and derivation>.
- Historical bugs, code-first, required unless consumer requirements are supplied: <historical buggy/fixed source anchors and established repair>.
- Consumer requirements, code-first, required unless historical bugs are supplied: <producer guarantee => consumer precondition; path:line@commit>.
- Consumer scan: <indices, ranges, overwrites, execution context, lifetime, aliases, initialization>.
- One-step induction, required for ledger/protocol contracts before freezing: <single-step counterexample; reachable or unreachable; the supporting invariant it needs, which goes in the Lean proof file, never in the pinned spec>.

## Formalization

- Layer: <state ledger / protocol / computation / alignment>.
- Predicate: <Quint invariant in the pinned properties module, by name>.
- Chain: <upstream Ensures => Requires; Ensures => downstream Requires>.
- Assumptions, scope and unmodeled behavior: <...>.

## Calibration

- Hazard variant and expected violation: <variant module, the invariant it must violate, quint gate command>.
- Over-restricted variant and the observation it must lose: <variant module, observation, command>.
- Witness: <observation reached with one `--observation` per run, or every-size witness theorem in the proof file>.
- Normal and fault-injected real traces: <evidence or explicit pending status>.
- Minimum exposing instance and bounds, and why a smaller one misses it: <...>.
- Minimum-bound and next-bound results: <instance, backend, `--max-steps`, `--max-samples`, seed>.
- Proved or checked: <proved: proof file hash and the `quint verify --backend veil --proofs` result; checked: instance and bounds>.

## Freeze record

- Version / UTC / author / reviewer / property-owner decision: <...>.
- Coordinator-owned pin manifest and hash: <...>.
