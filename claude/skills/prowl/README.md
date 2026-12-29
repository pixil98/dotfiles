# prowl

A Claude Code plugin of skills that carry code changes through checking and review. Its skills are invoked as `/prowl:<skill>`.

It's self-contained. It copies what it needs instead of calling personal skills, so it works anywhere it's installed. It does use two of Claude Code's bundled skills: simplify, which `smells` runs, and code-review, which `deliver` runs to look for bugs.

## Skills

| Skill | What it does | Calls |
|---|---|---|
| `smells` | Reviews a change, branch, PR or codebase for code smells, and hands back a checked report and a plan | simplify, run in the main session with its four subagents, and `sniff` in one subagent. A light review runs `sniff` alone. |
| `sniff` | prowl's own smell check: bolt-ons, overlap, architecture (the Go smells, for Go), and how code is split into files. It changes nothing outside its snapshot. | nothing |
| `investigate` | Works out the root cause or causes behind something it's told, treating all of it as claims, and hands back an account backed by evidence | `hunt`, one subagent per request, unless one test or trace settles it |
| `hunt` | Answers one investigation request: reproduce, trace, what changed, or test one hypothesis. It changes nothing outside its snapshot. | nothing |
| `design` | Designs a change from findings or a request, before any code: where it lives, what's in the way, and the steps, each with how it will be shown to work | nothing |
| `build` | Carries out a design a step at a time, proving each step and checking it for overlap and test data before handing it over | nothing |
| `deliver` | Carries a bug report or feature request through investigate, design, build, and a review for bugs and smells, weighs each finding, and loops until no blocking finding it accepts is left. Later rounds review only what changed, and small fixes get a light review. It keeps the branch's history in logical chunks. | `investigate`, `design`, `build`, then code-review and `smells`, in turn |

The `prowler` agent (`agents/prowler.md`) runs `deliver` unattended, with the stages' skills preloaded. Launch it as the `prowl:prowler` subagent type with the request. It hands back a branch and a report.

The skills can be chained in different ways: `investigate` or `smells` produce findings, `design` turns findings into a design, and `build` carries out a design. `references/findings.md` and `references/design.md` are the shapes passed between them, so a design you write yourself works with `build` too.

`references/workers.md` is shared: how `smells` and `investigate` set up, launch and clean up after their workers, each with its own throwaway copy of the code, and the lines every worker is told, which `sniff` and `hunt` follow.

`references/bolt-ons.md`, `overlap.md`, `files.md` and `go-smells.md` are the catalogs of what good code looks like. `sniff` reviews against them, `design` plans against them, and `build` checks each step for overlap.

`references/decisions.md` says how every stage raises a decision rather than making it, and who decides: the user when they're there, or else the skill that called it, such as `deliver`.

`references/findings.md` is shared too: the one shape every worker and both coordinators write a finding in, and the marks that say how each claim is known.

## Copies

Each copy can drift from its source. When the source changes, or prowl's copy does, diff the two and bring them back in line on purpose.

| prowl file | Copied from | On |
|---|---|---|
| `references/bolt-ons.md` and `overlap.md` | refactor-first: "Signs of a bolt-on", "Before handing it over" and "Don't overcorrect", plus a line added 2026-12-29 on keeping code for a need nothing asks for | 2026-12-28 |
| `references/go-smells.md` and `files.md` (named go-placement.md until 2026-12-29, when the smells and principles first left out were added) | go-architecture's principles and code smells, plus go-style's `interfaces.md`, with two smells added. "Files within a package" draws on go-style's `naming.md` (files) and `functions.md` (declaration order), and on Google's Go style guide ("Package size"). | 2026-12-28 |
| `references/findings.md`, labels and decorations | [Conventional Comments](https://conventionalcomments.org/) (CC BY 3.0), trimmed to the labels that fit a finding, with when a finding is blocking added | 2026-12-29 |
| `skills/smells/prompt.md` and `report.md` | the prompts and report from a whole-branch review run on 2026-12-26 | 2026-12-28 |
| `skills/design/` and `references/design.md` | refactor-first: "Before writing code", the gate, and "Refactor, then the feature" | 2026-12-29 |
| `skills/build/` | refactor-first: "Refactor, then the feature" and the test-data check from "Before handing it over". Breaking a change on purpose and the handover headings come from reviewed step-by-step work. | 2026-12-29 |
| `skills/investigate/` and `skills/hunt/` | an investigate skill: everything is a claim, sorting a report, what to establish, when to stop, the gotchas, and the report. Its parts for running clusters were left out. | 2026-12-29 |

## Trying it and installing it

- **For one session:** `claude --plugin-dir ~/src/dotfiles/claude/skills/prowl`.
- **Every session:** `install.sh` links each folder in `claude/skills/` into `~/.claude/skills/`. Claude Code loads a plugin folder found there as `prowl@skills-dir`.
- Check a change with `claude plugin validate claude/skills/prowl`.
