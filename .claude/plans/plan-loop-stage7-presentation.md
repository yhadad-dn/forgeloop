# Plan: plan-loop shows a richer, plain-English presentation when a plan converges

## Goal

Make plan-loop's Stage 7, once a plan passes its reviewer gate, present the plan to the user
in plain-English bullets, with a full file tree, a new-code connection diagram, and an
ADR-shaped design reason, instead of today's one-paragraph summary.

## User Request Summary

The user asked, across several turns, for plan-loop's converged-plan presentation to show:
a summary-style opening (context, what the plan does, a flow chart with icons); a suggested
and justified file structure, following clean/generic/minimal/reused-code conventions; and
all of it in plain English, in an ADR-like format. Through follow-up turns the user refined
this into: more bullets, short sentences, simple English, no internal task/requirement IDs;
a full repo file tree (not just the touched files) with a left-hand label (blank = untouched,
"modify", "new"), colored yellow/green where the surface supports it; and a new diagram
showing the new code's classes/functions, which files hold them, and how they connect to the
rest of the project shown as labeled modules. The user then asked to split the original
three-part upgrade into three separate, scoped plans, and to build this one — the plan-loop
presentation upgrade — first.

## Context

ForgeLoop's plan-loop skill (`skills/plan-loop/SKILL.md`) gates plan approval behind seven
stages. Stage 7 today (`skills/plan-loop/SKILL.md:155-166`) reports the plan path, a
one-paragraph summary, non-blocking findings, confirms no unresolved decisions, and waits for
approval. The plan document itself already has to contain a "Files / Modules" table and a
"Design" section (`skills/plan-loop/plan-format.md:72-89`) to pass Stage 5's self-check
(every design choice must cite a requirement, source, or user decision). This plan extends
those two existing sections so Stage 7 can present by reformatting what the plan is already
required to hold, instead of inventing new content at presentation time.

The flow-chart format Stage 7 reuses is already defined once, in `conventions.md:11-35`, and
used across every ForgeLoop status report — this plan does not change that format, it only
adds two new presentation blocks (a file tree, a new-code diagram) that sit alongside it.

This plan covers presentation only. It does not cover the other two upgrades the user is
also planning (a ForgeLoop-level autonomous mode, and removing the duplicate status bar) —
those are separate, scoped plans, built after this one.

## Reliable Sources

### Authoritative (implementation truth)

| Rank | Name | Location | Covers |
|------|------|----------|--------|
| 2 | plan-loop skill definition | `skills/plan-loop/SKILL.md:155-166` | Stage 7 current behavior, to be rewritten |
| 2 | plan-loop plan format | `skills/plan-loop/plan-format.md:72-89` | Files/Modules table and Design section, to be extended |
| 2 | plan-loop plan template | `templates/plan-loop-plan.md:62-75` | Mirror copy of the format doc, to be extended identically |
| 2 | plan-loop reviewer gates | `skills/plan-loop/review-gates.md:3-21` | Stage 6 "handoff" reviewer row, to gain one more check |
| 2 | Shared flow-chart format | `conventions.md:11-35` | Exact flow-chart shape to reuse, unchanged |
| 2 | Version-of-record location | `README.md`, `.claude-plugin/plugin.json` | Where this plan's version bump is recorded |
| 2 | Repo directory layout | direct listing of the repo tree (this session) | Source for the "full relevant file structure" example and rule |

### Context-Only (not implementation truth)

| Rank | Name | Location | Note |
|------|------|----------|------|
| 3 | CHANGELOG version-bump pattern | `CHANGELOG.md` 0.14.0-0.17.1 entries | Shows the existing style for a version entry; not a spec |

## Requirements

- REQ-1: Stage 7, after Stage 6 passes, presents what the plan is for and what it does as
  short bullets in plain English — no stage, task, or requirement IDs in the user-facing text.
- REQ-2: Stage 7 keeps the existing flow-chart format from `conventions.md`, unchanged.
- REQ-3: Stage 7 shows the full relevant part of the repo file tree, not just the touched
  files. Every file in that tree gets a label: blank for untouched, "modify", or "new". The
  filename is shown in yellow for "modify" and green for "new" when the output surface
  supports color; the word label is always shown too, since not every surface shows color.
