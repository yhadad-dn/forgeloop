# Plan: ForgeLoop Autonomous Mode

## Goal

Let a user put a ForgeLoop session into a higher-authority "Autonomous Mode" that stops
waiting for approvals and picks its own recommended choice, stopping only when the goal is
done, a problem changes the design completely, or a decision worth more than $200 is on the
line — without ever being confused with Claude Code's own harness-level "Auto Mode".

## User Request Summary

The user asked for a session-level "autonomous mode" triggered by saying "move to auto mode"
or "autonomous mode". On trigger, the session clarifies the objective first. Once active, it
does not wait for approvals and picks whatever it would have recommended on any judgment call.
It stops only for: the goal is achieved; a bug, error, or problem that changes the design
completely; or a pending decision worth more than $200 in Claude or GPU billing. Through
follow-up turns the user also asked for: an explicit exit phrase in addition to the three stop
conditions; the override defined in one shared place, not scattered across every gate; a
simple rate-of-thumb for the $200 check, not live metered billing; and — in their own words —
"we should make it not hit the idle [checkpoint] when auto, until the mission is accomplished".

## Context

This is the second of three split-out ForgeLoop upgrades. The first (plan-loop's Stage 7
presentation) shipped as 0.18.0 (`.claude/plans/plan-loop-stage7-presentation.md`); the third
(removing a duplicate status bar) is not yet planned. ForgeLoop's skills (plan-loop,
implement-loop, debug-loop, cluster-loop) gate agentic work behind explicit "wait for user" /
"ask the user" instructions — every gate today is prompt-level discipline, not code. No
session-mode flag of any kind exists in the repo: every `FORGELOOP_*` env var covers only
cost-band, heatmap, STE-style, SLURM-host, durable-session, or conventions-injection toggles
(`hooks/session_start.py`, `hooks/cost_heatmap_refresh.py`), none of them session autonomy.

The one existing precedent for "proceed without asking" is cluster-loop's allocation gate,
changed in 0.17.0 (`skills/cluster-loop/allocate.md:18-29`): "There is no approval step: you
may allocate alone, but you MUST tell the user" — followed immediately by six required
announcement fields (node, partition, job name, duration, expiry in Israel time, `scancel`
hint). This plan reuses that same act-then-announce idiom for every decision Autonomous Mode
makes alone, instead of inventing a new reporting style.

