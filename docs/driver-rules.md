# Driver rules

A quint-connect driver replays Quint traces against the real code. It is a Cargo dependency of the project under test, not part of qstack. A driver can pass without checking anything. These rules close the known ways. [`scripts/check_driver.py`](../scripts/check_driver.py) checks the first three lexically ([driver rule check](gates.md#driver-rules)); review checks the rest.

| Rule | Why |
|---|---|
| No `type State = ()`. | quint-connect accepts a unit state (`driver/mod.rs:117-120`, `state.rs:64-71`). Nothing is compared, so every trace passes. |
| No `_` arm in `switch!`. | A catch-all arm (`switch.rs:92-96`) swallows every action the driver does not implement, so unimplemented actions pass. |
| Every state type has `#[serde(deny_unknown_fields)]`. | Without it, a spec variable missing from the struct is dropped silently and never compared. |
| Every state type covers every spec variable. | A partial state struct compares only part of the state. With `deny_unknown_fields` a missing field fails deserialization. |
| The sample count is above 1. | One trace checks one path. Name the sample count and seed in the report. |
| Every required action is covered. | Run [trace coverage](gates.md#trace-coverage) on the ITF traces the driver replays. An action that never occurs was never checked. |

quint-connect's own examples break these rules (`two_phase_commit/mbt.rs:11-14`, `tictactoe/mbt.rs:52`). Do not copy them.

A driver result is real-code agreement, method `quint_connect` in the [agreement record](../templates/agreement.tsv). It is not a proof of the code.
