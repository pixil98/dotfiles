# Why the rules say what they say

The evidence behind SKILL.md, for weighing a trade-off or explaining a rule. Read it when a rule seems not to fit a case. It isn't needed for routine use.

## What makes a skill help at all

- **Curated beats self-generated.** SkillsBench measured agents with and without skills. Skills curated by people raised pass rates. Skills the model wrote for itself didn't help on average and sometimes hurt. That's why gotchas come from real failures and every rule has to trace to something. ([SkillsBench](https://www.skillsbench.ai/skillsbench.pdf))
- **Don't state the obvious; gotchas carry the signal.** Anthropic's Claude Code team: a skill that restates what Claude would do anyway "adds context without adding value", and "the highest-signal content in any skill is the Gotchas section", built from failures Claude actually hits. Their best skills "began as a few lines and a single gotcha". ([How we use skills](https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/))
- **Goal and constraints, not every step.** The same post warns against railroading: skills get reused, so instructions that are too specific break in new situations.
- **Scripts and on-demand hooks.** The post recommends giving Claude scripts for fixed sequences, and hooks that only activate with a skill, such as a `/careful` skill that blocks destructive commands while you're working on production.
- **Evals first, with a baseline.** Anthropic's authoring guide: build evaluations before writing much, measure Claude without the skill, then compare. ([Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices))

## When to explain and when to just say it

The sources pull in different directions. Anthropic's skill-creator says to explain the reasoning instead of writing MUST in capitals, because models apply capitalized rules too broadly. The Claude Code docs say to "state what to do rather than narrating how or why", because a loaded skill costs context on every turn. ([Skills docs](https://code.claude.com/docs/en/skills))

Both hold if a reason stays only when it changes how Claude handles a case the rule doesn't name. "Only the reporter can fix a misread report" tells Claude when asking is worth it. "A fresh look costs the user less than watching you loop" only persuades.

## Where to put gates

- **Plan and design.** In a study of 19 experienced developers supervising agents, they put most of their supervision into the plan. A tight plan meant fewer correction loops and less watching. They split work smaller than they would by hand and gave each piece a definition of done. ([The Work Behind Delegation](https://arxiv.org/html/2609.24234v1))
- **Not on every action.** In a survey of 203 developers, 61% of those who carefully review agent code still approved some kinds of actions without looking closely. What they wanted were agents that are "bounded, observable, or reversible". Prompts on everything turn into rubber stamps. ([From Delegation to Action Approval](https://arxiv.org/html/2611.10058))
- **Mechanical gates where damage is real.** Across 20,574 sessions, mostly with Claude models:
  - The most common failures were ignoring the developer's constraints (38%), mostly instruction-following failures, and misreading intent (27%).
  - Premature "done" was 23%, and wrong diagnosis 12%.
  - Irreversible damage was 0.07%, and almost all of it crossed an authorization boundary, like finalizing a release or rewriting history without confirmation.
  - So instructions alone are weakest exactly where the stakes are highest. ([How Coding Agents Fail Their Users](https://arxiv.org/html/2605.29442v1))
- **Scale the process to the change.** Birgitta Böckeler found spec-driven tools turned a small bug into 4 user stories with 16 acceptance criteria. She "would rather review code than all these markdown files". One tool's research step described existing classes correctly, and the agent then generated them again as if they were new. ([Understanding Spec-Driven Development](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html))
- **Focused reviews.** The supervising developers ran separate review passes for security, test gaps, and overengineering, because one review covering everything "tends to produce generic advice". They also turned repeated instructions into hooks: "if I catch myself repeating the same instruction… that's a missing hook."
- **Constraints over personas.** Kent Beck found personas change small behavior and constraints change architecture. His warning signs were loops and the agent disabling or deleting tests. ([Augmented Coding: Beyond the Vibes](https://newsletter.kentbeck.com/p/augmented-coding-beyond-the-vibes))

## Lessons from writing the investigate skill (now investigate-cluster)

The first draft of `investigate` looked fine. Checking it against the sources and the docs found these problems:

- **The read-only rule on clusters was only an instruction.** In auto mode a classifier, not the user, decides on unlisted commands. Fixed with a skill hook that asks, and a hook's ask goes to the user even in auto mode.
- **The most important rule sat mid-file** and in a reference file, where compaction can drop it.
- **The description said "the cause isn't established".** That could read as not applying when the report confidently names a cause, which is the case that matters most.
- **A pre-approval rule for `talosctl services *` would have approved restarts**, because `services` is an alias of `service <id> restart`.
- **The draft's own examples put flags before the subcommand** (`talosctl -n NODE logs`), so its pre-approval rules would never match them.
- **Some reasons were there to persuade the user** rather than to guide Claude.
- **The hook that approves reads had holes:**
  - `--server` would send the kubeconfig's token elsewhere.
  - `jq -n env` prints the environment.
  - `kubectl -v=9` prints whole API responses, including Secret data.
  - `--raw=` slipped past a check written for `--raw`.
- **`${CLAUDE_SKILL_DIR}` isn't available in hook commands.** The plan for the hook assumed it was until the docs were checked.
- **A review of the second draft found more:**
  - "Instructions about what to do aren't claims. Follow them." read as obeying instructions found in a ticket or a log.
  - "End with the report" would end a larger task that had called the skill, instead of handing the report back.
  - The skill said to ask when a report was unclear, with nothing for when no one is there to ask.
  - Nothing bounded its commands. `talosctl health` waits 20 minutes by default (checked in its source), and a Bash call stops after two.
  - With `KUBECONFIG=./kubeconfig`, a `cd` switches clusters.
  - `git bisect run` with a new test fails on every old commit, because the test isn't in them.
  - Two approved reads weren't safe: `helm status -o yaml` prints values and the manifest, and `talosctl health --run-e2e` runs tests (both checked in source).
- **Probing the finished hook found more** (2026-12-11):
  - `kubectl get -f k8s/ -o yaml` was approved and prints the live Secrets those manifests name, because the check looked only for the word "secret".
  - GNU tools take any unambiguous prefix of a long option, so `sort --o=FILE` wrote a file and `sort --compress-prog=sh` ran a program past a forbidden list that named only full options (both checked with coreutils 9.7).
  - `eval "kubectl delete …"` skipped the ask.
  - `--raw` was checked three different ways, and `--raw=true` slipped between them.
  - `-o go-template-file=PATH` renders a local file.

## Lessons from splitting the Go guidance

- **The same line lived in three places.** After `go.md` and go-architecture were added, refactor-first repeated several of their lines. The docs say Claude may follow either of two conflicting instructions, so each convention got one owner, and the others point to it.
- **A line I wrote from my own reading pulled against the user's words.** refactor-first said not to add an interface to make room for a future extra. The user's correction had been to make sure the interface is in the right spot. Saved notes mark which parts are the user's words and which are interpretation; only the user's words are safe to turn into a rule.
- **A rule copied from elsewhere named a tool that isn't installed** (gopls). Check that a tool exists before telling Claude to use it.
- **go.md and go-architecture disagreed on when an interface is justified, and four files restated where one lives.** At the user's request, interfaces got one file, go-style's `interfaces.md`, and the rest link to it. Its rules come from the interface wording in the user's earlier CLAUDE.md (no interface "until there are multiple implementations or a clear need for one (e.g. testing, decoupling)") and from the user's own refactors in a project written with Claude: interfaces moved to the packages that consume them, and a package that existed only to hold shared interfaces was deleted.
- **In a codebase written with Claude, the direction of the user's rewrites is the evidence, not the code as it stands.** Code nobody has revisited may be Claude's choice, and isn't evidence either way. Ask before treating it as a convention.
- **go.md's "prefer one package with several files" line went.** The same project kept one package per responsibility throughout, as go-architecture's layout says. The small package it removed only held interfaces, which `interfaces.md` covers.
- **Trial reviews of two past commits found the bugs the user later fixed, but both missed existing structure the change built on:** a package that held shared interfaces to dodge an import, and an older interface in the wrong package next to a new one. A line telling go-architecture to report the shape a change works around or repeats was tried and cut: in three retests with the skill loaded, no review caught either one. The reviewers had read `interfaces.md`, which covers both cases, and still didn't apply its "Where" rules to code next to the diff. A general instruction didn't change that, so a fix needs something more concrete.
- **One review subagent cost about 8% of the user's 5-hour usage window**, measured over three parallel runs. Plan test runs from that figure, and check usage between rounds.
- **Guidance adapted from elsewhere can carry conventions the user doesn't share.** The user prefers `Id`, since ID is an abbreviation rather than an acronym, but decided on `ID` for Go: Go's Code Review Comments names `ID` explicitly ("also applies to 'ID' when it is short for 'identifier'"), and its linters enforce it. Don't reopen this. A convention a project states still beats the Go files.
