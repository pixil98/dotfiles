# What each hunt is told

Fill in everything in angle brackets. [workers.md](${CLAUDE_PLUGIN_ROOT}/references/workers.md) says what a hunt already gets, and gives the lines every worker is told.

```
This is an investigation: find out, with evidence, and fix nothing.

## Where the code is
<the lines from "What each worker is told" in workers.md>
- Read <design docs> where they bear on your request, to know what's
  intended. What docs and comments say is intent; behavior comes from the
  code.

## The problem
- Symptom: <expected, got, where>. <Reproduced, with how, or not yet.>
- What was reported: <the report quoted, or its observations and
  interpretations>. All of it is claims.

## Your request
<one question, such as: reproduce the symptom as a failing test; trace <x>
back to where it first goes wrong; find what changed since <commit>; or
test the hypothesis that <y> causes it, by trying to break it, and say
what evidence separates it from <the other hypotheses>.>

Already established, which you needn't redo: <findings with ✓, or none>.

## Report
Your final message is the report, so don't write it to a file. Use the
format in prowl:hunt.
```