- REQ-4: Stage 7 shows a diagram of any new class or function the plan adds: which file holds
  it, a short plain sentence on what it does, and how it connects to the rest of the project.
  Existing project code the new work touches is shown as a plain labeled box (its own short
  sentence), not expanded. When a plan adds no new class or function, this section is replaced
  with one line stating that plainly and why (doc-only change, config-only change, or a pure
  deletion).
- REQ-5: Stage 7 explains the design choice in four short, labeled parts — the problem, the
  choice made, its cost or risk, and the other ways it could have been done — each as one or
  more short bullets, not a paragraph.
- REQ-6: Stage 7 explains, in bullets, why the design stays small: which existing pattern each
  part reuses, what (if anything) is genuinely new and why, and a closing line confirming no
  extra code or steps were added beyond what the task needs.
- REQ-7: Stage 7 still states non-blocking findings (or "nothing to flag") and confirms
  "Unresolved Decisions: NONE" before asking for approval, as today.
- REQ-7a: Stage 7 adds a "how we will prove it works" part, one plain-English bullet per
  task's `RUN_PROOF` entry (what will be run or shown, and what counts as success),
  reusing the `RUN_PROOF` data the plan's "implement-loop Handoff" section already has to
  hold — no new plan-file section, since that data already exists — user decision, mid-build.
- REQ-8: The plan document itself carries the source data for REQ-3 through REQ-6, so Stage 7
  only reformats it: the "Files / Modules" table gains a "Change" column (what changes, and
  how); the "Design" section gains two required parts — a short new-code connection summary
  (or the "no new code" note) and a closing "why this design stays simple" explanation.
- REQ-9: This plan ships as its own version bump, independent of the other two planned
  upgrades — user decision, this conversation.

## Non-Goals

- The ForgeLoop-level autonomous mode upgrade — a separate, later plan.
- Removing the duplicate cost/context status bar — a separate, later plan.
- Any code-level enforcement of this template. Like every other ForgeLoop gate, it stays a
  documented, prompt-level convention, not an executable check beyond the Stage 6 reviewer row
  added by this plan.
- Building real color rendering. This plan documents the color rule for surfaces that already
  support it; it does not add new rendering code anywhere.

## Constraints

- All new or changed user-facing text follows ASD-STE100 (`styles/ste.md`).
- Reuse the existing flow-chart format (`conventions.md:11-35`) verbatim; do not change it.
- Extend `plan-format.md`'s existing Files/Modules table and Design section rather than adding
  unrelated new plan-file sections, per REQ-8.
- Keep `conventions.md` itself untouched — this plan only changes plan-loop's own files.

## Success Criteria

- A sample `/plan-loop` run's Stage 7 output matches every part of the template in the Design
  section below: plain-English bullets with no internal IDs, the unchanged flow chart, a full
  file tree with correct labels, a new-code diagram or its fallback line, and the four-part
  design explanation, all in short bullets.
- `skills/plan-loop/plan-format.md` and `templates/plan-loop-plan.md` stay identical to each
  other after the edit, as they are today.

## Explicit User Decisions

| Decision | User Answer | Resolved in Stage |
|----------|-------------|-------------------|
| What format for Stage 7's write-up? | Plain English, more bullets, short sentences, no internal task/requirement IDs | 3 |
| Should the file list show only touched files, or the full tree? | Full relevant repo tree, with a left-hand label; blank for untouched | 3 |
| How should touched files be marked? | "modify" / "new" labels; yellow for modify and green for new where the surface supports color, word label always shown | 3 |
| Should the presentation show the planned code design, not just files? | Yes — a diagram of new classes/functions, their files, and how they connect to the rest of the project, with the rest of the project shown as labeled modules with short captions | 3 |
| Should this plan cover all three upgrades, or just plan-loop? | Split into three scoped plans; build the plan-loop one first | 3 |
| Should this plan carry its own version bump? | Yes, bump per plan (this plan bumps on its own) | 3 |
| Should the presentation also say how the work will be proven? | Yes, add a "how we will prove it works" part, reusing the existing per-task `RUN_PROOF` data | mid-build |

## Unresolved Decisions

NONE — plan may not proceed to approval with any entry here.

## Design

### The Stage 7 template

Stage 7 presents the plan using this shape. Every part is reformatted from content the plan
is already required to hold (REQ-8); Stage 7 never invents new content at presentation time.

