# Go smells

The shape good Go code takes, then the smells that depart from it: where code lives, how it's wired, started and stopped, how it grows, and how it's tested. `sniff` checks code against these, and `design` checks a plan against them. This is a copy, taken on 2026-12-28 from a go-architecture skill, with interface rules from a go-style skill folded in. Two smells were added from real reviews: a component that knows where its files live, and a name that claims more than it covers. "Files within a package" draws on go-style's rules for files and declaration order, Google's Go style guide ("Package size", in its best practices), and a real review. prowl keeps its own copy so it works where those skills aren't installed. The plugin's README says where the copies came from.

## The shape to expect

```
cmd/<name>/main.go         thin: build the app, run it
cmd/<name>/command/        config, validation, and wiring: the composition root
internal/                  the core: shared domain types and contracts
internal/<feature>/        usually one subpackage per responsibility
internal/<adapter>/        one subpackage per external system it wraps
```

- **One package per responsibility,** named for what it provides. You should be able to say what a package is for in one sentence.
- **Every package has a `doc.go`** saying what it's for and what it may depend on. If the repo has an `AGENTS.md` or `CLAUDE.md` that maps the packages, read it first.
- **Dependencies point inward.** The core imports nothing else in the module. Features and adapters import the core, and only `command` imports everything.
- **An external library appears in exactly one adapter package.**
- **No cycles.** If two packages need each other, what they share is a contract.
- **The config tree mirrors the object graph.** Each component has a config struct with a `validate()` and a builder that takes its dependencies, in `command`. Validation joins every problem with `errors.Join`.
- **Dependencies are passed in, never fetched:** required ones as constructor parameters, optional settings as functional options.
- **Every long-running component has one lifecycle shape.** Whoever starts a goroutine owns it. Constructors build, and don't start work.
- **Transport, domain and storage are separate,** and types stay on their side of each boundary.
- **Wrap when it keeps a concern out of the core logic.** A wrapper that implements the interface it decorates can add metrics, retries or logging without touching what it wraps, and is wired in `command`. Don't wrap for its own sake: a wrapper that adds nothing over one direct call is just indirection.

## Interfaces

- **When:**
  - Declare an interface only with two real implementations, or a clear need such as a fake in tests or keeping a feature off an external system's types.
  - Don't declare one per type, and none "in case we swap it later".
- **Where:**
  - The package that uses a dependency declares the small interface it needs.
  - A contract several packages share lives in the core package they already import, never in a package made to hold interfaces or to dodge an import.
  - A package doesn't declare interfaces it doesn't use itself.
- **Shape:**
  - Accept interfaces, and return concrete types.
  - Keep interfaces small, and compose them when a consumer needs more.
  - No `IFoo` or `FooInterface`.
- **Type assertions:**
  - Type switches count as type assertions, and both are smells. Polymorphic JSON config and the comma-ok assertion in a context-value accessor are fine.
  - Needing an assertion to reach past an interface means the interface doesn't fit.

## Smells

### Structure and dependencies

| Smell | Why it hurts | Instead |
|---|---|---|
| A package named for a kind of code: `util`, `common`, `helpers`, `models`, `services` | It collects unrelated things, and everything comes to depend on it | Put each piece in the package whose responsibility it serves |
| A package whose purpose takes more than a sentence | Two responsibilities change for different reasons, and each drags the other along | Split it along the responsibilities |
| The core importing a feature or adapter | Every change to the edges ripples into the center | Move the shared contract into the core; let the edge depend on it |
| An external library imported outside its adapter | Its types and failure modes spread, and replacing or faking it gets harder | Wrap it in one adapter package and use that |
| A cycle avoided with a callback registered at runtime, or an interface placed only to dodge an import | The cycle is still there, just hidden | Find the shared contract, and put it where the interface rules say |

### Wiring and config

