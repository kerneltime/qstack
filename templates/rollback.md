# Rollback Ticket: <one issue>

- Origin task, role and actual UTC timestamp: <...>.
- From stage / to stage / property: <...>.
- Frozen artifact and SHA256: <...>.
- Responsible upstream owner and failed exit check: <...>.
- Fault: <code fault / design gap>. Required. A code fault means the code breaks a property the frozen design states. A design gap means the design is silent or wrong about the case. The property owner decides which one holds.

## Evidence

- Counterexample: <property, mechanism, the Quint trace or ITF file (`quint run --out-itf`), the quint gate command and its `VERDICT` line>.
- Trace: <hash, first divergent event, mismatch class, reproduction command>.
- Source: <design section, or path:line@commit and short excerpt>.
- Confidence: <execution-supported or reproduced on real code; items without run evidence remain leads>.

## Proposed repair

- Minimal change and alternatives: <...>.
- Staging directory / regression command / before-and-after table: <...>.
- Affected downstream checks and pins: <...>.

## Approval and application

| Artifact | Decision owner | Application |
|---|---|---|
| Promise, design, and the pinned model, properties, instance modules, hazard list, approved assumes and proof file | Property owner | Coordinator re-pins only after the recorded approval |
| Gate scripts | Coordinator | Assigned gate maintainer; attack regression |
| Code-first model before its pin | Coordinator review | Worker creates a new version; full recalibration |
| Maps and historical anchors | Coordinator | Assigned investigator; evidence re-review |

Never edit the upstream frozen artifact from the downstream role. Never weaken a promise, an invariant or a guard to obtain a passing verdict.

## Resolution (property owner, applied by the coordinator)

- Property owner's decision (code fault or design gap, accepted or rejected) and where it is recorded: <...>.
- Applied files/hashes, updated pins and independent rerun: <...>.
- Closed at actual UTC: <...>.