```text
STATUS: Plan ready — {plan title}

WHAT THIS IS FOR
- {One short sentence: what problem or request started this plan.}
- {One short sentence: what the finished work will let you do.}

WHAT WE WILL DO
- {One bullet per main piece of work, in plain words. No task numbers.}

HOW THE WORK FLOWS
{The existing flow-chart format from conventions.md, unchanged.}

FILE STRUCTURE
{The full relevant part of the repo tree. Every file shows, touched or not. A left-hand
label: blank for untouched, "modify", or "new". Filename in yellow for "modify" and green
for "new" when the surface shows color; the word label always shows too.}

 forgeloop/
 ├─ {file}                               {blank, modify, or new}
 ├─ {dir}/
 │   ├─ {file}                           {blank, modify, or new}
 │   └─ {file}
 └─ {file}

DESIGN: NEW CODE AND HOW IT CONNECTS
{Only when the plan adds a real class or function. Each new piece: which file holds it, one
short sentence on what it does. The rest of the project as plain labeled boxes, one short
sentence each. Arrows show which side calls or feeds the other.}

 ┌───────────────────────────┐        ┌───────────────────────────────┐
 │ [new] {name}              │  ──►   │ existing: {module}             │
 │ in: {file}                │        │ {one short sentence}           │
 │ {one short sentence}      │        │                                 │
 └───────────────────────────┘        └───────────────────────────────┘

{When the plan adds no new class or function: skip the diagram, write one line instead —
"This plan adds no new code to diagram. {one short reason why}."}

WHY WE CHOSE THIS DESIGN
- The problem: {one short sentence.}
- Our choice: {one short sentence.}
- What this costs or risks: {one short sentence, or "very little."}
- Other ways we could have done it: {one bullet each, or "we only saw one good way to do
  this."}

WHY THE DESIGN STAYS SIMPLE
- {One bullet per reused pattern: "We reuse X instead of building something new."}
- {One bullet naming the only genuinely new part, if any, and why it has to be new.}
- {One closing bullet: no extra code, no extra steps, beyond what the task needs.}

HOW WE WILL PROVE IT WORKS
- {One bullet per task's RUN_PROOF entry: what will be run or shown (the command, or
  the dry-run trace for a not_applicable task), and what counts as success. Plain
  English, no raw RUN_PROOF block shown.}

THINGS WORTH FLAGGING
- {One bullet per non-blocking note, or "Nothing to flag."}

Everything above is settled. Nothing is left open.

Do you approve this plan, so we can start building it?
```

### Changes needed to produce it

- `plan-format.md`'s **Files / Modules** table gains one column, **Change** (what changes, and
  how). The per-file label in FILE STRUCTURE comes from the existing **Action** column
  (`create`→`new`, `modify`→`modify`); **Change** feeds the plain-English "what we will do"
  text instead.
- `plan-format.md`'s **Design** section gains two required closing parts: a short **New code
  and how it connects** summary (naming each new class/function, its file, and what it talks
  to — or a one-line "no new code" note), and a closing **Why this design stays simple**
  explanation (which patterns are reused, what is genuinely new and why, confirmation that
  nothing extra was added). Both are written as short bullets, matching the Stage 7 output
  shape, so Stage 7 can lift them with no rewriting.
- `templates/plan-loop-plan.md` mirrors both additions, keeping the two files identical, as
  they already are today.
- `skills/plan-loop/SKILL.md` Stage 7 (lines 155-166) is rewritten to the template above:
  build WHAT THIS IS FOR and WHAT WE WILL DO from the plan's Goal and User Request Summary;
  reuse the flow chart unchanged; render FILE STRUCTURE from the Files/Modules table plus a
  directory listing of the plan's touched paths' parent folders; render the new-code diagram
  (or its fallback line) from the Design section's new "New code and how it connects" part;
  render WHY WE CHOSE THIS DESIGN and WHY THE DESIGN STAYS SIMPLE from the Design section's
  existing narrative and its new closing part; keep the non-blocking findings and "Unresolved
  Decisions: NONE" statement; keep waiting for explicit approval before handing off to
  `implement-loop`.
