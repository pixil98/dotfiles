# Interfaces

When an interface is worth declaring, where it lives, and its shape. The go
rule and go-architecture point here instead of restating it.

## When

- Don't create an interface until there are two real implementations or a
  clear need for one, such as a fake in tests or keeping a feature off an
  external system's types. No interface per type, and none "in case we swap
  it later".
- A feature and an adapter that only ever run together, split for clarity
  rather than substitution, can share the adapter's types directly. Say so
  in the package doc.

## Where

- The package that uses a dependency declares the small interface it needs.
  Declaring the same two-method interface in two packages is better than a
  shared dependency created just to hold it.
- A contract several packages share, such as `Job`, `Store` or `Stopper`,
  lives in the core package they already import, not in a package created
  to hold interfaces or to dodge an import.
- A package doesn't declare interfaces it doesn't use itself. Those belong
  with their consumers.

## Shape

- Accept interfaces, return concrete types:
  `NewFetcher(mapper Mapper, store Store) (*Fetcher, error)`. A returned
  interface hides the type's other methods from callers.
- Small, and composed when a consumer needs more: `ReadWriter` embeds
  `Reader` and `Writer`. For an SDK client, declare the two or three methods
  the consumer calls, not a copy of the whole client.
- No `IFoo` or `FooInterface`.

## Type assertions

- Type switches count as type assertions, which CLAUDE.md says to avoid.
  Besides polymorphic JSON config, the comma-ok assertion inside a
  context-value accessor is fine.
- Needing one to reach past an interface means the interface doesn't fit
  what the code needs. Fix the interface, or split it.
