---
paths:
  - "**/*.go"
  - "**/go.mod"
---

# Go

Write Go the way the standard library does, not the way Java, Python or
TypeScript would.

Before adding a package or an interface, or changing how components are
built, wired, started or stopped, use the go-architecture skill. Use it too
when reviewing a change that does any of those.

For more detail, read each go-style file in `~/.claude/skills/go-style/`
that matches the part you're working on, when you get to it. Skip the rest.

When writing or reviewing:
- errors being created, wrapped, logged or returned: `errors.md`
- declaring, placing or accepting an interface, or a type assertion:
  `interfaces.md`
- a ctx, goroutines, or locks: `concurrency.md`
- tests: `tests.md`

When writing only, since in a review these mostly produce style nits
(unless the review is for style):
- doc comments: `docs.md`
- naming something, or deciding what to export: `naming.md`
- a constructor with options, a method set, or a `Validate` method:
  `functions.md`
- a new file, package or command: `layout.md`

## Types
- Getters are `Owner()`, not `GetOwner()`. Setters are `SetOwner()`.
- Make the zero value useful where you can, so `var x T` works without a
  constructor.
- No `init()` and no package-level mutable state. Pass dependencies in.

## Packages and names
- Package names are one short lowercase word for what's inside, never
  `util`, `common`, `helpers` or `models`. Don't repeat the package in its
  names: `billing.Client`, not `billing.BillingClient`.
- Initialisms keep one case: `userID`, `HTTPClient`, `parseURL`.
- A set of named constants gets its own type: `type Mode string` with
  `const ModeFast Mode = "fast"`.

## Errors
- Handle errors and edge cases first and return, so the main path stays at
  the left edge. No `else` after a `return`.
- Return errors, don't panic. `panic` is for `Must*` helpers, setup in
  `main`, and broken invariants.
- Wrap with lowercase context and `%w`, without "failed to" or "error":
  `fmt.Errorf("reading config %q: %w", path, err)`.
- Inspect with `errors.Is` and `errors.As`, never by comparing strings.
- Handle an error once: log it or return it, not both.
- Don't write branches for errors that can't happen. If a call can't fail
  for the values it's given, discard the error with `_` and a comment saying
  why, and don't add an error return to a helper just for it.

## Context and goroutines
- `ctx context.Context` is the first parameter and is never stored in a
  struct. Don't call `context.Background()` where a ctx is in scope.
- The caller decides concurrency. Don't start a goroutine inside a function
  unless something waits for it and it has a way to stop.

## Version
- Use what the `go` line in go.mod allows, and nothing newer: `any`;
  `min`, `max`, `slices`, `maps` (1.21); `for i := range n`, no `i := i`
  (1.22); `t.Context()`, `b.Loop()` (1.24); `wg.Go` (1.25);
  `errors.AsType`, `new(expr)` (1.26).
- `go fix -diff ./...` lists the rewrites that version allows. Apply them
  only to code you're changing unless asked.

## The project's choices win
- A convention the project states, in its lint config, CLAUDE.md or docs,
  beats this file and the go-style files.
- Use `log/slog`, unless the project already has a logger. Then use that
  one, the way the project's code already uses it.
- Follow the assertion style and mocks the tests already use. Don't add a
  library for something the standard library or the project already does.
- To see how a library actually behaves, read its source at the version in
  go.mod: `go list -m -f '{{.Dir}}' <module>`.

## Tests
- Table-driven with `map[string]struct{...}`, and case names that are
  sentences.
- For a flaky test, run `go test -race -count=50 -run '^TestName$'` on its
  package before and after the fix.

## Checking
- Use the repo's own targets (`make tidy`, `make lint`, `make build`,
  `make test`) when it has them. Otherwise run what CI runs
  (`.github/workflows/`), skipping tools that aren't installed and saying
  which. With neither: `gofmt -w` on the files you changed, then
  `go vet ./...`, `go build ./...` and `go test ./...`.
