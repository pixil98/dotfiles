# Go style: context and concurrency

Part of the go-style skill. The Go rule (`~/.claude/rules/go.md`) has the short form of
some of these; if the two ever differ, follow the rule.

## Context

- **`context.Context` is always the first parameter.**
- **Use an unexported typed key and `WithX`/`GetX` accessor pair for context
  values.** Keeping the key unexported preserves ownership and prevents other
  packages from setting it directly. Don't expose raw `context.WithValue`
  calls with string keys.
  ```go
  type ctxKey string
  const eventKey ctxKey = "event"

  func WithEvent(ctx context.Context, e *Event) context.Context {
      return context.WithValue(ctx, eventKey, e)
  }
  func GetEvent(ctx context.Context) *Event {
      e, _ := ctx.Value(eventKey).(*Event)
      return e
  }
  ```
- **Defer cancellation immediately after creating a derived context.** This
  guarantees cleanup on every return and during a panic:
  ```go
  ctx, cancel := context.WithTimeout(parent, timeout)
  defer cancel()

  result, err := fn(ctx)
  ```
  If a demonstrated performance need requires an earlier cancellation, narrow
  the context's lifetime by extracting the work into a focused function and
  defer cancellation there.
- **For deferred cleanup that must outlive the original ctx**, use
  `context.WithoutCancel(ctx)`:
  ```go
  defer src.Close(context.WithoutCancel(ctx))
  ```
- **Check `ctx.Err()` directly** rather than building a non-blocking
  channel-read select to detect cancellation:
  ```go
  // Good
  if err := ctx.Err(); err != nil { return err }
  // Avoid
  select { case <-ctx.Done(): return ctx.Err(); default: }
  ```
- **Don't store `context.Context` in a struct.** Pass it as a parameter.
- **Don't use context values for optional function parameters.** Use the
  functional options pattern instead.

## Concurrency

- **Prefer `sync.Once` over composing `singleflight + atomic.Bool`** for
  one-shot initialization.
- **Prefer `atomic.Bool` / `atomic.Int64` over mutex + channel + `Once`**
  when you're guarding a single independent value.
- **Co-locate a mutex with the data it protects** and give it a name that
  ties them together (`countLock` next to `count`).
- **Defer `Unlock` immediately after `Lock`**:
  ```go
  c.mu.Lock()
  defer c.mu.Unlock()
  ```
- **Keep the locked section short and focused.** Don't call out to other
  methods (especially ones that might also lock) while holding the lock.
- **Don't recursively `RLock`** on an `RWMutex`. A writer waiting between
  two `RLock` calls in the same goroutine will deadlock.
- **`sync.RWMutex` when reads outnumber writes**; `sync.Mutex` otherwise.
- **Document the concurrency contract** on shared maps/state. At minimum,
  a comment naming which mutex protects which fields.
- **The caller decides concurrency.** Don't start a goroutine inside a
  function unless something waits for it and it has a way to stop.
- **Serialize calls to APIs whose docs are silent on concurrency** —
  assume they're not goroutine-safe.
