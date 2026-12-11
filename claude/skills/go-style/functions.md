# Go style: functions, methods and validation

Part of the go-style skill. The Go rule (`~/.claude/rules/go.md`) has the short form of
some of these; if the two ever differ, follow the rule.

## Receivers and methods

- **Pointer receivers as the default.** Use value receivers only when the
  type is genuinely a value type (small, immutable, copy-safe).
- **If a method uses nothing from its receiver, make it a free function.**
  A `(c *CookieAccessor) ParseFoo(s string) Foo` that never reads `c` is
  signal that `ParseFoo` doesn't belong on the type.
- **Constructor placement: put a `New*` next to the type it constructs.**
  Split independent setup or resolution work into a focused function and file,
  even when it is unexported. Do not turn that work into a functional option
  merely because its helper takes no configuration.

## Functions

### Functional options

For constructors with optional parameters, follow this **exact** naming and
ordering convention. The constructor is `NewFoo`; the config struct it
populates is `NewFooConfig`; the option type is `NewFooOpt`; option
constructors are `WithBar`.

The ordering here puts the primary type before its construction details.

```go
// Foo is the interesting thing in this file — defined first.
type Foo struct {
    Timeout time.Duration
    // ...
}

// Methods on Foo live next.
func (f *Foo) DoThing(ctx context.Context) error { ... }

// NewFooConfig holds the resolved options for NewFoo. Defined after Foo
// and its methods.
type NewFooConfig struct {
    Timeout           time.Duration
    ReticulateSplines bool
}

// NewFooOpt mutates a NewFooConfig.
type NewFooOpt func(*NewFooConfig)

// WithTimeout sets the foo timeout.
func WithTimeout(d time.Duration) NewFooOpt {
    return func(c *NewFooConfig) { c.Timeout = d }
}

// NewFoo constructs a Foo. Defined last so readers see the type
// definition before the constructor.
func NewFoo(opts ...NewFooOpt) *Foo {
    cfg := &NewFooConfig{Timeout: 60 * time.Second}
    for _, opt := range opts {
        opt(cfg)
    }
    return &Foo{Timeout: cfg.Timeout}
}
```

Rules to enforce (auto-fix on touched files):

- **Naming.** If the constructor is `NewFoo`:
  - config struct = `NewFooConfig` (not `FooConfig`, `fooConfig`, or
    `FooOptions`)
  - option type = `NewFooOpt` (not `FooOpt`, `FooOption`, or `Option`)
  - option constructors = `WithBar` (one per setting)
- **Non-constructor options follow the same pattern without adding `New`.**
  Options for `ListWidgets`, for example, use `ListWidgetsConfig` and
  `ListWidgetsOpt`, with `WithBar` functions for individual settings. Reserve
  the `New` prefix for options that configure a `New*` constructor.
- **Front-load the interesting type.** Order in the file:
  1. The `Foo` struct itself
  2. Its methods
  3. `NewFooConfig`
  4. `NewFooOpt`
  5. The `With*` option constructors
  6. `NewFoo` last
- **Use functional options when:**
  - A struct has optional settings with non-zero defaults
  - A function has optional behavior (retry policy, mock injection)

If you find the legacy `FooOpt` / `FooConfig` shape on a touched file,
rename to `NewFooOpt` / `NewFooConfig` and reorder definitions per the
list above as part of the same diff.

### Parameter ordering
- `context.Context` first
- Required parameters before optional
- If you find yourself with 5+ parameters and the function just copies them
  into struct fields, **export the fields and construct directly** rather
  than maintaining a long constructor signature.

### Size
- **Functions with `funlen` warnings should be split**, not `//nolint`-ed.
  Functions over ~50 statements typically have multiple responsibilities.
- **Helper functions** are unexported and serve a single purpose within a
  larger function.

## Validation

- **`Validate()` must not mutate the receiver.** Don't set defaults inside
  `Validate` — apply defaults at construction or first-use. A validator
  that mutates makes calling `Validate` mandatory for correct behavior,
  which is surprising.
- **Validators are idempotent.** Calling `Validate` twice yields the same
  result and state.
- **Reject `nil` dependencies up front.** If a constructor or method
  requires a non-nil collaborator, check and return an error.
- **`Validate` checks property format and consistency**, not the
  availability of external dependencies (database reachable, Azure
  resource exists). Those go in startup/readiness checks.
