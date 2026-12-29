# Bolt-ons

A bolt-on works today, but it was added beside the existing shape instead of fitting into it, so the next change costs more. `sniff` looks for bolt-ons in code under review. `design` checks its plan against them before any code is written, since that's when a bolt-on is cheapest to catch.

## The signs

Each of these has happened before:

- **A parameter most callers pass as a zero value,** such as `time.Time{}`, `nil` or `""`. The signature serves one caller.
- **A second interface, type or code path that differs only in policy.** It should be one shape, with the policy as data.
- **A sibling that needed as much work again** to get a capability another kind of thing already has. The first version was built too narrowly.
- **A block copied a third time,** or something reimplemented that already exists elsewhere in the repo.
- **A half-adopted abstraction:** a new type or helper, while old call paths still do it the old way.
- **A value or error threaded through several layers** for a temporary or impossible case.
- **A second fix on the same workaround,** especially around a library whose standard way would delete code.
- **Capability added without a seam,** such as hardening, retries or cleanup, where it could have been one more implementation behind an existing interface.

The fix for each is a reshape that comes first. Name it, and what it touches.

## Don't overcorrect

Reshaping isn't speculating. Code nobody calls yet is the usual overcorrection, so don't build ahead of a need. Reshape whatever a real change needs, however many files that is, and point out unrelated smells instead of fixing them. The same holds the other way: a need nothing asks for yet is no reason to keep code either, such as a flag kept for a case that might come someday.
