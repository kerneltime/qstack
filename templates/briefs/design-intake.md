# Task brief: <unit id>, design intake of <design name>

<!-- Domain template, design-first route: read a design document and extract what the Quint model needs, each item
tied to a design section. Generate the brief with `python3 scripts/make_brief.py FIELDS --out BRIEF.md` and a fields
file whose `template:` line names this file. The method follows the requirements intake of the
qstack-quint-modeling skill (guidelines/from-requirements.md). The code-first route uses instance-writing.md. -->

## Goal and why

The property owner wants the design `<design name>` modelled in Quint, and the model is only as good as its
intake. Read the design and write down its actors, messages, state, failure assumptions and atomic steps, each tied
to the design section that states it. Where the design is silent on something that changes the state or what a
step does, record the silence as a finding for the property owner. Never fill it with a default: a guess written
here becomes a frozen property later. You extract and cite only; no model, no properties and no runs.

<context: a paragraph on what the design covers and what the model will check, or nothing>

## Inputs

- `<design: absolute path of the design document>`: the design at sha256 `<design hash: sha256 of the design document>`, read-only.
- `<qstack root: absolute path of the frozen qstack copy>`: the intake method in
  `skills/qstack-quint-modeling/guidelines/from-requirements.md`.
<inputs: further list items (other design documents, the property owner's earlier answers), or nothing>

## Writable paths

- `<output dir: absolute path of this worker's own output directory>`
<writable: further list items such as a scratch directory, or nothing>

## Forbidden paths and actions

- Blind: no
- Every path outside the writable paths is read-only; never edit the design.
- No git commands that change state, no network, no sub-agents; never read `.env` files.
- Do not use a session scratchpad or any temporary directory outside the writable paths; keep every draft there.
- No Quint files, no properties and no runs in this task.
<forbidden: further list items, one per forbidden path or action with the reason, or nothing>

## What to produce

Write each output file as you go, so that a partial result is usable.

### Method

1. **Actors.** Every participant that acts on its own: processes, nodes, clients, operators, timers.
2. **Messages.** Every message or call between actors, with its sender, receiver and payload.
3. **State.** What each actor remembers and what the network or storage holds, with the domain of each field.
4. **Failure assumptions.** What may fail and how: crash, restart, loss, reordering, duplication, delay, partition,
   Byzantine behaviour. Record what the design says fails and what it says never fails.
5. **Atomic steps.** Each step that changes state, with its guard and its effect, and the grain the design states
   for it: one indivisible step, or steps whose interleaving matters.
6. **Tie each item to the design.** Every row names the section that states it and quotes the sentence exactly. An
   item no section states is not an item; it is a silence.
7. **Silences are findings.** Where the design does not say something that changes the state shape or what a step
   does (an omitted failure, an unstated order, a missing step after a failure, an undefined domain), write it to
   `SILENT.tsv` as a question for the property owner, with the sections you read. Do not answer it yourself.
   Silence on something no property depends on is left out.
8. **Every kind gets a row.** A kind the design has none of gets one row named `none`, tied to the section that
   says so. When no section says so, it is a silence.

- `INTAKE.tsv`: header `item_id	kind	name	statement	design_section	quote`; `kind` is `actor`, `message`,
  `state`, `failure_assumption` or `atomic_step`; `design_section` names the section as the design numbers or
  titles it; `quote` is the sentence copied exactly.
- `SILENT.tsv`: header `gap_id	kind	question	why_it_matters	sections_read`, one row per silence, each a finding
  for the property owner.
- `REPORT.txt`: the counts by kind, each silence in one line, the sections that describe behaviour but gave no row
  and why, and the three items you are least sure of.

## Done evidence

Run each command before handing back and fix what it reports. Save its complete output to a log in your writable
paths.

- command: `/usr/bin/awk -F'\t' 'FNR == 1 {next} NF {n++; if ($2 !~ /^(actor|message|state|failure_assumption|atomic_step)$/) bad++; else if (!($2 in seen)) {seen[$2] = 1; kinds++} if ($5 == "" || $6 == "") untied++} END {printf "items=%d bad_kinds=%d untied=%d kinds=%d\n", n, bad, untied, kinds}' <output dir>/INTAKE.tsv`
  last line matches: `items=[1-9][0-9]* bad_kinds=0 untied=0 kinds=5`
<checks: further checks, each a list item with command and the exact command in backticks, then an indented expected last line, or nothing>

## Hand-back

End the reply with this block, one field per line. Repeat `check`, `log` and `last line` for every command of the
done evidence, in that order; repeat `version` and `written` as needed. A block that does not parse is sent back
unread.

Above the block, reply <reply: the language and length of the reply>: the counts by kind, every silence in one line
with the sections read, and the three items you are least sure of.

```text
BEGIN HANDBACK
verdict: PASS, ISSUES or BLOCKED
check: the exact command, as written under Done evidence
log: absolute path of the file holding that command's complete output
last line: the last line of that log, copied exactly
version: each tool, input and source revision used, with its version or hash
written: each file written, as an absolute path
rules broken: none, or one line per rule broken
END HANDBACK
```
