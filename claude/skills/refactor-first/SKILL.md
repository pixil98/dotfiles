---
name: refactor-first
description: Reshapes existing code so a new feature lands as a small, local edit instead of being bolted on as a parallel path, flag, extra parameter, or copy of something that already exists. Use before adding or changing behavior in an existing codebase (a new option, command, field, case, or capability for one kind of thing), when a review finding or fix calls for more handling, or when a change starts spreading across many files, even if the user doesn't mention refactoring. This is the process in any language; for Go, go-architecture says what shape to aim for.
---

# Refactor first

A bolt-on is cheapest to catch before it's written. Find where the change should live,
reshape the existing code so the feature fits there, then add it. Judge the result by how
much code exists afterwards, not by how small the diff is. Rewriting existing code is
expected when that leaves less code overall. In Go code, use go-architecture for the target
shape; this skill is the process.

## Before writing code

Work these out by reading the code, not by guessing:

1. **What already nearly does this.** Name the existing types, functions, or paths the
   feature resembles.
2. **Where the change should live.** The one-place edit you'd make if the code were shaped
   for it.
3. **What's in the way.** Which of the signs below the straightforward version would produce.
4. **The plan.** Refactor steps with no behavior change, then the feature. Or "fits as is."

If the plan includes a refactor or crosses packages, show the user these four points in a
few lines and wait for a go-ahead. Reviewing a short plan costs them far less than
unpicking a diff built on the wrong shape. If it fits as is, say so in one line and carry on.

If what's in the way would also block the next feature, say it looks architectural and
propose the target shape instead of a local fix.

## Refactor, then the feature

- Keep tests passing through the refactor and change as few of them as possible. A test
  that needs a different assertion means behavior changed.
- Keep the refactor and the feature as separate steps, and separate commits when committing.
- Say in the change description that the refactor is deliberate, so a reviewer doesn't
  read it as scope creep.

## Signs of a bolt-on

Each of these has happened before. When the straightforward version produces one, reshape
first.

- **A new parameter most callers pass as a zero value** (`time.Time{}`, `nil`, `""`). The
  signature now serves one caller. Find a shape where only the callers that care see it.
- **A second interface, type, or code path that differs only in policy.** Make it one shape
  with the policy as data.
- **A sibling needing "as much work again"** to get a capability that one kind of thing
  already has. The first version was built too narrowly. Raise that as the problem, not as
  the price.
- **Copying a block a third time**, or reimplementing something that exists elsewhere in the
  repo. Search before writing; extract or reuse.
- **A half-adopted abstraction.** A new type or helper while old call paths keep doing it
  the old way. Finish the migration in the refactor, or don't introduce it.
- **Threading a value or error through several layers** for a temporary or impossible case.
  Use a default at the edge, or drop the branch if it can't happen and say why it can't.
- **A second fix on the same workaround**, especially around a library. Stop and check the
  library's standard way; going back to it often deletes code.
- **A review finding that adds capability** (hardening, retries, cleanup). First check
  there's a seam where it could be added later as another implementation without touching
  callers. Fix the seam if it's missing or in the wrong place, leave the extra out, and note
  the gap.

## Don't overcorrect

Reshaping is not speculating, and pushback comes in this direction too. Code without a
caller is the usual overcorrection. Reshape whatever this change needs, however many files
that is, and point out unrelated smells instead of fixing them.