`conventions.md` is the one file injected into every session verbatim (confirmed against this
session's own injected text). It already uses a "short rule inline, full rules in a pointed-to
file" pattern for cluster work (`conventions.md:36`, pointing at
`skills/implement-loop/run-card.md`). This plan reuses that same pattern for Autonomous Mode: a
new, short top-level section in `conventions.md` pointing at a new sibling file
`autonomous-mode.md`, instead of writing the full protocol inline (where it would never fit)
or scattering pointer lines across every individual gated skill file. `conventions.md` is
currently at its own enforced cap of 70 lines (`tests/check-plugin.sh`'s "conventions.md is 70
lines" check), with no spare room — this plan must free exactly as many lines as it adds, by
tightening existing wrapped sentences into single lines (a style already used elsewhere in the
file, e.g. the FLOW chart example's own long lines), not by raising the cap — user decision,
this conversation.

The idle-checkpoint convention's exact wording (checked, not assumed) lives in
`hooks/session_picker.py`'s `checkpoint_text` function (starting line 111): the re-arm
condition is "again at the end of EVERY subsequent turn that responds to a real user message
(not a turn that only handles a fired wakeup with nothing in between)". A working precedent
for broadening exactly this condition already exists and ships today:
`skills/implement-loop/run-card.md:51-54` — "a ScheduleWakeup call replaces any pending one,
including the session-continuity idle checkpoint... In the same turn in which you show the
finish card, call ScheduleWakeup(3420) again" — a turn that only shows a finish card, not one
that answers the user, still re-arms it. This plan reuses that same idiom: while Autonomous
Mode is active, `autonomous-mode.md` instructs the agent to re-arm the idle checkpoint every
turn, the same way that finish-card turn already does — no change to
`hooks/session_picker.py` itself is needed, since the agent follows whichever instruction file
is more specific to the moment (the same "later/more specific layer wins" principle
`conventions.md`'s own injected framing already states).

## Reliable Sources

### Authoritative (implementation truth)

| Rank | Name | Location | Covers |
|------|------|----------|--------|
| 2 | Cluster no-approval precedent | `skills/cluster-loop/allocate.md:18-29` | Act-then-announce idiom to reuse for every autonomous decision |
| 2 | Run-card idle-checkpoint interaction | `skills/implement-loop/run-card.md:51-54` | Existing precedent: a non-user-message turn re-arms/replaces the 3420s idle checkpoint |
| 2 | Session-continuity hook | `hooks/session_picker.py:111-134` | Exact current idle-checkpoint text and re-arm condition to broaden during Autonomous Mode (read only — not edited) |
| 2 | Shared conventions | `conventions.md` (70 lines total; Cluster bullet at line 36) | Injected session text; inline-plus-pointer pattern to reuse; the file's enforced line cap |
| 2 | Plugin line-count test | `tests/check-plugin.sh` ("conventions.md is 70 lines") | The enforced cap this plan must not break |
| 2 | Existing approval gates to defer under Autonomous Mode (final, as built) | `skills/plan-loop/SKILL.md:92,106,210`; `skills/debug-loop/SKILL.md:117-119,188`; `skills/implement-loop/reports.md:52`; `skills/implement-loop/SKILL.md:38`; `skills/implement-loop/source-check.md:42`; `skills/implement-loop/run-proof.md:28-30,63,86-90` | The set of "wait for user" / "ask the user" judgment-call points Autonomous Mode must be able to skip, each with its own recommended-choice-instead. Sorted by the test in `autonomous-mode.md`'s own "which list a gate belongs to" section: a groundable recommendation is possible, versus the next row, where it is not. (Three Stage B rounds moved `implement-loop/SKILL.md:93`, `run-proof.md:31`, `run-proof.md:134`, and `run-card.md`'s timeout clause into the next row, and added debug-loop's evidence-conflict gate and the `device: not_applicable` justification here.) |
| 2 | Hard aborts and un-recommendable gates to keep (not approval gates) | `skills/cluster-loop/preflight.md:18,30,42,68` (Tailscale/SSH/tmux/node-map hard aborts); `skills/cluster-loop/SKILL.md:54,93` (missing node-map; umbrella "abort on any hard failure"); `skills/implement-loop/SKILL.md:93,118,168,275` (dirty-tree; incomplete `RUN_PROOF`; `ERROR` handling, twice); `skills/implement-loop/run-proof.md:31-32,128-131,134` (missing `RUN_PROOF`; `ERROR` handling; a timeout classification — "do not decide autonomously"); `skills/implement-loop/run-card.md:44-46` (the parallel timeout/`lost`/`error` text) | Precondition failures, `ERROR` states, and gates whose own text rules out forming a recommendation stay hard stops even in Autonomous Mode — treated as stop-condition-2, not a routine approval to skip |
| 2 | Version-of-record locations | `README.md`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` | Where the version bump is recorded (marketplace.json confirmed in scope from the start, after being a gap caught in the first upgrade) |
| 3 | Claude API pricing | live-loaded skill reference (no local file; current list prices as of this plan's writing) | Rough per-token cost estimate for the Claude side of the $200 rate table — an estimate, not metered truth, and may drift; the table says so |

### Context-Only (not implementation truth)

| Rank | Name | Location | Note |
|------|------|----------|------|
| 3 | First upgrade's plan | `.claude/plans/plan-loop-stage7-presentation.md` | Shows the accepted dry-run-trace style and plan-format shape for a doc-only ForgeLoop-on-ForgeLoop change; not a spec for this plan's content |
| 4 | Market GPU cloud rental prices | general knowledge, no cited source | Basis for the GPU side of the $200 rate table's placeholder figure, since this cluster is on-prem hardware with no literal per-hour bill; explicitly a placeholder, not a real internal rate |

## Requirements

- REQ-1: Define "ForgeLoop Autonomous Mode", triggered by the user saying "move to auto mode"
  or "autonomous mode" (case-insensitive, natural phrasing variants), named so it is never
  confused with Claude Code's own harness-level "Auto Mode" system reminder — user decision.
- REQ-2: On trigger, the session clarifies the objective with the user, in one or two
  sentences, and waits for confirmation before acting with the new authority — the one
  mandatory stop before Autonomous Mode takes effect — user decision. This does not reach
  backward into a loop already in its own opening questions: plan-loop's Stage 1
  (`requirements-validation.md:46`, `SKILL.md:82`) and debug-loop's Stage 1
  (`symptom-validation.md:40`, `SKILL.md:107`) still ask their own clarifying questions in
  full before any plan or report is generated, the same as outside Autonomous Mode — design
  inference, named explicitly after Stage 6 found it was only implied.
- REQ-3: Once confirmed, the session treats every "wait for user" / "ask the user" instruction
  listed in the source map's "Existing approval gates" row as satisfied by its own recommended
  choice, reusing the act-then-announce idiom (cite `skills/cluster-loop/allocate.md:18-29`):
  announce the choice made, concretely, the next time the session reports anything to the
  user — never silently — user decision.
- REQ-4: The session stops only on: (a) the goal is achieved; (b) a bug, error, or problem that
  changes the design completely; (c) a pending decision worth more than $200 in Claude/Claude
  Code billing or GPU/cluster billing — user decision.
- REQ-5: An explicit exit phrase (e.g. "stop autonomous mode", "exit auto mode") also ends the
  mode at any time, independent of REQ-4's three stop conditions — user decision.
- REQ-6: The override is defined once, in a new file `autonomous-mode.md`, pointed to by one
  short new section in `conventions.md` — not by adding pointer lines to every individual gated
  skill file — user decision.
- REQ-7: The ">$200" judgment uses a simple, fixed, documented rate-of-thumb table: a GPU side
  (node-hours × a clearly-labeled placeholder $/GPU-hour figure, since this is on-prem
  hardware with no real per-hour bill, noted for replacement once a real internal rate exists)
  and a Claude side (an estimated token cost for a planned long run or multi-agent fan-out ×
  current list pricing, noted as an estimate that may drift) — re-checked before each large
  action, not computed once — user decision.
- REQ-8: Hard aborts on failed preconditions (cluster-loop's pre-flight checks — Tailscale,
  SSH, tmux, missing node-map — and its umbrella "abort on any hard failure" rule,
  implement-loop's dirty-tree block, and any `ERROR` run-proof or run-record state) are not
  bypassed by Autonomous Mode; hitting one is stop-condition-2 (REQ-4b) territory, not a
  routine approval to skip — design inference, cites the source map's "Hard aborts to keep"
  row in full.
- REQ-9: While Autonomous Mode is active and no stop condition or exit phrase has fired, every
  turn — not only ones that answer a real user message — re-arms the 57-minute idle checkpoint,
  the same way `skills/implement-loop/run-card.md:51-54` already re-arms it from a finish-card
  turn. This is the existing idiom, broadened by one condition, not a new timer mechanism; no
  change to `hooks/session_picker.py` is needed, since `autonomous-mode.md` is the more
  specific instruction the agent follows while the mode is active — user decision (given
  verbatim: "we should make it not hit the idle when auto, until the mission is accomplished").
  Normal behavior (only a real user message re-arms it) resumes the instant the mode ends.
- REQ-10: `conventions.md` gains one new, short, top-level "## Autonomous Mode" section,
  placed first (before "## Status reports"), since it is a cross-cutting authority rule, not a
  formatting convention. It fits inside the file's existing 70-line cap by tightening other
  sections' wrapped sentences into single lines (a style the file already uses elsewhere),
  with no net line increase and no change in meaning — verified by `wc -l conventions.md` and
  `tests/check-plugin.sh`'s existing check — user decision, this conversation.
- REQ-11: This plan carries its own version bump (the next version after 0.18.0), independent
  of the still-unplanned third upgrade — user decision, matching the first upgrade's pattern.

## Non-Goals

- Changing Claude Code's own harness-level "Auto Mode" feature or its system reminder.
- Building a code-enforced state machine or flag for Autonomous Mode; it stays a documented,
  prompt-level convention, like every other ForgeLoop gate (including cluster-loop's existing
  no-approval precedent).
- Changing cluster-loop's existing no-approval allocation behavior (already matches the
  act-then-announce idiom this plan reuses).
- Wiring the $200 heuristic into live metered cost tracking (`hooks/session_cost.tsx`,
  `skills/cluster-loop/cluster_status.py`) — explicitly ruled out in favor of a documented rule
  of thumb.
- The third ForgeLoop upgrade (removing the duplicate status bar) — a separate, not-yet-built
  plan.
- Bypassing any hard-abort precondition (REQ-8) — never in scope for "things Autonomous Mode
  skips".
- Raising `conventions.md`'s enforced 70-line cap — explicitly ruled out in favor of trimming.

## Constraints

- All new user-facing text follows ASD-STE100 (`styles/ste.md`).
- Reuse the existing act-then-announce idiom (`skills/cluster-loop/allocate.md:18-29`) for how
  Autonomous Mode reports a decision it made alone, instead of a new reporting style.
- Reuse the existing ScheduleWakeup replace/re-arm idiom (`skills/implement-loop/run-card.md
  :51-54`) for the idle-checkpoint interaction (REQ-9), instead of a new timer mechanism.
- `conventions.md` must stay at or under its existing 70-line cap; any addition there is offset
  by trimming, never by raising the cap (REQ-10).
- Version bump follows the existing pattern: `CHANGELOG.md` entry, `.claude-plugin/plugin.json`
  and `.claude-plugin/marketplace.json` version fields (both, from the start — a gap caught and
  fixed during the first upgrade), `README.md` "Current version" line.

## Success Criteria

- A written dry-run trace shows, in order: the trigger phrase recognized; the objective
  clarified and confirmed with the user; a judgment call resolved without asking, with the
  choice announced, not hidden; a simulated >$200 case correctly stopping the session; the
  explicit exit phrase ending the mode; and a simulated long wait during which the idle
  checkpoint is shown being re-armed every turn instead of going dormant.
- `conventions.md` is still exactly at or under 70 lines after the addition, confirmed by
  `wc -l` and `tests/check-plugin.sh`; its existing sections keep their original meaning.
- `autonomous-mode.md` names every gate listed in the source map's "Existing approval gates"
  row — none silently missed.

## Explicit User Decisions

| Decision | User Answer | Resolved in Stage |
|----------|-------------|-------------------|
| How should existing "wait for user" gates learn to defer to Autonomous Mode? | "Shared doc only" — define it once, no pointer lines added to each gate | 3 |
| Should Autonomous Mode support an explicit exit phrase? | "Yes, add an exit phrase" | 3 |
| How should the session judge a ">$200 decision"? | "Simple fixed-rate rule of thumb" | 3 |
| Should a resumed session remember autonomous-mode status after the idle checkpoint? | "We should make it not hit the idle when auto, until the mission is accomplished" (redirected the question: fix the idle-fire condition itself, see REQ-9) | 1 (earlier conversation) |
| Run proof for this doc-only plan? | "not_applicable, proven by a dry-run trace", matching the first upgrade | 1 |
| Should this plan carry its own version bump? | Yes, independent of the third upgrade | 1 |
| How should the $200 table's GPU rate be set, given no real cloud bill exists? | "A conservative placeholder rate", clearly labeled as an estimate | 1 (this session) |
| How should the plan make room in conventions.md's 70-line cap? | "Trim existing text to make room", not raise the cap | 1 (this session) |

## Unresolved Decisions

NONE — plan may not proceed to approval with any entry here.

## Design

### The `autonomous-mode.md` protocol (new file, repo root, sibling to `conventions.md`)

- **Name and trigger**: call it "ForgeLoop Autonomous Mode" in every reference. Trigger: the
  user says "move to auto mode" or "autonomous mode" (REQ-1).
- **Activation**: state the objective back to the user in one or two sentences and get
  confirmation before acting with the new authority (REQ-2). This is the one mandatory stop.
- **Authority granted**: every gate in the source map's "Existing approval gates" row is
  treated as satisfied by the session's own recommended choice, announced concretely (not
  silently) using the act-then-announce idiom (REQ-3, REQ-6).
- **Not overridden**: the hard aborts in the source map's "Hard aborts to keep" row stay hard
  stops; hitting one is stop-condition-2 territory (REQ-8).
- **Stop conditions**: goal achieved; a bug/error/problem that changes the design completely;
  a pending decision worth more than $200 (REQ-4). Plus an explicit exit phrase (REQ-5).
- **$200 rate table**: a short table with two rows — GPU (node-hours × a labeled placeholder
  $/GPU-hour figure, with a one-line note to replace it once a real internal rate exists) and
  Claude (an estimated token cost for the planned action × current list pricing, with a
  one-line note that list prices may have changed since this was written) — used as a
  napkin-math check before any action whose scale is uncertain, re-checked before each large
  action rather than computed once (REQ-7).
- **Idle-checkpoint interaction**: while active and no stop condition has fired, re-arm the
  idle checkpoint every turn, not only turns that answer the user, reusing
  `run-card.md:51-54`'s exact mechanism (REQ-9). The moment a stop condition or the exit phrase
  ends the mode, normal behavior (only a real user message re-arms it) resumes.
- **Exit**: the explicit phrase always ends the mode, independent of the three stop conditions
  (REQ-5).

### `conventions.md`'s one new section

A new top-level section, placed first (before "## Status reports"):

```
## Autonomous Mode

Trigger: the user says "move to auto mode" or "autonomous mode". Clarify the objective first,
then stop waiting for approval and pick what you would have recommended, announcing it.
Stop only when the goal is achieved, a problem changes the design completely, a decision
worth more than $200 is on the line, or the user says to stop. Separate from Claude Code's own
harness-level "Auto Mode". Full rules: `autonomous-mode.md`.
```

To make room without raising the file's 70-line cap (REQ-10), tighten four existing spots that
already wrap a single sentence across two source lines, merging each into one line, with no
change in meaning: the "## Times" paragraph; the worked FLOW/PROGRESS example (drop the
optional `earlier:` line and one example progress-bar line — both explicitly optional or
redundant with the pattern already shown by the remaining bars); the Cluster bullet's closing
"Runs..." sentence; and one wrapped sentence each in Summaries items 2 and 4. The result is
checked by `wc -l conventions.md` and `tests/check-plugin.sh` before this task is called done.

### New code and how it connects

This plan adds no new code to diagram. It only adds one new markdown file
(`autonomous-mode.md`) and tightens/extends `conventions.md`, a markdown file; nothing here is
a runnable class or function.

### Why this design stays simple

- The authority rule reuses cluster-loop's existing act-then-announce idiom instead of
  inventing a new way to report an autonomous decision.
- The idle-checkpoint fix reuses `run-card.md`'s existing re-arm call instead of a second timer
  mechanism, and needs no code change at all — `autonomous-mode.md` is simply a more specific
  instruction the agent already knows how to prefer while active.
- The override lives in exactly one new file, pointed to by one short line in `conventions.md`,
  instead of being duplicated across every gated skill file.
- The $200 table is a documented rule of thumb, not a new cost-tracking system — no new code,
  no new state, in the repo's billing or cluster-status tooling.
- No new file, class, function, or helper script is introduced anywhere except the one new
  documentation file this plan is entirely about.

## Files / Modules

| Action | Path | Purpose | Change |
|--------|------|---------|--------|
| create | `autonomous-mode.md` | Full ForgeLoop Autonomous Mode protocol | New ~45-line doc: trigger, clarify step, authority/override list, hard-abort exceptions, $200 rate table, idle-checkpoint interaction, exit phrase |
| modify | `conventions.md` | Point every session at the new protocol, within the existing line cap | Add one ~6-line "## Autonomous Mode" section (placed first); tighten four existing wrapped sentences elsewhere into single lines to offset the addition; net line count unchanged |
| modify | `CHANGELOG.md` | Record the release | New version entry covering this change |
| modify | `README.md` | Keep version-of-record line accurate | Bump "Current version" line |
| modify | `.claude-plugin/plugin.json` | Version of record | Bump `version` field |
| modify | `.claude-plugin/marketplace.json` | Keep in agreement with `plugin.json` | Bump `plugins[0].version` field (included from the start this time) |

## Classes / Functions / Signatures

No new function, class, or type signature is introduced. This release only adds one
documentation file and tightens/extends another. Signature consistency: not applicable.

## Task Breakdown

- TASK-1: Write the ForgeLoop Autonomous Mode protocol
  - Depends on: none
  - Files: `autonomous-mode.md` (create)
  - REQs covered: REQ-1, REQ-2, REQ-3, REQ-4, REQ-5, REQ-7, REQ-8, REQ-9
  - Source: `skills/cluster-loop/allocate.md:18-29`, `skills/implement-loop/run-card.md:51-54`,
    the full "Existing approval gates" and "Hard aborts to keep" source-map rows, explicit
    user decisions above

- TASK-2: Point conventions.md at it, within the line cap
  - Depends on: TASK-1
  - Files: `conventions.md` (modify)
  - REQs covered: REQ-6, REQ-10
  - Source: `conventions.md:36` (existing inline-plus-pointer pattern),
    `tests/check-plugin.sh` (the 70-line check)

- TASK-3: Version and release bookkeeping
  - Depends on: TASK-1, TASK-2
  - Files: `CHANGELOG.md`, `README.md`, `.claude-plugin/plugin.json`,
    `.claude-plugin/marketplace.json` (all modify)
  - REQs covered: REQ-11
  - Source: existing `CHANGELOG.md` version-bump pattern; the version-agreement check in
    `tests/check-plugin.sh`

## Tests Per Task

| Task | Test file | Test name | What it verifies |
|------|-----------|-----------|-----------------|
| TASK-1 | N/A (doc-only) | Dry-run trace (in Run Proof below) | Trigger → clarify → autonomous decision, announced → a simulated hard-abort precondition (e.g. a dirty tree) stays a hard stop, not bypassed → each of the three stop conditions shown separately (goal achieved, a design-changing problem, a simulated >$200 case) → exit phrase → idle-checkpoint re-arm every turn, end to end |
| TASK-2 | N/A (doc-only) | `wc -l conventions.md`; `bash tests/check-plugin.sh` | File is still ≤70 lines; existing check still passes; new section present |
| TASK-3 | N/A (doc-only) | `bash tests/check-plugin.sh && bash tests/check-implement-loop-skill.sh` | `plugin.json`, `marketplace.json`, and `CHANGELOG.md` agree on the new version (`check-plugin.sh`); `README.md`'s "Current version" line agrees too (`check-implement-loop-skill.sh`'s own README-version check, since that is where it actually lives) |

## Verification Commands

```bash
claude plugin validate .
claude plugin test .
bash tests/check-plugin.sh
bash tests/check-implement-loop-skill.sh
wc -l conventions.md
```

## Risks / Residual Uncertainty

| Risk | Likelihood | Mitigation |
|------|-----------|-----------|
| `conventions.md`-only override wording may not be forceful enough to make every skill-specific gate reliably defer, since ForgeLoop has no code-level enforcement anywhere | medium | accepted — matches how every other ForgeLoop gate already works (prompt discipline); the non-chosen "pointer lines in each gate" option stays available if real sessions show the gates ignore it |
| The $200 rule of thumb is an estimate, not a metered figure; a fast autonomous session could misjudge scale before noticing | medium | the heuristic is re-checked before each large action, not computed once; accepted since the user explicitly chose a rule of thumb over live metering |
| "No idle checkpoint until mission accomplished" could, in a true hang, delay the 57-minute safety net indefinitely | medium | the exit phrase and the unchanged hard-abort gates (REQ-8) mean a real hang is stop-condition-2 territory and must end the mode, not loop forever; accepted |
| Tightening four wrapped sentences in `conventions.md` to free line budget could subtly change meaning if done carelessly | low | each tightened sentence is checked word-for-word against the original during Stage B review before being counted as behavior-preserving |
| The GPU placeholder rate and Claude list-price estimate will go stale over time | medium | both are explicitly labeled as estimates in the table itself, with a note to replace the GPU figure once a real internal rate exists; accepted as inherent to a rule-of-thumb, not a defect |

## implement-loop Handoff

**Task file**: inline above (TASK-1 through TASK-3)

**Acceptance criteria for implement-loop**:
- REQ-1 through REQ-9 are satisfied by `autonomous-mode.md`
- REQ-6 and REQ-10 are satisfied by the new `conventions.md` section and the line-budget trim
- REQ-11 is satisfied: the version bump is recorded in all four version-of-record files

**Tests to write (TDD)**:
- None — no runnable production code. TASK-1 is proven by a dry-run trace; TASK-2 and TASK-3
  are proven by `wc -l`, `claude plugin validate .`/`test .`, and `tests/check-plugin.sh`,
  confirmed with the user as the run-proof approach for doc-only changes

**Verification commands**:
```bash
claude plugin validate .
claude plugin test .
bash tests/check-plugin.sh
bash tests/check-implement-loop-skill.sh
wc -l conventions.md
```

**Run proof** (see `../implement-loop/run-proof.md`):
```text
RUN_PROOF (TASK-1, ForgeLoop Autonomous Mode protocol):
  device: not_applicable
  command: n/a — doc/instruction-only change
  justification: no runnable production code; proven by a written dry-run trace
  pass_criteria:
    - the trace shows the trigger phrase recognized and the objective clarified and
      confirmed
    - the trace shows a judgment call resolved without asking, with the choice announced
    - the trace shows a simulated hard-abort precondition stopping the session as a hard
      stop, not bypassed as a routine approval
    - the trace shows the session stopping on each of the three stop conditions,
      demonstrated separately: a simulated goal-achieved case, a simulated
      design-changing problem, and a simulated >$200 case
    - the trace shows the exit phrase ending the mode
    - the trace shows the idle checkpoint being re-armed every turn during an active
      simulated wait, not going dormant
  exercises: REQ-1 through REQ-9

RUN_PROOF (TASK-2, conventions.md addition within the line cap):
  device: cpu
  command: wc -l conventions.md && bash tests/check-plugin.sh
  cwd: /home/dn/research/forgeloop
  timeout: 00:05:00
  pass_criteria:
    - exit code 0
    - conventions.md reports 70 lines or fewer
    - tests/check-plugin.sh's "conventions.md is 70 lines" check passes
  exercises: REQ-6, REQ-10

RUN_PROOF (TASK-3, version bookkeeping):
  device: cpu
  command: bash tests/check-plugin.sh && bash tests/check-implement-loop-skill.sh
  cwd: /home/dn/research/forgeloop
  timeout: 00:05:00
  pass_criteria:
    - exit code 0 for both scripts
    - check-plugin.sh's version-agreement checks for plugin.json, marketplace.json, and
      CHANGELOG.md pass on the new version number
    - check-implement-loop-skill.sh's README-version check ("README shows the
      plugin.json version") passes on the new version number
  exercises: REQ-11
```

**Checklist**:
- [x] Source check completed using sources listed in this plan
- [x] RED evidence captured: not applicable (doc-only; dry-run trace / wc -l / check-plugin.sh
      used instead)
- [x] GREEN evidence captured: not applicable (doc-only)
- [x] Coverage evidence reported: not applicable (doc-only)
- [x] Clean-code pass completed: not applicable for this doc-only change; 4 reviewer rounds
      (correctness, security, hygiene) served the equivalent function
- [x] Reviewer gate passed (4 iterations: 3 repair passes for real findings each round,
      a 4th clean pass with zero BLOCKING findings from either reviewer)
- [x] Run-proof gate passed on each task's declared target (cpu for TASK-2/TASK-3, all green;
      dry-run trace for TASK-1, user-confirmed `not_applicable` device)
- [x] Plan/ADR/docs updated to match what was actually built: this plan's source-map rows
      were synced to the final citation set after 3 rounds of corrections; README.md's two
      "no autonomous choices" lines were qualified to acknowledge this mode
- [x] User approved commit
