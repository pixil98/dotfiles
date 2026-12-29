# The report

Write for someone who will read it once, decide, and then work through it a step at a time. Keep bullets short, and nest them rather than writing long sentences. Point at `file:line` instead of pasting code.

1. **Header.**
   - **Scope:** its kind, what was reviewed, and at which commit. Line numbers are as of that commit.
   - **Passes:** simplify's four reviewers and sniff, plus anything that didn't run and why, and where the raw reports are.
   - **Confidence:** ✓ marks a claim you checked yourself. Everything else is what a reviewer reported.
2. **Top line.** Three to six bullets:
   - whether the overall shape is sound
   - the bugs
   - the themes the cleanups fall into
   - whether the next planned work would land cleanly
3. **Fix first.** The bugs. For each:
   - the ✓ mark
   - where it is
   - how it fails, and who can trigger it
   - the fix
4. **Decisions.** Number them D1, D2, and so on. For each:
   - the question, in one line
   - the options, and what each one costs
   - your lean, and why
5. **Findings by theme.** For each:
   - the claim
   - its sites
   - the fix
   - who found it, confidence and size, as `[simplify:reuse #3, sniff #2] high/S`
6. **Older problems.** For new code or an MR only: findings marked older, grouped the same way. They're follow-ups, not faults of the change.
7. **Experiments.** Edits that reviewers tried in their snapshots and that a finding relies on, each in a line or two, with what they showed.
8. **Dropped.** Findings that didn't survive checking, one line each, with why.
9. **Plan.**
   - **Phases,** each a list of numbered steps. Each step is one reviewable commit.
   - **Dependencies:** which steps wait on which decision.
   - **Older problems** go in a phase of their own, after the change's own steps.
   - **As steps land,** strike each through and add the date, the commits, and any decisions made along the way, so the plan stays the record:

     ```
     ~~Step~~ Done <date> (<commits>). <decisions>
     ```
