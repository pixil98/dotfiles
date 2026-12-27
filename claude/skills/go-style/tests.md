# Go style: tests

Part of the go-style skill. The Go rule (`~/.claude/rules/go.md`) has the short form of
some of these; if the two ever differ, follow the rule.

## Table-driven tests

Use `map[string]struct{...}` — **never** a slice — for test cases. Map
iteration is non-deterministic, which surfaces unintended inter-test
dependencies. The map key uniqueness also catches duplicated case names
loudly.

```go
func TestAdd(t *testing.T) {
    cases := map[string]struct {
        a, b     int
        expected int
    }{
        "can add positive numbers":           {a: 2, b: 3, expected: 5},
        "can add negative numbers":           {a: -2, b: -3, expected: -5},
        "order of arguments does not matter": {a: -1, b: 1, expected: 0},
        "can add zeroes":                     {a: 0, b: 0, expected: 0},
    }
    for name, test := range cases {
        t.Run(name, func(t *testing.T) {
            got := Add(test.a, test.b)
            if got != test.expected {
                t.Errorf("Add(%d, %d): expected: %d; received: %d", test.a, test.b, test.expected, got)
            }
        })
    }
}
```

**If you see `[]struct{ name string; ... }` in a touched `_test.go` file,
auto-convert it to `map[string]struct{...}`** as part of the same commit.
Mechanical recipe:

1. Drop the `name string` field from the struct definition.
2. Change `[]struct{...}{` to `map[string]struct{...}{`.
3. For each case, lift the `name:` value out as the map key.
4. Update the loop header: `for _, tc := range cases` → `for name, tc := range cases`.
5. Update the subtest call: `t.Run(tc.name, ...)` → `t.Run(name, ...)`.

If a case has no `name` field at all (anonymous slice cases like
`{a: 1, b: 2, expected: 3}`), synthesize a descriptive sentence name
from the case's inputs/expected outputs — flag with a `// TODO(go-style)`
on the case if a meaningful name isn't obvious.

### Test names
- **Descriptive sentences that explain the scenario**: `"returns error
  when user not found"`, not `"test1"` or `"positive"`.
- **The name should match what the test actually asserts.** A test named
  `TestParseFoo_returnsError` that no longer checks for an error should be
  renamed.
- **Don't gate test logic on the test name.** Add an explicit test-case
  field instead of `if t.Name() == "X"`.

### Test data
- **Names in test data are obviously fake**: `"foo"`, `"bar"`,
  `"test-type"`. Never use ones that look real, and that includes names
  taken from the project's own data, such as its sample content or config.
  If test data ever gets crossed with real data, it should be plain which is
  which.
- **That covers the types, fields and functions a test declares**, not just
  its strings. A test type named after one of the project's, with the real
  one's field names and states, copies it as surely as an id taken from the
  project's data files does.
- **A test that wants a realistic case keeps the real shape, not the real
  words.** Mirror how the real data is built, with fields renamed to `Foo`,
  `Bar` and `Qux`.

### Other test idioms
- **`t.Run` for every subtest** so failures are reportable per-case.
- **Report expected values before received values** in failure messages:
  `"expected: %v; received: %v"`.
- **Backticks for test strings containing quotes/escapes.** Reading
  ``` `"hello"` ``` is easier than `"\"hello\""`.
- **`errors.New` over `fmt.Errorf` in tests** when there's no format verb.
- **Move tests to live next to their subject file** when the subject
  moves. `Foo()` lives in `foo.go` → tests live in `foo_test.go`.
- **Combine adjacent table tests** when they exercise the same surface.
- **Factor duplicated setup into helpers** (`mockBackend(opts...)`,
  `newFakeUser(...)`).
- **Set up shared test infrastructure in `TestMain`** (DB client, fixture
  loader) and fail the test binary if setup fails — don't recheck
  readiness in every test.
- **Run `go test -race`** for code involving goroutines.
- **Don't leak goroutines from tests.** Cancel any context, close any
  channel, and `wg.Wait()` before the test returns.
- **Fakes go through an interface.** [interfaces.md](interfaces.md) covers
  when one is worth adding and which package declares it.
- **Don't provide default implementations for mocks** that silently ignore
  unexpected calls — make them fail loudly.
