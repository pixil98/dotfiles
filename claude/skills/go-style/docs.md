# Go style: doc comments

Part of the go-style skill. The Go rule (`~/.claude/rules/go.md`) has the short form of
some of these; if the two ever differ, follow the rule.

## Documentation

- **Every package must have a package-level `// Package <name> ...` comment**
  that describes the package's purpose. Before adding one, search all files in
  the package because the comment may already exist outside `doc.go`. If none
  exists, create `doc.go`. Keep the comment to 1-3 sentences describing what
  the package is for; don't enumerate every exported symbol.
  ```go
  // Package widget provides primitives for sprocket reticulation
  // and serves as the storage abstraction for the widget service.
  package widget
  ```
- **All exported types, functions, consts, methods, and struct fields must
  have a doc comment.** This is the strongest rule here. New exported
  symbols added in the diff that lack godoc are an automatic finding —
  add the godoc.
- **Lead the doc with the symbol name.** `// Foo does X.` not `// Does X.`
- **Describe behavior and contract, not implementation.** Document: error
  types returned, nil/non-nil semantics for multiple return values, parameter
  and return value assumptions, and side effects. Describe behavior precisely
  enough that consumers can decide whether it satisfies their interfaces;
  don't document an implementing type as intended for a particular interface.
- **Document edge-case behavior explicitly.** If `Unmarshal` into type X also
  recursively unmarshals nested objects as X (vs `map[string]any`), say so.
- **Keep doc comments in sync.** Stale godoc is worse than missing godoc.
  When a function's behavior changes (e.g. it is now infallible, no longer
  takes a parameter, fallback source is now configurable), update its doc.
- **Use `[pkg.Symbol]` link syntax** so godoc renders the reference as a
  link:
  ```go
  // WithCredentials sets the [google.golang.org/grpc/credentials/insecure.NewCredentials]
  // used for the connection.
  ```
- **Use lowercase `it returns` / grammatical sentences.** Doc comments are
  read aloud; reviewers do flag grammar.
- **Inline comments explain WHY, not WHAT.** If the code shows what is
  happening, the comment is noise. Use comments to explain non-obvious
  invariants, workarounds, or constraints.
- **Don't leave commented-out code or "removed for now" markers.** Delete it.