- `skills/plan-loop/review-gates.md`'s Stage 6 "handoff" reviewer row gains one more check:
  the plan has a non-empty Change column, a non-empty "New code and how it connects" part (or
  its fallback note), and a non-empty "Why this design stays simple" part.

### New code and how it connects

This plan adds no new code to diagram. It only changes markdown skill-definition and template
files (`SKILL.md`, `plan-format.md`, `templates/plan-loop-plan.md`, `review-gates.md`) plus the
usual version-bookkeeping files; nothing here is a runnable class or function.

### Why this design stays simple

- The file tree and the new-code diagram both reuse data the plan already has to hold for its
  own Stage 5 self-check; neither adds a new kind of fact to track, only a new way to show it.
- The flow chart is reused exactly as `conventions.md` already defines it; this plan adds
  nothing to that format.
- The only genuinely new writing is the Stage 7 template itself and the two small additions to
  `plan-format.md`'s Design section — both are documentation, not code.
- No new file, class, function, or helper script is introduced anywhere in this plan.

## Files / Modules

| Action | Path | Purpose | Change |
|--------|------|---------|--------|
| modify | `skills/plan-loop/plan-format.md` | Carry the file-change and new-code-connection data Stage 7 needs | Add "Change" column to Files/Modules table; add "New code and how it connects" and "Why this design stays simple" as required closing parts of Design |
| modify | `templates/plan-loop-plan.md` | Keep template and format doc identical | Mirror the same additions |
| modify | `skills/plan-loop/SKILL.md` | Richer Stage 7 presentation | Rewrite Stage 7 (lines 155-166) to the template above |
| modify | `skills/plan-loop/review-gates.md` | Enforce the new plan-file requirements | Add one check to the Stage 6 "handoff" reviewer row |
| modify | `CHANGELOG.md` | Record the release | New version entry for this plan's change |
| modify | `README.md` | Keep version-of-record line accurate | Bump "Current version" line |
| modify | `.claude-plugin/plugin.json` | Version of record | Bump `version` field |
| modify | `.claude-plugin/marketplace.json` | Keep in agreement with `plugin.json` | Bump `plugins[0].version` field (missed in the original plan; `tests/check-plugin.sh` asserts the two agree) |

## Classes / Functions / Signatures

No new function, class, or type signature is introduced. This is a documentation and
skill-instruction change only. Signature consistency: not applicable.

## Task Breakdown

- TASK-1: Extend the plan format
  - Depends on: none
  - Files: `skills/plan-loop/plan-format.md`, `templates/plan-loop-plan.md` (modify)
  - REQs covered: REQ-8
  - Source: `skills/plan-loop/plan-format.md:72-89`

- TASK-2: Rewrite Stage 7
  - Depends on: TASK-1
  - Files: `skills/plan-loop/SKILL.md` (modify)
  - REQs covered: REQ-1, REQ-2, REQ-3, REQ-4, REQ-5, REQ-6, REQ-7, REQ-7a
  - Source: `skills/plan-loop/SKILL.md:155-166`, `conventions.md:11-35`

- TASK-3: Add the Stage 6 check
  - Depends on: TASK-1
  - Files: `skills/plan-loop/review-gates.md` (modify)
  - REQs covered: REQ-8
  - Source: `skills/plan-loop/review-gates.md:3-21`

