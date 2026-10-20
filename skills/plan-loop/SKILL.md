---
name: plan-loop
description: >
  Gated planning loop with requirements validation, source authority mapping,
  user-only decision resolution, plan generation, self-check, reviewer gates,
  and approval before implement-loop handoff.
  Invoke with: /plan-loop <request-or-file>.
---

# Plan Loop

## Goal

Produce one verified, implementation-ready plan through a disciplined loop:

```text
load request -> requirements validation -> source authority map
             -> decision gate -> plan generation -> plan self-check
             -> reviewer gate -> approval
```

No plan generation begins until requirements are validated and source authority is
established. No approval is granted while decisions remain unresolved.

Reference files (relative to this skill's directory):

- `requirements-validation.md`
- `source-authority.md`
- `plan-format.md`
- `review-gates.md`

## Inputs

The request can be:

- a file path;
- a short identifier that resolves to a request file;
- inline description.

## Paths, Agents, and Repo Configuration

- File references in this skill are relative to this skill's directory; `../<skill>/`
  points at a sibling ForgeLoop skill.
- ForgeLoop agents (`developer`, `refactorer`, `source-check`,
  `reviewer-*`) are named `forgeloop:<agent>` when ForgeLoop is installed as a plugin,
  and `<agent>` when installed into a repo's `.claude/`.
- Paths like `.claude/plans/` refer to the target repo, never the plugin directory.
- Before Stage 0, read `.claude/forgeloop.md` in the target repo if it exists. Its
  values (test commands, coverage threshold, test-file patterns, forbidden paths,
  Codex policy, declared sources) override the defaults in this skill's files.

## Constants

- `MAX_REPAIR_ITERATIONS = 5`
- Plans are written to `.claude/plans/` by default.
- Divergence reports go to `.claude/plans/divergence-reports/`.

## Stage 0: Load Request

1. Resolve the request (file path, identifier, or inline text).
2. Extract the raw goal and any initial constraints.
3. Proceed immediately to Stage 1.

Initialize:

```text
repair_iteration = 0
plan_converged = false
requirements_validated = false
sources_established = false
decisions_resolved = false
plan_path = ""
```

## Stage 1: Requirements Validation

Read `requirements-validation.md`.

Ask the user concise targeted questions to establish the goal, non-goals, constraints,
and success criteria. Collect all questions in one batch.

**Do not begin Stage 2 until the user has answered all required questions.**

Set `requirements_validated = true` only after returning `REQUIREMENTS_VALIDATION: status: COMPLETE`.

## Stage 2: Reliable-Source Map

Read `source-authority.md`.

List all authoritative sources, rank their authority, and mark context-only sources.

**Stop and ask the user if source authority is missing or conflicting. Do not choose
between conflicting sources autonomously.**

Set `sources_established = true` only after returning `SOURCE_MAP: ESTABLISHED`.

## Stage 3: Decision Gate

Enumerate every unresolved decision and conflict visible at this point.

For each item:
- State the decision or conflict clearly.
- Present the options without recommending one.
- Ask the user to choose.

**Do not make any autonomous decisions. Do not proceed to Stage 4 until every item has
an explicit user answer recorded.**

Set `decisions_resolved = true` after all items are answered.

## Stage 4: Plan Generation

**May only run after Stage 1, Stage 2, and Stage 3 are complete.**

(`requirements_validated = true` AND `sources_established = true` AND
`decisions_resolved = true`)

Use only:
- validated requirements from Stage 1;
- approved sources from Stage 2;
- explicit user decisions from Stage 3.

**Do not discover or rely on new external sources during this stage.** If a new source
seems necessary, stop and return to Stage 2 for user-reviewed approval of that source.

Generate the plan using the format in `plan-format.md`. Write the plan file
and record its path in `plan_path`.

## Stage 5: Plan Self-Check

After generating the plan, verify:

1. **Requirement coverage**: every requirement from Stage 1 is addressed by at least
   one design element.
2. **Source traceability**: every design decision cites a source from Stage 2 or an
   explicit user decision from Stage 3.
3. **No unresolved decisions**: the plan's "Unresolved Decisions" section contains only
   `NONE`.
4. **No placeholders**: no `TODO`, `TBD`, or `...` remain in the plan.
5. **Signature consistency**: all function/class signatures are consistent across the
   plan sections.
6. **File-change tracking**: every row in "Files / Modules" has a non-empty `Change`
   column.
7. **New-code summary**: "Design" has a non-empty "New Code And How It Connects" part,
   or its "no new code" line.
8. **Design-reuse summary**: "Design" has a non-empty "Why This Design Stays Simple"
   part.
9. **Handoff completeness**: "implement-loop Handoff" is filled and actionable.
10. **Run proof**: Handoff has a complete `RUN_PROOF` per task with a change-specific
    pass criterion beyond exit code 0.

If any check fails, revise the plan before entering Stage 6. Do not proceed while any
check is failing.

## Stage 6: Reviewer Gate

Read `review-gates.md`.

Run internal reviewer passes (completeness, traceability, consistency, feasibility,
handoff). Blocking findings enter the repair loop. Stop after `MAX_REPAIR_ITERATIONS`.
There is no Codex review in `plan-loop`; the running code is proven later by the
`implement-loop` run-proof gate.

## Stage 7: Approval Gate

When all Stage 5 checks and Stage 6 gates pass, present the plan using the shape below.
Every part is reformatted from content the plan already holds (its Goal, User Request
Summary, Task Breakdown, Files / Modules table, and Design section) — never invent new
content at presentation time. The one exception is FILE STRUCTURE's untouched neighbor
files: those come from a live listing of the touched directories, not from the plan
file, since the plan never lists files it does not change. Write every part in plain
English, short sentences, and bullets: never name a stage, task, or requirement by its
tracking label (no "REQ-3", no "TASK-2") in this user-facing text.

1. Report `plan_path` to the user as the header line `STATUS: Plan ready — {plan title}`.
2. **WHAT THIS IS FOR**: one or two short bullets, built from the plan's Goal and User
   Request Summary — what started this plan, and what the finished work lets the user do.
3. **WHAT WE WILL DO**: one bullet per main piece of work from the Task Breakdown, in
   plain words, with no task numbers.
4. **HOW THE WORK FLOWS**: the flow-chart format from `conventions.md`, unchanged, built
   from the Task Breakdown's order and dependencies. Since none of the plan's work has
   started yet, every step shows ⬜.
5. **FILE STRUCTURE**: the full relevant part of the repo tree — every file in the
   touched directories, not only the touched files, so the reader sees new and changed
   files next to their untouched neighbors. Each file gets a label from the Files /
   Modules table's `Action` column: blank for untouched, `modify` for an `Action` of
   `modify`, `new` for an `Action` of `create`. Show the filename in yellow for `modify`
   and green for `new` when the output surface supports color; always show the word
   label too, since not every surface shows color. The table's `Change` column (what
   changes, and how) is not this label's source.
