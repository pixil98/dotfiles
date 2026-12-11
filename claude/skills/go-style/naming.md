# Go style: naming and exports

Part of the go-style skill. The Go rule (`~/.claude/rules/go.md`) has the short form of
some of these; if the two ever differ, follow the rule.

## Naming

### Packages
- Name describes the **domain** (`http`, `azure`, `localfs`), not behavior
  (~~`backend`~~, ~~`utils`~~, ~~`helpers`~~, ~~`base`~~).
- **Avoid stutter — the package name must not be repeated in any exported
  identifier.** `azure.BlobClient`, not `azure.AzureBlobClient`.
  `http.Request`, not `http.HTTPRequest`. `widget.Reticulate`, not
  `widget.ReticulateWidget`. Auto-rename only when every caller is in scope;
  otherwise leave a TODO with the proposed name.

### Files and directories
- Use `snake_case`. Test files mirror their subject: `request_test.go` for
  `request.go`. If you move a function to a new file, move its tests too.
- `types.go` may group types shared across several concerns in one package.
  A `util.go` file may similarly hold small package-local helpers when no more
  specific grouping is useful, but `util`/`utils` should not be a package name.
  Split either file when its contents develop a clearer shared purpose.

### Constants
- Related constants share a prefix: `StatusActive`, `StatusInactive`,
  `StatusPending`.
- Use `camelCase` (unexported) or `PascalCase` (exported).
- **Extract repeated magic strings/numbers into a `const`** for readability
  and to single-source the value.

### Variables, parameters, receivers
- **Length proportional to span.** Short loops can use single-character
  iterators; a variable used throughout a long function should have a
  descriptive name.
- **Method receivers: single character, first letter of the type name**
  (`func (c *Client) ...`, not `func (this *Client) ...`).
- **`context.Context` → `ctx`. `error` → `err`.** Derived/concurrent context
  or error values use a short prefix (`reqCtx`, `cancelErr`).
- **Booleans start with `is`/`has`/`enabled`/`finished`/`pending`** — a
  yes/no verb. Bool struct fields: zero-value (`false`) is the normative
  default, e.g. `InsecureSkipTLSVerify`, not `RequireTLSVerify`.
- **Don't include the type in the name.** ~~`metadataStr`~~ → `metadata`.
  Exception: disambiguating two variables for the same concept with
  different types in the same scope.
- **Don't include the redundant unit when the type already encodes it.**
  ~~`drainTimeoutDuration time.Duration`~~ →
  `drainTimeout time.Duration`.
- **Don't use uncommon abbreviations.** `req` is fine; bespoke shortenings
  are not.
- **Acronyms keep canonical case.** `WebSocket` not `Websocket`; `ID` not
  `Id`; `HTTP` not `Http`. If the term isn't an acronym, don't ALL-CAPS it
  (e.g. `PRM` → `Prms` or `Permissions`).

### Struct fields
- Same conventions as variables.
- **Don't repeat the struct name in field names.** `User.Name`, not
  `User.UserName`. `Token.Value`, not `Token.TokenValue`.
- **If the struct isn't specific to a thing, don't put that thing in the
  name.** A struct used for any credential shouldn't be named `Token`.

### Functions and methods
- **Imperative, `{Verb}{Noun}`.** `LockDatabase`, `DeleteClient`.
- **Convey what is returned semantically, not structurally.**
  `GetClientName`, not `GetClientString`.
- **Prefer specific verbs over generic `Get`.** Consider `Fetch`, `Ensure`,
  `Obtain`, `Construct`, `Load`, `Resolve` — they set caller expectations
  (cost, side effects, idempotency).
- **Avoid `Try`/`Attempt`** in functions that return `error` — the `error`
  return already conveys that the call can fail.
- **Use `Must` prefix** for functions that panic on failure
  (`MustParseURL`).
- **Methods drop the receiver type.** `client.Name()`, not
  `client.GetClientName()`.
- **Update the name when the behavior changes.** A function called
  `ParseFoo` that no longer parses should be renamed (`ExtractFoo`,
  `BuildFoo`). A name describing only a removed code path is misleading.
- **Pair-name consistently.** If you have `RecordCreateEvent`, the sibling
  is `RecordRetrieveEvent`, not `RecordGetMetric`.

### Cross-cutting consistency
- **Use the same name for the same concept within a file/package.** If one
  function calls them `items`, the next shouldn't call them `objs`. If one
  helper checks `len(s) == 0`, don't switch to `s == ""` in the next helper
  (and prefer `s == ""` — see String emptiness in [syntax.md](syntax.md)).
- **Match test-helper names across repos** when they do the same thing
  (e.g. if `widget_test.go` has a helper `newFakeFoo`, use the same
  name in adjacent test files).

## Export discipline

- **Don't export what doesn't need to leak.** New exported symbols added in
  the diff that are only used within the package are an automatic finding —
  unexport them.
- **Keep package-only components unexported.** Components in an `internal/`
  package that are consumed by other packages in the module should generally
  be exported concrete types with unexported fields.
- **Prefer concrete types** to exported interfaces "in case someone wants to
  swap it later." Interfaces should be defined at the point of consumption,
  not preemptively.
