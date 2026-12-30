---
name: build
description: >-
  Carries out a code change from a design, one reviewable step at a time. The
  design can come from prowl:design, a step of prowl:smells' plan, or the
  user, in the shape prowl's references/design.md gives. It does refactors
  first with no behavior change, then the change. After each step it runs
  the checks, shows the step works, breaks the change on purpose to see a
  test catch it, and checks for overlap and test data before handing the
  step over. Use when a design is ready to build. It doesn't redesign: when
  the code won't take the design, it stops and says so.
argument-hint: "[the design, or where it is]"
---

# Build

Carry out a design, a step at a time, and hand each step over with proof that it works.

## Rules that hold throughout

- **Build what the design says.** If a step can't be done as designed, stop and say what's different. Don't redesign while building. A small difference, such as a file name the design didn't foresee, can be made and listed. One that changes the shape means the design needs changing: stop and hand back, saying why, and leave redesigning to whoever called this.
- **Work where the caller says,** on a branch named as the repo or the user's conventions say.
- **Commit only when told to.** Each step is its own commit, with a message in the repo's or the user's style. Leave a step that's waiting for review uncommitted or staged, so each step's diff stays apart.
- **Don't push, and don't call remote services,** unless the user asks.
- **Raise decisions; don't make them,** as `${CLAUDE_PLUGIN_ROOT}/references/decisions.md` says. The user decides when they're there, or else the skill that called this one.

## Each step

1. **Make the change.**
   - **A refactor** changes no behavior. Keep tests passing, and change as few as possible. A test that needs a different assertion means behavior changed, so stop and say so.
   - **A change** comes with its tests, where tests for that code normally live.
2. **Run the repo's checks:** build, formatting, lint and tests, as the repo runs them. A command is stopped after two minutes by default, so run a long suite in the background. Run tests with a timeout, as the line on timeouts in the "What each worker is told" section of `${CLAUDE_PLUGIN_ROOT}/references/workers.md` says.
3. **Show it works,** as the step's Shown by says. For a bug fix, run the reproducing test before the fix and after: it must fail first and pass after.
4. **Break it on purpose.** Undo the key line of the change, or change it, and confirm a test fails. Name the tests that caught it, then restore the change. If nothing fails, the step isn't tested yet: add the test.
5. **Check for overlap,** as `${CLAUDE_PLUGIN_ROOT}/references/overlap.md` says, against what this step touched or added.
6. **Check the test data the step adds,** including the names of the types, fields and functions its tests declare. Every name should be obviously fake, such as `"foo"` or `"test-type"`, never one taken from the project's own data or the words of its domain. Rename any that isn't.
7. **Hand the step over.** With someone there, stop after each step for their review. Without, carry on to the next.

## The handover

After each step, report under these headings, even when one finds nothing:

- **What changed:** the step, what it touches, and anything that differs from the design.
- **Checks:** what ran and the result, including what happened before and after a bug fix, and which tests caught the break.
- **Test data:** what you renamed, or that nothing needed it.
- **Overlap check:** what you found, and whether it's significant or small.

When the last step is done, hand back a summary: the steps and their commits, anything deferred, every small difference from the design, and any decision still open. Suggest running `prowl:smells` on the result.
