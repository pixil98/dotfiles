# Findings

A finding is one problem in the code, written the same way whoever found it, so it can be merged, checked, and handed to `prowl:design`. `smells`' reviewers and `investigate`'s hunts write findings, and both coordinators build their reports from them. They're markdown with fixed labels, so any field is easy to find.

## Marks

Mark every claim in a finding with how it's known:
- **reproduced:** a test or command that was run shows it
- **read:** seen in the code, config or docs
- **inferred:** concluded, not shown. Say what would confirm it.

A coordinator adds ✓ to a claim it checked itself. A claim without ✓ is what a worker reported.

## The shape

```
### F<n>. <label> (<decoration>): <the problem, in one line>
- Kind: <bug | smell>, plus "older" when it predates the change under review.
- Where: <file:line, every site>.
- Cause: <how it happens, one link per line, down to the underlying cause>.
- Cost: <what goes wrong or gets harder, for whom, and how often that matters>.
- Reach: <other places with the same mechanism, each affected, not affected or not checked>.
- Suggested fix: <the existing helper, the simpler form, the reshape, or where the code should live>.
- Size: <S | M | L>.
- Open: <what's unverified, and what would settle it>.
- Rests on: <the test or experiment it relies on, as a diff or file, by path>.
- Found by: <who reported it, such as [sniff F2, simplify:reuse F3]>.
```

## Which fields

| Field | When |
|---|---|
| Label and decoration | always, in the title line |
| Kind, Where, Cost | always |
| Cause | always for a bug. For a smell, when how it got this way matters to the fix. |
| Reach | when the same mechanism could be in more than one place |
| Suggested fix and Size | from `smells`' workers. `investigate` and its hunts never suggest a fix: `design` decides. |
| Open | when anything in it is inferred or unchecked |
| Rests on | when an experiment shows it |
| Found by | added by the coordinator when it merges findings |

Leave out a field that doesn't apply, rather than writing "none".

## Labels and decorations

A finding's title starts with one label and one decoration, as a comment does in [Conventional Comments](https://conventionalcomments.org/): `<label> (<decoration>): <subject>`. These are the only ones prowl uses, so every finding reads the same way.

| Label | Means | Use it for |
|---|---|---|
| `issue` | a specific problem with the code under review | a bug, or a smell that's a real problem |
| `suggestion` | an improvement to the code | a smell where the code works, but a better shape is clear |
| `todo` | a small change that has to be made | a stale doc line, a missing test, a typo |
| `chore` | a mechanical task the project's process or tools call for | moving to the newer way of doing something, such as a newer standard-library API or what a `go fix` modernizer suggests |
| `nitpick` | a trivial request, a matter of preference | style a reader could reasonably disagree with |
| `question` | a possible concern you're not sure matters | anything whose answer depends on what the user wants, or that you couldn't settle |

The site's optional labels fold into these: typo into `todo`, polish into `suggestion`, and quibble into `nitpick`. Praise, thought and note aren't findings.

| Decoration | Means |
|---|---|
| `blocking` | the change shouldn't be accepted until this is resolved |
| `if-minor` | resolve it in this change if the fix turns out to be small |
| `non-blocking` | it shouldn't hold up the change |

### When a finding is blocking

A worker proposes the decoration, and the coordinator confirms it when it checks the finding. For a whole branch or tree, read "the change" as all the code under review.

- **blocking:** a bug in what the change adds or alters, an investigation's root cause, or a smell the change introduces where the better shape is clear. That smell works today, but the next change would build on it.
- **if-minor:** something in the change whose fix is small and doesn't widen the change.
- **non-blocking:** anything marked older, every nitpick, and an improvement to code the change didn't make worse.
- **A question's decoration** says whether it would block if the concern turns out to be real. The coordinator turns every question into a decision, raised as [decisions.md](decisions.md) says.

### Order

Most important first: blocking, then if-minor, then non-blocking. Within each, bugs come before smells, then the higher Cost, then the smaller Size.

## Kinds

- **bug:** the code behaves wrongly, or a doc says something false about it.
- **smell:** it works, but it's harder to change than it needs to be.
- **older:** for new code or an MR, it was there before the change. It's reported, but it isn't the change's fault.

## Numbers

A worker numbers its own findings F1, F2 and so on, in the order above. A coordinator renumbers them in its own report, keeping the workers' numbers in Found by. The report's numbers are the ones `design` and a plan refer to.
