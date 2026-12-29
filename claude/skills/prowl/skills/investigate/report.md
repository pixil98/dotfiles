# The account

Keep it short. Point at evidence instead of pasting it: `file:line`, or the command plus the lines of output that matter.

Mark claims as the Marks section of [findings.md](${CLAUDE_PLUGIN_ROOT}/references/findings.md) says, so yours and the hunts' mean the same. Add ✓ where you checked a hunt's claim yourself.

1. **Symptom.** Expected versus actual, and whether it was reproduced.
2. **Claims checked.** Each claim from the report that mattered, and whether it held, partly held, or didn't.
3. **Findings.** The root cause, or each contributing cause, as an `issue (blocking)` bug in the shape findings.md gives. Its Cause runs from the underlying cause to the symptom, and its Reach covers the same mechanism elsewhere. Give no suggested fix.
4. **Ruled out.** Hypotheses that failed, and what showed it.
5. **Other findings.** Real problems found along the way that don't explain this symptom, in the same shape, kept brief. Their decorations follow findings.md's rules, so most are non-blocking for this problem, however serious they are on their own. Number them on from section 3.
6. **Open questions** that don't belong to one finding.
7. **Tests.** The reproducing test, as a diff, and any other experiment the account relies on.
