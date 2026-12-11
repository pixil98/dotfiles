# Go style: imports and layout

Part of the go-style skill. The Go rule (`~/.claude/rules/go.md`) has the short form of
some of these; if the two ever differ, follow the rule.

## Imports

- **Groups separated by blank lines, omitting any empty group:**
  1. Standard library
  2. Imports from the current module
  3. Third-party libraries

`goimports` (run by `make tidy` where the repo has it) handles ordering
within a group; just make sure the group separation is present.

## Physical layout

- **`snake_case` for files and directories.**
- **Command package layout** for executables:
  ```
  cmd/<name>/main.go      # small entrypoint
  cmd/<name>/command/     # arg parsing, config, wiring
  internal/               # module-private packages
  pkg/                    # rarely needed; exportable packages
  ```
- **Libraries**: flat layout, files sibling to `go.mod`. No `cmd/`,
  `internal/`, or `pkg/`.

## Line length

- **Max 120 characters.** `lll` will catch this; if you write a long line,
  break it.
