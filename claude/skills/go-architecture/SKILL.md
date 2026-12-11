---
name: go-architecture
description: >
    Use when designing, extending, or reviewing the architecture of Go code in a
    service or library: module layout, package boundaries, which way
    dependencies point, interfaces, wiring and config, lifecycle and
    concurrency, service layering, and how to add a feature without bolting it
    on. Has a catalog of code smells to check a change against. Applies when
    writing code (decide where it goes before writing it) and when reviewing a
    change or a codebase. Read-only guidance; it never edits. Differs from
    go-style (line-level idiom) and refactor-first (the language-independent
    process of reshaping code before adding a feature).
---

# Go Architecture

How a Go codebase is shaped, so it stays idiomatic as it grows. Agents keep
to whatever path a codebase is already on: a clear structure gets extended
cleanly, and a muddled one gets more muddled. Getting the shape right is what
keeps AI-written code from piling up as technical debt.

`go-style` covers lines: naming, errors, tests, control flow. This covers the
shape those lines sit in. Use both.

## Using this skill

- **Writing code:** before writing, say where the change goes and why: which
  package, which interfaces it implements or uses, and what it depends on.
  Check the plan against the [code smells](#code-smells). If the change
  doesn't fit the existing structure, reshape first (see
  [Extending code](#extending-code)).
- **Reviewing:** check the change against the [code smells](#code-smells), and
  report architecture findings before style. Label each one:
  - **`blocking`:** the change introduces a smell with no stated reason, and
    the better shape is clear. It works today, but the next change will build
    on it.
  - **`question`:** the change departs from a rule, and might have a good
    reason. Ask; if it does, the reason belongs in a comment or the package
    doc, for the next person or agent.
  - **`suggestion`:** an improvement to existing shape the change didn't make
    worse. Not required for this change.
- **When a rule seems wrong for the case,** say why, rather than quietly
  ignoring it.

## Principles

### Module layout

```
cmd/<name>/main.go         thin: build the app, run it
cmd/<name>/command/        config, validation, and wiring: the composition root
internal/                  the core: shared domain types and contracts
internal/<feature>/        usually: one subpackage per responsibility
internal/<adapter>/        one subpackage per external system it wraps
```

- **The core is the `internal` package:** domain types and the contracts
  several packages agree on. It's usually divided into subpackages by
  responsibility; a small module can keep everything in `internal`.
  Libraries keep the flat layout from `go-style`.
- **One package per responsibility, named for what it provides:** `billing`,
  `dispatch`, `objectstore`. You should be able to say what a package is for
  in one sentence.
- **Every package has a `doc.go`** saying what it's for and what it may
  depend on. If the repo has an `AGENTS.md` or `CLAUDE.md` that maps the
  packages and where to read first, read it.

### Dependencies point inward

- **The core imports nothing else in the module.** Features and adapters
  import the core; only `command` imports everything.
- **An external library appears in exactly one adapter package.** A cloud
  SDK, for example, is only imported by the adapter that wraps it.
- **No cycles.** If two packages need each other, what they share is a
  contract, and it belongs in the core.
- **A feature goes through an interface, not an adapter's types.** The
  exception is two halves that only ever run together, separated for clarity
  rather than substitution, such as a feature that only ever runs on one
  specific runtime and uses that runtime's options directly. Say so in the
  package doc.

### Interfaces

- **Two tiers.** Contracts several packages share live in the core (such as
  `Job`, `Store`, or `Stopper`). Everything else is declared small, by the
  package that uses it (`billing.Fetcher`, `billing.Mapper`).
- **The consumer owns the interface.** Declaring the same two-method interface
  in two packages is better than a shared dependency created just to hold it.
- **Accept interfaces, return concrete types:**
  `NewFetcher(mapper Mapper, store Store, …) (*Fetcher, error)`.
- **Small, and composed when a consumer needs more:** `ReadWriter` embeds
  `Reader` and `Writer`.
- **Every interface has a reason:** an external system, a second real
  implementation, or a fake in tests.

### Wiring and config

- **The config tree mirrors the object graph.** Each component has a config
  struct with a `validate()` and a builder that takes its dependencies and
  returns it (`fetcherCfg.newFetcher(store)`). The composition root is the
  config, in `command`.
- **Validation reports every problem at once,** joining sub-configs' errors
  with `errors.Join`.
- **Modes choose implementations once, at unmarshal** (a `Config.UnmarshalJSON`
  that picks the implementation from a `mode` field).
- **Dependencies are passed in, never fetched:** required ones as constructor
  parameters, optional settings as functional options (`go-style` has the
  mechanics).

### Lifecycle and concurrency

- **Every long-running component has one lifecycle shape,** an interface the
  composition root uses to start and stop everything the same way. For
  example, a `Stopper` with `Stop(ctx) error` that blocks until everything it
  stops has stopped, and nests.
- **Whoever starts a goroutine owns it:** it can stop it, waits for it, and
  hears about its error.
- **Constructors build; they don't start work.** Running is a separate call
  the composition root makes.
- **Contexts flow down from the caller,** for cancellation and deadlines.
- **Shutdown has an order,** chosen in `command`: stop taking work, drain,
  then release what the work used.

### Service layering

- **Transport, domain, and storage are separate concerns.** A handler parses
  and checks a request, calls the domain through an interface, and maps the
  result back. The domain knows nothing of HTTP, gRPC, or the storage SDK.
  An adapter maps between its system's types and the domain's.
- **Types stay on their side of each boundary.** Request and response types
  stay in the transport; SDK types stay in their adapter; the domain has its
  own.

### Cross-cutting concerns

- **Wrap when it keeps a concern out of the core logic.** A wrapper that
  implements the interface it decorates adds metrics, state, retries, or
  logging without touching what it wraps (an `InstrumentedFetcher` around a
  `Fetcher`). Wire it in `command`.
- **Don't wrap for its own sake.** A wrapper that adds nothing over one direct
  call, such as incrementing a single counter, is just indirection.

### Extending code

- **Grow through the seams:** a new behavior is a new implementation of an
  existing interface, a wrapper, or a new config branch, wired in `command`.
- **When a change doesn't fit, reshape first:** move a contract to the core,
  split a package that does two things, or add the seam. refactor-first
  covers how: the plan, the check-in, and keeping the reshape a separate
  step.

## Code smells

Each smell is a common way a change works today and costs every change after
it. Check new code against these before writing it, and review against them.

### Structure and dependencies

| Smell | Why it hurts | Instead |
|---|---|---|
| A package named for a kind of code: `util`, `common`, `helpers`, `models`, `services` | It collects unrelated things, and everything comes to depend on it | Put each piece in the package whose responsibility it serves |
| A package whose purpose takes more than a sentence | Two responsibilities change for different reasons, and each drags the other along | Split it along the responsibilities |
| The core importing a feature or adapter | Every change to the edges ripples into the center | Move the shared contract into the core; let the edge depend on it |
| An external library imported outside its adapter | Its types and failure modes spread through the code, and replacing or faking it gets harder | Wrap it in one adapter package and use that |
| A cycle avoided with a callback registered at runtime, or an interface placed only to dodge an import | The cycle is still there, just hidden | Find the shared contract and put it in the core |

### Interfaces

| Smell | Why it hurts | Instead |
|---|---|---|
| An interface with one implementation and no fake, "in case we swap it" | Indirection with nothing on the other side | Use the concrete type until something varies |
| An interface declared next to its implementation, for consumers to import | The provider dictates what every consumer depends on | Let each consumer declare what it uses |
| An interface copying a whole SDK client | Consumers depend on far more than they use, and fakes become huge | Declare the two or three methods the consumer calls |
| A constructor returning an interface | Callers lose the concrete type's methods, and the type can't grow | Return the concrete type |
| A type assertion or type switch to reach past an interface | The interface doesn't fit what the code needs, and every new implementation can break it | Fix the interface, or split it |

### Wiring and config

| Smell | Why it hurts | Instead |
|---|---|---|
| A mode or flag checked in many places (`if cfg.Mode == …`) | Every new mode touches every check | Choose the implementation once, at unmarshal or in `command` |
| Config read from flags, files, or the environment deep inside a package | Hidden inputs; tests can't control them | Read it in `command`, validate it, and pass it in |
| Validation that stops at the first error | Fixing a config takes one deploy per mistake | Validate everything and `errors.Join` the results |
| A dependency fetched from a package-level variable, singleton, or `init()` | Hidden coupling, order-dependent startup, and tests that share state | Pass it in from `command` (Prometheus collectors are the usual exception) |
| One struct holding every dependency, with methods for everything | Nothing can change or be tested on its own | Split it by responsibility, each with only what it needs |

### Lifecycle and concurrency

| Smell | Why it hurts | Instead |
|---|---|---|
| `go f()` that nothing waits for or can stop | Leaks, lost errors, and work cut off mid-flight at shutdown | The starter owns it: stops it, waits for it, and collects its error |
| A constructor that starts goroutines, connections, or timers | Building something has side effects; tests and wiring get surprises | Build in the constructor; start in a separate call from `command` |
| Components that start or stop differently from each other | `command` grows special cases, and shutdown order is left to chance | One lifecycle interface for all of them, such as a `Stopper` |
| `context.Background()` or `context.TODO()` below `command`, or a context kept in a struct | Work can't be cancelled or given a deadline | Take a `ctx` parameter and pass it down |
| `time.Sleep` to wait for something, or a poll loop that ignores `ctx` | Slow, flaky, and impossible to shut down promptly | Wait on the event, a channel, or a ticker in a `select` with `ctx.Done()` |
| A channel in an exported API where a method or callback would do | Callers must know who closes it and how full it gets | Expose a method; keep channels inside the package |
| Mutable state shared across packages behind a mutex | Every package must get the locking right | Give the state one owner, and let others ask it |

### Services

| Smell | Why it hurts | Instead |
|---|---|---|
| A handler with business logic or storage calls in it | The logic can't be reused or tested without the transport | Parse and check in the handler; call the domain through an interface |
| Request, response, or generated protobuf types in the core or features | The domain changes whenever the API does | Map to domain types at the edge |
| Storage or SDK types (rows, documents, clients) outside their adapter | Swapping or faking the store means touching the domain | Map them in the adapter |
| Retries, timeouts, or auth scattered through the domain | Inconsistent behavior, and the domain knows too much about transport | Put them in a wrapper or the adapter, wired in `command` |

### Extending code

| Smell | Why it hurts | Instead |
|---|---|---|
| A boolean or mode parameter that changes what a function does | Two functions in one; every caller pays for both | Two functions, or two implementations of an interface |
| A special case for one caller, kind, or customer | The next special case goes in beside it, and the general path rots | Make the variation a seam: an implementation, a config branch, a wrapper |
| Exporting something only so another package can reach it | That package now depends on internals | Add what it needs to the package's real API, or move the code |
| A new concept duplicating an existing one under another name | Two models of one thing drift apart | Extend the existing one, or replace it |
| Bare string literals for identifiers, keys, or modes | Typos compile, and renames miss call sites | Named constants |

### Tests

| Smell | Why it hurts | Instead |
|---|---|---|
| Tests that reach into another package's internals | Refactors break tests that should still pass | Test through the package's API |
| A fake for everything, including pure logic | Tests check the fakes, not the behavior | Fake only at the seams: external systems and other components |
| A shared fakes package (`mocks/`) | Often a sign packages share more than they should | Keep a fake with the tests that use it; share it only when several packages really need the same one, and then hand-write and test it |
| Code that's hard to test | Usually a dependency fetched instead of passed, or work started in a constructor | Fix the design, not the test |

## References

- [Organizing a Go module](https://go.dev/doc/modules/layout)
- [Go Code Review Comments: interfaces](https://go.dev/wiki/CodeReviewComments#interfaces)
- [Google Go style guide: best practices](https://google.github.io/styleguide/go/best-practices)
- [Effective Go](https://go.dev/doc/effective_go)
