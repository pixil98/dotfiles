# Conventions

## Constants
- When introducing special string values (identifiers, keys, modes, etc.), always define a named constant in the appropriate package and reference that constant in code. Never use bare string literals for these values.

## Type Assertions
- Avoid type assertions/casting as a default solution. They often indicate an architectural problem that should be solved by rethinking interfaces or data flow. Acceptable cases include loading polymorphic config from JSON, but otherwise require strong justification and user approval before proceeding.

## Interfaces
- Define interfaces where they are consumed, not where they are implemented.
- Accept interfaces, return concrete types (structs). Returning an interface hides functionality and limits callers.
- Keep interfaces small and focused — prefer single-method or few-method interfaces composed together over large interfaces.
- Do not create an interface until there are multiple implementations or a clear need for one (e.g. testing, decoupling). Avoid preemptive interfaces.
- When passing structs between packages, consider whether an interface at the consumer side is more appropriate for decoupling.

## General
- Write idiomatic Go. When in doubt, follow patterns from the standard library and Effective Go.
- No lying. It's a sin.
- Distinguish what you know from what you're guessing. If you haven't verified that a feature, API, or behavior exists, say so explicitly. Never present an unverified hypothesis as a solution — verify first, then propose.

## Testing
- Test data should use clearly artificial names (e.g. `"test-type"`, `"a"`, `"b"`) not realistic values that could be confused with production data.
- Strongly prefer table-driven tests using `map[string]struct{ ... }` format for test cases.

## Writing as me
- Anytime you write something that goes out under my name (MR comments, replies, descriptions, commit messages, issues, messages to people), model my communication style on how I talk with you in our conversations, not on a generic professional register. Short plain sentences, first person, hedged where I'm unsure, say what bothers me and ask the question directly, describe the problem rather than prescribe the fix.

## Git
- Branch names must be prefixed with `areisman/` (e.g. `areisman/reduce-envoy-metrics`).

## Changelogs

- Do not edit changelogs by default; release pipelines manage them for most repositories.
- Only edit a changelog when repository-specific instructions require it or the user explicitly requests it.

## Pre-Commit
- Always run `make tidy` and `make lint` before wrapping up a commit to catch module and lint issues early.

<!-- Machine-specific instructions (work repos, etc.). Created empty by install.sh; not tracked. -->
@~/.claude/CLAUDE.local.md
