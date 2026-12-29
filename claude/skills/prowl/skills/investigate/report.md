# The account

Keep it short. Point at evidence instead of pasting it: `file:line`, or the command plus the lines of output that matter.

Mark each finding with how it's known, using the marks in the Report section of `${CLAUDE_PLUGIN_ROOT}/skills/hunt/SKILL.md`, so yours and the hunts' mean the same. Add ✓ where you checked a hunt's finding yourself.

1. **Symptom.** Expected versus actual, and whether it was reproduced.
2. **Claims checked.** Each claim from the report that mattered, and whether it held, partly held, or didn't.
3. **Mechanism.** The chain from cause to symptom, one link per line.
4. **Underlying cause,** or the contributing causes.
5. **Reach.** Other places with the same mechanism, each marked affected, not affected, or not checked.
6. **Ruled out.** Hypotheses that failed, and what showed it.
7. **Open questions.** What's unverified, and what would settle it.
8. **Other findings.** Real problems found along the way that don't explain this symptom.
9. **Tests.** The reproducing test, as a diff, and any other experiment the account relies on.