| Smell | Why it hurts | Instead |
|---|---|---|
| A mode or flag checked in many places | Every new mode touches every check | Choose the implementation once, at unmarshal or in `command` |
| Config read from flags, files or the environment deep inside a package | Hidden inputs that tests can't control | Read it in `command`, validate it, and pass it in |
| A component that knows where its files live | Storage layout leaks into the domain | `command` opens the stores and hands them over |
| Validation that stops at the first error | Fixing a config takes one deploy per mistake | Validate everything, and `errors.Join` the results |
| A dependency fetched from a package-level variable, singleton or `init()` | Hidden coupling, order-dependent startup, and tests that share state | Pass it in from `command` |
| One struct holding every dependency, with methods for everything | Nothing can change or be tested on its own | Split it by responsibility |

### Lifecycle and concurrency

| Smell | Why it hurts | Instead |
|---|---|---|
| `go f()` that nothing waits for or can stop | Leaks, lost errors, and work cut off at shutdown | The starter stops it, waits for it, and collects its error |
| A constructor that starts goroutines, connections or timers | Building something has side effects | Build in the constructor, and start in a separate call |
| Components that start or stop differently from each other | `command` grows special cases, and shutdown order is left to chance | One lifecycle interface for all of them |
| `time.Sleep` to wait for something, or a poll loop that ignores `ctx` | Slow, flaky, and impossible to shut down promptly | Wait on the event, a channel or a ticker, in a `select` with `ctx.Done()` |
| `context.Background()` below `command`, or a context kept in a struct | Work can't be cancelled or given a deadline | Take a `ctx` parameter and pass it down |
| A channel in an exported API where a method or callback would do | Callers must know who closes it and how full it gets | Expose a method, and keep channels inside |
| Mutable state shared across packages behind a mutex | Every package must get the locking right | Give the state one owner, and let others ask it |

### Services

| Smell | Why it hurts | Instead |
|---|---|---|
| A handler with business logic or storage calls in it | The logic can't be reused or tested without the transport | Parse in the handler, and call the domain through an interface |
| Request, response or generated types in the core | The domain changes whenever the API does | Map to domain types at the edge |
| Storage or SDK types outside their adapter | Swapping or faking the store means touching the domain | Map them in the adapter |
| Retries, timeouts or auth scattered through the domain | Inconsistent behavior, and the domain knows too much about transport | Put them in a wrapper or the adapter, wired in `command` |

### Extending code

| Smell | Why it hurts | Instead |
|---|---|---|
| A boolean or mode parameter that changes what a function does | Two functions in one | Two functions, or two implementations of an interface |
| Exporting something only so another package can reach it | That package now depends on internals | Add what it needs to the real API, or move the code |
| A new concept duplicating an existing one under another name | Two models of one thing drift apart | Extend the existing one, or replace it |
| A name that claims more than it covers | Readers assume things that aren't true | Name it for what it actually holds |
| Bare string literals for identifiers, keys or modes | Typos compile, and renames miss call sites | Named constants, with their own type for a closed set |

### Files within a package

Go has no "one type, one file" convention: the standard library groups related code by file. Check files against [files.md](files.md). These are the file smells specific to Go:

| Smell | Why it hurts | Instead |
|---|---|---|
| A `types.go` or `util.go` whose contents now share a clearer purpose | The name no longer says what's in it | Split it by that purpose. Until then, those names are fine |
| A test in a test file that doesn't match its subject | Moving the code leaves the test behind | `foo_test.go` for `foo.go`, and move tests with their code |

### Tests

| Smell | Why it hurts | Instead |
|---|---|---|
| Tests that reach into another package's internals | Refactors break tests that should still pass | Test through the package's API |
| A fake for everything, including pure logic | Tests check the fakes, not the behavior | Fake only at the seams |
| A shared fakes package (`mocks/`) | Often a sign packages share more than they should | Keep a fake with the tests that use it |
| Code that's hard to test | Usually a dependency fetched instead of passed in, or work started in a constructor | Fix the design, not the test |
