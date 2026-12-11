# Go style: syntax and control flow

Part of the go-style skill. The Go rule (`~/.claude/rules/go.md`) has the short form of
some of these; if the two ever differ, follow the rule.

## Modern Go syntax

- **`any` over `interface{}`.** Go 1.18+ has the alias; use it.
- **Drop the pre-Go-1.22 `i := i` / `entry := entry` loop-variable shadow.**
  Iterator variables are scoped per-iteration as of Go 1.22, but only in
  modules whose go.mod says `go 1.22` or later. Below that, the shadow is
  still needed.
- **Use integer range (Go 1.22+) for C-style counted loops.** If the bound
  is a constant or simple variable and the body only uses the index, drop
  the C-style form:
  ```go
  // Old
  for i := 0; i < 10; i++ { doThing(i) }
  // New
  for i := range 10 { doThing(i) }

  // If the index isn't used at all:
  for range 10 { doThing() }
  ```
  Do NOT rewrite loops that use a non-zero start, custom step, or a
  break condition that depends on more than the counter — keep those as
  C-style.
- **Implement `fmt.Stringer`** (`String() string`) for printable types
  rather than defining a parallel `Stringer`-shaped interface yourself.
- **Use `errors.Is` / `errors.As`** to inspect errors. Don't type-switch on
  the concrete error type if the caller could plausibly substitute a
  wrapped variant.

## Control flow — line of sight

- **Happy path is left-aligned.** Error/non-normative paths are indented or
  returned early. Use guard clauses and early returns.
- **Avoid `else` after `return`.** Once you've returned, the `else` adds
  noise:
  ```go
  // Good
  if err != nil { return err }
  doNormalThing()
  // Avoid
  if err != nil { return err } else { doNormalThing() }
  ```
- **Prefer `switch` for "one of these cases" decisions** where each case is
  non-exceptional. Use `if` when one branch is the exceptional one.
- **Drop single-arm `switch`** — if there's no `else`-equivalent, an `if`
  is clearer:
  ```go
  // Avoid
  switch {
  case bundleType == "x":
      return parseX(data)
  }
  // Good
  if bundleType == "x" {
      return parseX(data)
  }
  ```
- **Order conditions to short-circuit the expensive branch.**
  `if claimType == "glob" || claimType == ""` puts the cheap equality
  before the future glob compile.
- **Lift work shared by all branches out of the branches.**

## String emptiness

```go
// Prefer
foo == ""
foo != ""
// Avoid
len(foo) == 0
len(foo) > 0
len(foo) != 0
```

Direct comparison clearly conveys that `foo` is a string. Pick one form
and stay consistent within a file.

## Numeric types

- **Default to `int` unless you need a narrower type.** Don't sprinkle
  `int32` conversions just because one upstream value is `int32`; convert
  it to `int` and use `int` throughout.
- **Avoid `float64` for inherently whole-number config** (counts, port
  numbers, replica counts). Use `int` and avoid floating-point edge
  cases.

## Dead code

Remove these in the diff, don't carry them forward:

- Redundant validation already enforced by an upstream guard
- Unused struct fields (`type` field already covered by a discriminator)
- Vestigial local variables (`asMethod := ...` never read)
- Commented-out code or `// removed for now` markers
- `if err == nil` then non-error path inside (invert and return)

If a helper has one caller and is trivial, **inline it** rather than
maintaining the indirection.
