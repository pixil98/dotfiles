---
name: go-style
description: >
    Use when the user asks to apply or enforce their Go style — naming, doc
    comments, error formatting, table-test layout, line-of-sight control flow,
    and other small mechanical cleanups that come up again and again in code
    review. Apply confident fixes directly; commit at the end.
disable-model-invocation: true
allowed-tools: Bash(make build) Bash(make test) Bash(make tidy) Bash(make lint) Bash(git add:*) Bash(git commit:*) Bash(git diff:*) Bash(git status:*)
---

# Go Style Code Skill

This skill **applies** a Go style mechanically so developers and reviewers
can focus on code function and correctness rather than on the same style nits
repeatedly. Think of it as an opinionated extension of `gofumpt`/`golangci-lint`
that makes the changes itself. It focuses on style, but some recommended changes can alter observable
behavior and therefore require normal build and test validation.

Canonical references: [Effective Go](https://golang.org/doc/effective_go.html), [Practical Go](https://dave.cheney.net/practical-go/presentations/qcon-china.html), [Go Proverbs](https://go-proverbs.github.io/).

## Workflow

This skill runs unattended (for example from another tool) as well as
interactively. Never stop to ask the user a question:

- If a rule is uncertain, leave the `// TODO(go-style):` marker described
  below, or skip it. Do not ask.
- If a `make` target is missing or fails for reasons unrelated to your edits,
  note it in the commit body (or final summary) and continue.
- The commands this skill needs are `make tidy`, `make lint`,
  `make build`, `make test`, `git diff`, `git status`, `git add`, and
  `git commit`.
- **Committing may be owned by the caller.** If the invoking harness or
  instructions say it handles commits, skip the commit steps below and leave
  the changes in the working tree, keeping the same separation (formatter,
  linter, LLM-selected) where the caller allows.

When invoked:

1. **Identify the in-scope files.** Use `git diff --name-only` to find files
   the user has changed. Only touch those plus their adjacent `_test.go`,
   `doc.go`, and same-package siblings. Do not rewrite unchanged files; this
   skill shouldn't churn legacy code.
2. **Run the formatter first.** `make tidy` (usually `gofumpt` and
   `goimports`). Do NOT replicate what these tools already do. Commit any
   formatter changes before continuing so this deterministic output can be
   reviewed separately.
3. **Run the linters.** `make lint` surfaces issues
   golangci-lint already catches (unused vars, `errcheck`, `revive`, etc.).
   Resolve them rather than `//nolint`-ing them, then commit those fixes
   separately from changes selected using LLM judgment.
4. **Apply the style rules directly.** Read the [topic files](#topic-files)
   that apply to the files in scope. For each rule that is mechanical and
   unambiguous, edit the code in place. See
   [Confident vs uncertain](#confident-vs-uncertain) below for which is
   which.
5. **Leave inline `// TODO(go-style):` comments** for cases you are not
   confident enough to auto-apply (e.g. judgment calls about naming,
   architecture-shaped suggestions). Keep the comment short and quote the
   relevant rule.
6. **Validate the result.** Run `make tidy`, `make build`, and `make test`,
   then run `make lint` to catch any remaining lint issues.
7. **Commit the LLM-selected changes.** Use `Apply Go style` as the subject and
   include a body that summarizes each change and why it was appropriate:
   ```bash
   git add -- <files-you-touched>
   git commit -F - <<EOF
   Apply Go style

   <what changed and why>
   EOF
   ```
   Stage only the files this skill modified. Do not bundle in unrelated
   working-tree changes.

The rules are grouped by category in the topic files listed at the end. Each
rule is a one-liner; the most common ones include a short before/after.

## Confident vs uncertain

**Apply directly (confident, mechanical):**

- Adding missing godoc comments on new exported symbols added in the diff
- Adding a missing package-level `// Package <name>` doc comment when no file
  in the package contains one
- `interface{}` → `any`
- `[]struct{ name string; ... }` table tests → `map[string]struct{...}`
- `len(s) == 0` / `len(s) > 0` → `s == ""` / `s != ""`
- `'%s'` (manually quoted) → `%q` in error and log format strings
- `fmt.Errorf("...", err)` with no `%w` → add `%w` for wrapping
- `fmt.Errorf("literal")` with no args → `errors.New("literal")`
- `errors.Wrap(err, "...")` (pkg/errors) → `fmt.Errorf("...: %w", err)`
- Uppercase first letter in error context messages → lowercase
- `else` block immediately after a `return`/`break`/`continue` → unwrap
- Single-arm `switch` → `if`
- Pre-Go-1.22 `i := i` / `entry := entry` loop-var shadow → remove, only
  when go.mod's `go` line is 1.22 or later
- C-style integer for-loops with constant bounds → `for i := range N`, only
  when go.mod's `go` line is 1.22 or later
- Acronym casing fixes on local or unexported symbols when all callers are in
  scope: `Http`/`Url`/`Id`/`Json` → `HTTP`/`URL`/`ID`/`JSON`
- Stale godoc that contradicts the current signature or behavior → update it
  to match, or delete it if the documented symbol was removed
- Commented-out code, `// removed for now` markers → delete
- Dead local variables and redundant nil-checks already guarded upstream →
  delete
- `context.Context` accepted as second+ parameter → move to first
- Reordering: `Foo`-struct definitions before `FooConfig`/`FooOpt` in the
  same file (see Functional options in [functions.md](functions.md))

**Cite instead (uncertain, judgment-required):**

- Subjective renames: "this name feels misleading" without an obvious
  better name — leave `// TODO(go-style): consider renaming; this no
  longer parses anything`
- Whether a symbol should be unexported (the diff alone may not show all
  callers) — leave `// TODO(go-style): unexport if no external callers`
- Renames whose full caller set is not visible in scope, including exported
  symbols — leave a TODO describing the proposed name instead of risking an
  incomplete rename
- Architecture-shaped suggestions ("move this helper to another
  package", "extract source-override into its own function")
- Test assertions that don't match their test name — flag, don't rewrite
  test logic
- Whether to use a pointer or value receiver when both compile
- Concurrency contract additions (mutex placement, "serialize calls to
  Next") — flag with a TODO, don't restructure synchronization
- Function-too-long / `funlen` warnings — flag, do not auto-split
- Anything that requires guessing the author's intent

When in doubt, leave a TODO. A leftover comment is cheaper than an
incorrect edit.

## Topic files

The rules are in these files. Read the ones that apply to the files in scope.

- [docs.md](docs.md): package and symbol doc comments, inline comments
- [naming.md](naming.md): packages, files, constants, variables, receivers, fields, functions, what to export
- [errors.md](errors.md): constructing, wrapping and handling errors; logging
- [functions.md](functions.md): receivers, functional options, parameter order, size, `Validate`
- [concurrency.md](concurrency.md): `context.Context`, locks, atomics, goroutines
- [tests.md](tests.md): table-driven tests, test names, other test idioms
- [syntax.md](syntax.md): modern syntax, line of sight, string emptiness, numeric types, dead code
- [layout.md](layout.md): imports, file and directory layout, line length
