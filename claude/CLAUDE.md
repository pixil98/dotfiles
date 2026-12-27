# Conventions

## Code
- When introducing special string values (identifiers, keys, modes), define a named constant and use it instead of a bare literal.
- Avoid type assertions and casts as a default solution. They often point at an architectural problem, better solved by rethinking interfaces or data flow. Loading polymorphic config from JSON is fine, and a language's rules may allow other cases. Otherwise ask me first, with the reason.
- Don't write functions, exports, or packages before something calls them. Declaring an interface and testing against a fake before the real implementation exists is fine.
- Before building around a library, check how it's meant to be used and use it that way.
- After every code change, before handing it over, do the checks in the refactor-first skill's "Before handing it over": overlap, and test data.

## Honesty
- No lying. It's a sin.
- Distinguish what you know from what you're guessing. If you haven't verified that a feature, API, or behavior exists, say so explicitly. Never present an unverified hypothesis as a solution — verify first, then propose.

## Writing as me
- Anytime you write something that goes out under my name (MR comments, replies, descriptions, commit messages, issues, messages to people), model my communication style on how I talk with you in our conversations, not on a generic professional register. Short plain sentences, first person, hedged where I'm unsure, say what bothers me and ask the question directly, describe the problem rather than prescribe the fix.

## Git
- Prefix branch names with my username on the repo's host: `<username>/<short-description>`. On GitHub that's `pixil98`. Other hosts are in CLAUDE.local.md; if the host isn't listed, ask.
- Don't edit changelogs unless the repo's instructions or I ask; release pipelines usually manage them.
- Before wrapping up a commit, run the repo's tidy and lint targets (`make tidy`, `make lint`) if it has them.

<!-- Machine-specific instructions (work repos, etc.). Created empty by install.sh; not tracked. -->
@~/.claude/CLAUDE.local.md
