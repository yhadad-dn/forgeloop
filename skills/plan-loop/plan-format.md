# Plan Format

Plans produced by `plan-loop` must follow this format exactly. Omitting a required
section or leaving a placeholder blocks Stage 5 self-check.

---

````markdown
# Plan: {title}

## Goal

{One sentence. Must match REQUIREMENTS_VALIDATION.goal verbatim.}

## User Request Summary

{Verbatim or close paraphrase of the original request. No interpretation or editing.}

## Context

{Background the implementor needs to understand why this plan exists. Every claim must
cite an authoritative source from the Source Map.}

## Reliable Sources

### Authoritative (implementation truth)

| Rank | Name | Location | Covers |
|------|------|----------|--------|
| 1 | {name} | {URL / file:line / citation} | {aspect} |
| 2 | {name} | {URL / file:line / citation} | {aspect} |

### Context-Only (not implementation truth)

| Rank | Name | Location | Note |
|------|------|----------|------|
| 3 | {name} | {URL / file:line / citation} | {why context only} |

## Requirements

- REQ-1: {requirement — cite source or user decision}
- REQ-N: ...

## Non-Goals

- {item, or "none"}

## Constraints

- {item, or "none"}

## Success Criteria

- {criterion}

## Explicit User Decisions

| Decision | User Answer | Resolved in Stage |
|----------|-------------|-------------------|
| {question posed in Stage 3} | {verbatim user answer} | 3 |

## Unresolved Decisions

NONE — plan may not proceed to approval with any entry here.

## Design

{Narrative or structured description of the approach. Every design choice must cite a
requirement (REQ-N), an authoritative source, or an explicit user decision. No
autonomous choices permitted.}

### New Code And How It Connects

{Required. Short bullets. For each new class or function: which file holds it, and one
short sentence on what it does. Show existing project code it talks to as a plain
labeled box, one short sentence each — do not expand existing code's internals here.
When the plan adds no new class or function, write one line instead: "This plan adds
no new code to diagram." plus one short reason why (doc-only change, config-only
change, or a pure deletion).}

### Why This Design Stays Simple

{Required. Short bullets: which existing pattern each part of the design reuses, what
(if anything) is genuinely new and why it has to be new, and a closing line confirming
no extra code or steps were added beyond what the task needs.}

## Files / Modules

| Action | Path | Purpose | Change |
|--------|------|---------|--------|
| create | {path} | {purpose} | {what changes, and how} |
| modify | {path} | {purpose} | {what changes, and how} |

## Classes / Functions / Signatures

```python
# file: path/to/file.py

def function_name(param: Type) -> ReturnType:
    """One-line docstring."""
    ...
```

{List every public interface introduced or changed. Language-appropriate syntax.}

## Task Breakdown

- TASK-1: {title}
  - Depends on: none
  - Files: {list}
  - REQs covered: REQ-N
  - Source: {authoritative source name}

- TASK-N: ...

## Tests Per Task

| Task | Test file | Test name | What it verifies |
|------|-----------|-----------|-----------------|
| TASK-1 | {path} | {test_name} | {criterion} |

## Verification Commands

```bash
{commands to run after implementation}
```

## Risks / Residual Uncertainty

| Risk | Likelihood | Mitigation |
|------|-----------|-----------|
| {risk} | low/med/high | {mitigation, or "accepted"} |

## implement-loop Handoff

**Task file**: {path to task file generated from this plan, or "inline below"}

**Acceptance criteria for implement-loop**:
- {criterion derived from requirements and design above}

**Tests to write (TDD)**:
- {test name}: {what it must verify and what source backs it}

**Verification commands**:
```bash
{commands}
```

**Run proof** (see `../implement-loop/run-proof.md`): one `RUN_PROOF` block per task
from the Task Breakdown — that file requires every task to carry one, and Stage 7
presents one proof bullet per task from these blocks.
```text
RUN_PROOF (TASK-1, {task title}):
  device: {cpu | gpu | not_applicable}
  command: {exact command}
  cwd: {directory}
  timeout: {HH:MM:SS}
  pass_criteria:
    - exit code 0
    - {change-specific observable signal derived from Success Criteria}
  exercises: {acceptance criteria / code paths the run covers}
```

**Checklist**:
- [ ] Source check completed using sources listed in this plan
- [ ] RED evidence captured
- [ ] GREEN evidence captured
- [ ] Coverage evidence reported
- [ ] Clean-code pass completed (tests untouched, suite green)
- [ ] Reviewer gate passed
- [ ] Run-proof gate passed on the declared CPU/GPU target
- [ ] Plan/ADR/docs updated to match what was actually built, if this change
      invalidated any
- [ ] User approved commit
````

---

## Self-Check Reference (Stage 5)

Before submitting the plan for review, verify:

| Check | Criterion |
|-------|-----------|
| Requirement coverage | Every REQ-N has at least one design element and one test |
| Source traceability | Every design choice cites REQ-N, a source, or a user decision |
| Unresolved decisions | "Unresolved Decisions" section contains only `NONE` |
| No placeholders | No `TODO`, `TBD`, `...`, or `{placeholder}` in the plan |
| Signature consistency | Signatures in "Classes / Functions" match usage in "Task Breakdown" |
| Handoff completeness | "implement-loop Handoff" section is filled and actionable |
| Run proof | Handoff has a complete `RUN_PROOF` with a change-specific pass criterion beyond exit code 0 |
| File-change tracking | Every row in "Files / Modules" has a non-empty `Change` column |
| New-code summary | "Design" has a non-empty "New Code And How It Connects" part, or its "no new code" line |
| Design-reuse summary | "Design" has a non-empty "Why This Design Stays Simple" part |