- TASK-4: Version and release bookkeeping
  - Depends on: TASK-1, TASK-2, TASK-3
  - Files: `CHANGELOG.md`, `README.md`, `.claude-plugin/plugin.json`,
    `.claude-plugin/marketplace.json` (all modify)
  - REQs covered: REQ-9
  - Source: existing `CHANGELOG.md` version-bump pattern; `tests/check-plugin.sh`'s
    version-agreement check (found during this task's own review gate)

## Tests Per Task

| Task | Test file | Test name | What it verifies |
|------|-----------|-----------|-----------------|
| TASK-1 | N/A (doc-only) | Dry-run trace (in Run Proof below) | A sample plan written after the change has a Change column and both new Design parts |
| TASK-2 | N/A (doc-only) | Dry-run trace (in Run Proof below) | A sample `/plan-loop` Stage 7 output matches the template exactly |
| TASK-3 | N/A (doc-only) | Dry-run trace (in Run Proof below) | A plan missing the Change column or either new Design part is flagged BLOCKING at Stage 6 |
| TASK-4 | N/A (doc-only) | Manual check | `CHANGELOG.md`, `README.md`, and `.claude-plugin/plugin.json` all show the same new version number |

## Verification Commands

```bash
claude plugin validate .
claude plugin test .
```

## Risks / Residual Uncertainty

| Risk | Likelihood | Mitigation |
|------|-----------|-----------|
| The box-drawn diagrams may look misaligned on a narrow terminal | low | Keep box widths modest; this is the same risk the existing flow-chart format already accepts |
| The color rule may never trigger on surfaces that do not render raw color in assistant text (for example a browser-based chat view) | medium | The word label ("modify", "new") is always shown regardless of color support, so correctness never depends on color appearing |
| Writing two new required parts into every future plan's Design section makes plans longer | low | Both parts are short bullets, not paragraphs; accepted, since the user asked for more detail here, not less |

## implement-loop Handoff

**Task file**: inline above (TASK-1 through TASK-4)

**Acceptance criteria for implement-loop**:
- REQ-1 through REQ-8 (including REQ-7a) are satisfied by the rewritten Stage 7, the
  extended plan format, and the new Stage 6 check
- REQ-9 is satisfied: this plan's version bump is recorded in `CHANGELOG.md`, `README.md`, and
  `.claude-plugin/plugin.json`, independent of the other two planned upgrades

**Tests to write (TDD)**:
- None — this plan has no runnable production code. All three content tasks are proven by a
  written dry-run trace, confirmed with the user as the run-proof approach for doc-only
  changes.

**Verification commands**:
```bash
claude plugin validate .
claude plugin test .
```

**Run proof** (see `../implement-loop/run-proof.md`):
```text
RUN_PROOF (TASK-1, plan format extension):
  device: not_applicable
  command: n/a — doc/instruction-only change
  justification: no runnable production code; proven by a written dry-run trace
  pass_criteria:
    - a sample plan's Files/Modules table includes a non-empty Change column
    - a sample plan's Design section includes a non-empty "New code and how it connects"
      part (or its fallback note) and a non-empty "Why this design stays simple" part
  exercises: REQ-8

RUN_PROOF (TASK-2, Stage 7 rewrite):
  device: not_applicable
  command: n/a — doc/instruction-only change
  justification: no runnable production code; proven by a written dry-run trace of a sample
    /plan-loop run's Stage 7 output
  pass_criteria:
    - the sample output contains every section of the template in order, in plain-English
      bullets with no internal task/requirement IDs
    - the file structure block shows the full relevant tree with correct blank/modify/new
      labels
    - the new-code block shows either a diagram or the fallback line, correctly chosen
    - a "how we will prove it works" part lists one plain-English bullet per task's
      RUN_PROOF entry, with no raw RUN_PROOF block shown
  exercises: REQ-1, REQ-2, REQ-3, REQ-4, REQ-5, REQ-6, REQ-7, REQ-7a

RUN_PROOF (TASK-3, Stage 6 check):
  device: not_applicable
  command: n/a — doc/instruction-only change
  justification: no runnable production code; proven by a written dry-run trace
  pass_criteria:
    - a plan missing the Change column is flagged BLOCKING at Stage 6
    - a plan missing either new Design part is flagged BLOCKING at Stage 6
  exercises: REQ-8
```

**Checklist**:
- [x] Source check completed using sources listed in this plan
- [x] RED evidence captured: not applicable (doc-only; dry-run trace used instead)
- [x] GREEN evidence captured: not applicable (doc-only; dry-run trace used instead)
- [x] Coverage evidence reported: not applicable (doc-only)
- [x] Clean-code pass completed (tests untouched, suite green)
- [x] Reviewer gate passed (2 iterations: 1 repair pass for findings from the first
      review, then a clean re-review with no new BLOCKING findings)
- [x] Run-proof gate passed: dry-run trace for TASK-1/2/3, manual check for TASK-4
      (`claude plugin validate .`, `claude plugin test .`, and all `tests/check-*.sh`
      green — 353 checks, 0 failed)
- [x] Plan/ADR/docs updated to match what was actually built (this plan amended during
      the build: REQ-7a added, the Action/Change column split corrected, `marketplace.json`
      added to Files/Modules and TASK-4)
- [x] User approved commit
