# Designs

A design says what a change will be, before any code is written, in a shape `prowl:build` can carry out. `prowl:design` writes one. A step from `smells`' plan or a design the user wrote works too, if it holds the same parts. Like findings, a design is markdown with fixed labels.

## The shape

```
# Design: <what it changes, in one line>

- Answers: <findings by number, and the report they're in, by path>, or
  <the request, quoted>.
- Done when: <what's true afterwards, in a line or two>. For a bug, the
  symptom can't happen through the same mechanism anywhere.

## Where it goes
- Nearly does this: <existing types, functions or paths the change resembles,
  in the project or in a library it already uses>.
- Lives in: <the one-place edit, if the code were shaped for it: package,
  file, and where in the file>.
- In the way: <the signs from bolt-ons.md the straightforward version would
  produce>, or "nothing: it fits as is".

## Steps
1. <What changes.> Kind: <refactor | change>.
   Shown by: <how this step will be shown to work>.
2. ...

## Reach
- <each place from the findings' Reach>: <fixed in step N | deferred, and why>.

## Not doing
- <findings or parts left out, and why>.

## Open decisions
- <each decision raised, as decisions.md says, and not yet made>.
```

## The rules for steps

- **Refactors come first,** each changing no behavior. Its Shown by is that the existing tests pass, with as few of them changed as possible.
- **Each step is one reviewable commit.**
- **Every step says how it will be shown to work.** For a bug fix, that's the reproducing test from the finding's Rests on, failing before the step and passing after.
- **Every place in the findings' Reach** is either fixed by a step or deferred with a reason.

Leave out a section that doesn't apply, rather than writing "none".
