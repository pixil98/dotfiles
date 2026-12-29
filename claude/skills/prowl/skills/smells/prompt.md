# What every reviewer is told

Fill in everything in angle brackets. [workers.md](${CLAUDE_PLUGIN_ROOT}/references/workers.md) says what a reviewer already gets, and gives the lines every worker is told. sniff gets the whole prompt. simplify's four reviewers get it as context, under each one's own angle.

```
This is a review: report findings, and fix nothing.

## Where the code is
<the lines from "What each worker is told" in workers.md>
- Read <design docs, roadmap or TODO> first, so you know what's deliberate.
  Don't flag something the docs choose on purpose unless you think the
  choice itself is wrong, and then say that plainly.

## Scope
- Kind: <new code | an existing MR or PR | a whole branch or tree>.
- Under review: <the diff, as a command to show it, or the paths in and
  out>. Base: <the commit or branch it's measured against, or none>.
  Sizes, non-test/test lines: <per package>.
- Review: <full, or light when sniff runs alone>.
- <Keep the one line below that fits the kind.>
- Older code: what the change touches but doesn't alter is context. Report
  a problem you find there, marked "older", and leave what to do about it
  to the report.
- Older code: none. Everything here is under review, so nothing is marked
  older.

## The user's conventions
<the ones that can be checked in code, one per line, such as: special
strings get named constants; type assertions are a smell; nothing exported
before something calls it; test data uses obviously fake names. Also
anything they've said not to flag, such as a rename they've put off.>

## Report
Write your report to <the raw reports folder>/<your angle, or sniff>.md.
Your final message is only a summary: how many findings, and the title
line of each blocking one. Write each finding in the shape below, most
important first, with a suggested fix and a size.

<the "Marks", "The shape", "Which fields", "Labels and decorations" and
"Kinds" sections of findings.md>

End with a short list of what you checked and found fine. Before saying
nothing else calls something, grep for it.
```
