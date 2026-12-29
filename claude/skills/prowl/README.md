# prowl

A Claude Code plugin of skills that carry code changes through checking and review. Its skills are invoked as `/prowl:<skill>`.

It's self-contained. It copies what it needs instead of calling personal skills, so it works anywhere it's installed. It does use Claude Code's bundled simplify skill.

## Skills

| Skill | What it does | Calls |
|---|---|---|
| `smells` | Reviews a change, branch, PR or codebase for code smells, and hands back a checked report and a plan | simplify, run in the main session with its four subagents, and `sniff` in one subagent |
| `sniff` | prowl's own smell check: bolt-ons, overlap, Go placement, and how code is split into files. It changes nothing outside its snapshot. | nothing |
| `investigate` | Works out the root cause or causes behind something it's told, treating all of it as claims, and hands back an account backed by evidence | `hunt`, one subagent per request |
| `hunt` | Answers one investigation request: reproduce, trace, what changed, or test one hypothesis. It changes nothing outside its snapshot. | nothing |

`references/workers.md` is shared: how `smells` and `investigate` set up, launch and clean up after their workers, each with its own throwaway copy of the code, and the lines every worker is told, which `sniff` and `hunt` follow.

`references/bolt-ons.md`, `overlap.md`, `files.md` and `go-placement.md` are the catalogs of what good code looks like, which `sniff` reviews against.

`references/findings.md` is shared too: the one shape every worker and both coordinators write a finding in, and the marks that say how each claim is known.

Planned: `deliver`, which routes a request through investigation, design, steps and review.

## Copies

Each copy can drift from its source. When the source changes, or prowl's copy does, diff the two and bring them back in line on purpose.

| prowl file | Copied from | On |
|---|---|---|
| `references/bolt-ons.md` and `overlap.md` | refactor-first: "Signs of a bolt-on", "Before handing it over" and "Don't overcorrect" | 2026-12-28 |
| `references/go-placement.md` and `files.md` | go-architecture's principles and code smells, plus go-style's `interfaces.md`, with two smells added. "Files within a package" draws on go-style's `naming.md` (files) and `functions.md` (declaration order), and on Google's Go style guide ("Package size"). | 2026-12-28 |
| `skills/smells/prompt.md` and `report.md` | the prompts and report from a whole-branch review run on 2026-12-26 | 2026-12-28 |
| `skills/investigate/` and `skills/hunt/` | an investigate skill: everything is a claim, sorting a report, what to establish, when to stop, the gotchas, and the report. Its parts for running clusters were left out. | 2026-12-29 |

## Trying it and installing it

- **For one session:** `claude --plugin-dir ~/src/dotfiles/claude/skills/prowl`.
- **Every session:** `install.sh` links each folder in `claude/skills/` into `~/.claude/skills/`. Claude Code loads a plugin folder found there as `prowl@skills-dir`.
- Check a change with `claude plugin validate claude/skills/prowl`.
