# Claude Code facts

Checked against the docs on 2026-12-10 unless marked otherwise. Claude Code changes quickly, so recheck the linked page before relying on one of these for something that matters, and update the date when you do.

## Skills

Source: https://code.claude.com/docs/en/skills

- Until a skill is invoked, only its name and description are loaded. Once invoked, the body stays in context across turns and isn't re-read from the file.
- The description plus `when_to_use` is cut off at 1,536 characters. Keep SKILL.md under 500 lines.
- After compaction, Claude Code may keep only the start of an invoked skill. Invoking it again restores it.
- Frontmatter fields are matched exactly, and unknown fields are ignored without an error. A field that doesn't parse leaves the skill loaded with no fields set.
- There's no `skills` field for skills (subagents have one). A skill uses another by telling Claude to invoke it with the Skill tool, so the target must be model-invocable.
- `allowed-tools` pre-approves tools while the skill is active. It doesn't restrict anything. `disallowed-tools` removes tools until the user's next message.
- `disable-model-invocation: true` means only the user can invoke it, and keeps its description out of Claude's context. Claude can still read the skill's files by path, so a user-only skill can hold reference files that a rule points to.
- `context: fork` runs the skill in a subagent, in the background by default.
- `${CLAUDE_SKILL_DIR}` and `${CLAUDE_PROJECT_DIR}` are substituted in the skill body and in `allowed-tools` Bash rules only, not in hook commands.
- If no `$ARGUMENTS` placeholder or similar receives the arguments, they're appended as `ARGUMENTS: <value>`.
- `paths` takes glob patterns for the files that activate the skill, relative to the primary working directory.
- A skill or command of yours named `ship`, `ship-local`, or `steward` doesn't load where the bundled `/ship` is available. `~/.claude/skills/synced/` belongs to claude.ai sync.

## Rules

Source: https://code.claude.com/docs/en/memory

- Rules are markdown files in `~/.claude/rules/` (every project) and `.claude/rules/` (one project). Without `paths`, a rule loads at launch like CLAUDE.md.
- With `paths`, a rule loads when Claude reads or edits a matching file. Running `go test` or a grep doesn't trigger it.
- Observed 2026-12-11, not in the docs: in a subagent, a plain `cat file.go` in Bash loaded a `paths` rule, while `cd DIR && cat file.go | sed -n …` didn't appear to. Reviews that read code through `git show` and Bash got the rule late, after most of the reading. A skill that needs a rule's content shouldn't count on it being loaded; give the rule's path.
- `paths` is the only field a rule reads; others are ignored without an error. YAML that doesn't parse makes the rule load as if it had no `paths`, and `claude --debug` shows the error.
- User-level patterns are relative to the primary working directory. `**/*.go` matches at any depth, and brace expansion such as `*.{ts,tsx}` works.
- `/context all` lists loaded rules under Memory files.
- Symlinked rules load, except in Cowork desktop sessions, which skip links that point outside the working directory.
- User rules load before project rules, but neither overrides the other. When instructions conflict, in rules or CLAUDE.md files, Claude may follow either one. The docs don't say how a `paths` rule and a conflicting unscoped one resolve.

## Hooks

Source: https://code.claude.com/docs/en/hooks

- Hooks in skill frontmatter register when the skill is first invoked, by the user or by Claude, and stay until exit, `/clear`, or `/resume`. `once: true` removes one after its first successful run.
- A PreToolUse hook gets JSON on stdin. For Bash, `tool_input.command` is the whole command line, compound parts included.
- It answers with `hookSpecificOutput.permissionDecision`: `allow`, `deny`, `ask`, or `defer`. Your own deny and ask rules still apply after a hook's `allow`.
- `allow` skips the permission prompt, except for actions no mode auto-approves. Inferred, not tested: that also skips the prompts Claude Code's own checks would raise, such as for a redirect target.
- In auto mode, a hook's `ask` goes to the user rather than the classifier, except for calls Claude Code's own checks also flag, such as writes to protected paths.
- Exit code 2 is a blocking error, and a PreToolUse call stays blocked even if the output says `allow`. `python3 missing.py` exits 2 (checked locally), so a hook that runs a script by path should check the file exists first.
- A handler's `if` field takes a permission-rule pattern and skips spawning the hook when the command doesn't match.
- If managed settings list `hooks` in `strictPluginOnlyCustomization`, a personal skill's frontmatter hooks don't run, and the skill also loses its `allowed-tools` pre-approval. `/status` shows whether managed settings apply.

## Permissions

Source: https://code.claude.com/docs/en/permissions

- Deny beats ask, and ask beats allow. An allow rule can't carve an exception out of a deny, and a matching ask rule prompts even when a narrower allow also matches.
- A Bash rule matches the command text from the start. Everything before the first `*` has to match as written, so `Bash(kubectl get *)` doesn't match `kubectl -n a get pods`. `Bash(x *)` also matches bare `x`.
- Compound commands are split and each part is checked. Known wrappers are stripped. Rules match the text Claude writes, not the program run, so they aren't a security boundary: `Bash(rm *)` doesn't stop `/bin/rm`.
- Built-in read-only commands (`ls`, `cat`, `grep`, `find`, read-only `git`, and others) run without a prompt in every mode, apart from a few cases such as paths outside the working directories. Don't add allow rules for them.
- The Read tool prompts the first time it reads outside the working directories, unless an allow rule or `additionalDirectories` covers the path. Skill and rule files under `~/.claude` are outside, so the baseline allows `Read(~/.claude/skills/**)` and `Read(~/.claude/rules/**)`.
- Path rules: `//` is an absolute path, `~/` is home, `/` is relative to the settings file's location, and `./` or a bare path is relative to the working directory. A bare pattern like `Read(.env)` matches at any depth.

## Settings and CLAUDE.md

Sources: https://code.claude.com/docs/en/settings, https://code.claude.com/docs/en/memory

- Claude Code rewrites `~/.claude/settings.json` itself, for `/model`, `/config`, theme, and plugins, and can replace a symlink with a plain file when it does. That's why `install.sh` merges `claude/settings.base.json` into it instead of linking.
- CLAUDE.md can import files with `@path`. Block-level HTML comments are stripped before Claude sees them, so they can hold notes for people. Keep it under about 200 lines.
- Edit and Write won't write through a symlink. Edit the repo file instead.

## Bash tool

From the tool's own description, 2026-12-10, not the docs.

- A command is stopped after 2 minutes by default, 10 at most. `run_in_background` runs it detached and reports when it exits.
- A `cd` carries over to the next call in the main session, so it changes what relative paths, such as a relative `KUBECONFIG`, point at.