6. **DESIGN: NEW CODE AND HOW IT CONNECTS**: reformat the plan's "New Code And How It
   Connects" part as a short diagram — each new class or function, its file, a one-line
   caption, and plain labeled boxes for the existing project code it talks to. When the
   plan's "no new code" line applies, show that one line instead of a diagram.
7. **WHY WE CHOSE THIS DESIGN**: reformat the plan's Design narrative into four short,
   labeled bullet groups — the problem, the choice made, its cost or risk (or "very
   little", when the Design narrative and Risks table name none), and the other ways it
   could have been done (or "we only saw one good way to do this").
8. **WHY THE DESIGN STAYS SIMPLE**: reformat the plan's "Why This Design Stays Simple"
   part as bullets.
9. **HOW WE WILL PROVE IT WORKS**: one bullet per task's `RUN_PROOF` entry from the
   "implement-loop Handoff" section, in plain English — what will be run or shown (the
   command, or the dry-run trace, for a `device: not_applicable` task), and what counts
   as success, without reprinting the raw `RUN_PROOF` block.
10. **THINGS WORTH FLAGGING**: list any non-blocking findings from Stage 6, or "nothing
    to flag".
11. **A plan with unresolved decisions may not be presented for approval.** Verify
    the "Unresolved Decisions" section is `NONE` before presenting; state it plainly
    ("Everything above is settled. Nothing is left open.").
12. **Wait for explicit user approval before handing off to `implement-loop`.** Close
    by asking: "Do you approve this plan, so we can start building it?"

Do not invoke `implement-loop` automatically.

## Repair Loop

```text
while repair_iteration < MAX_REPAIR_ITERATIONS and not plan_converged:
    repair_iteration += 1
    if Stage 6 fails:
        list every blocking finding verbatim
        map each finding to the affected plan section
        revise only those sections
        re-run Stage 5
        re-run Stage 6
    else:
        plan_converged = true
```

If the loop exhausts `MAX_REPAIR_ITERATIONS` without converging, write a divergence
report to `.claude/plans/divergence-reports/` and stop.

## Iteration Log

Record one entry per repair iteration:

```yaml
- repair_iteration: N
  plan_path: <path>
  stage_5_checks: all_pass|partial_fail
  stage_5_failed_checks: [<list or none>]
  stage_6_internal_overall: PASS|FAIL
  stage_6_blocking_count: N
  stage_6_nonblocking_count: N
  converged: true|false
```
