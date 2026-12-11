# Go style: errors and logging

Part of the go-style skill. The Go rule (`~/.claude/rules/go.md`) has the short form of
some of these; if the two ever differ, follow the rule.

## Errors

### Construction
- **Start with a concise lowercase context message.**
  ```go
  // Good
  return fmt.Errorf("reading config %q: %w", path, err)
  // Bad
  return fmt.Errorf("Reading config: %w", err)       // capitalized
  return fmt.Errorf("failed: %w", err)               // no context
  return fmt.Errorf("file error: %w", err)           // which file?
  ```
- **Use `%q` for string arguments** (file names, URLs, identifiers). Avoids
  needing manual `'%s'` quoting.
  ```go
  // Good
  return fmt.Errorf("invalid backend type: %q", backendType)
  // Bad
  return fmt.Errorf("invalid backend type: '%s'", backendType)
  ```
- **Wrap underlying errors with `%w`** so callers can `errors.Is` /
  `errors.As`. Use `%v` only when you intentionally need to hide the
  underlying type (rare).
- **Lead with the offending field name** in validation errors:
  `weight (set to %f) cannot be negative`, not `invalid value`.
- **`errors.New` over `fmt.Errorf` when there are no args.**
  ```go
  // Good
  return errors.New("name is required")
  // Avoid
  return fmt.Errorf("name is required")
  ```
- **`errors.Join` for multiple errors.** `errors.Join` returns `nil` when
  all inputs are `nil`, so no pre-check is needed.

### Consistency
- **Pick one wrapping style and use it throughout a file/package.** Don't
  mix `errors.Wrap` (from `pkg/errors`) and `fmt.Errorf("...: %w", err)` —
  prefer the latter, and auto-rewrite the former in any touched file.
- **Specific error constructors delegate to general ones.**
  `NewUnauthorizedError(underlying)` calls `NewError(StatusUnauthorized,
  underlying)`, not the reverse.
- **Add context for the operation attempted at the current level.** An
  `authorize()` implementation can wrap `"getting bearer token"`; its caller
  can then wrap `"authorizing request"`. Do not presume the caller's intent or
  duplicate context that the caller should add for its own operation.

### Handling
- **Handle, don't double-handle.** Log the error or return it, but not
  both. Logging at every level produces noise; the topmost handler
  (typically the HTTP middleware or `main`) logs once.
- **Don't silently discard deferred Close errors.** At minimum, log them.
  Better: use a helper that logs + categorizes.
- **Avoid `panic`** outside of `main` initialization, `Must*` constructors,
  and invariant violations. Return errors instead.

## Logging

- **Use `log/slog`, unless the project already has a logger.** Then use
  that one, rather than adding a second. Look at how the project's code
  already uses it (how it gets the logger, which fields it adds, which
  levels it uses) and do the same.
- **Structure your fields. Don't bake values into the format string.**
  ```go
  // Good
  logger.Error("invalid backend type", "type", backendType)
  logger.Info("ip address rejected", "ip", addr, "err", err)
  // Bad
  logger.Error(fmt.Sprintf("invalid backend type: %q", backendType))
  logger.Error(fmt.Sprintf("spline reticulation failed: %v", err))
  ```
