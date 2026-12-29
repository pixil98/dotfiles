# Overlap

Overlap is code elsewhere that does the same job as the code in question, or has the same shape, tests included. `sniff` checks for it in code under review. `build` checks for it after every step, before handing the step over.

Search by name and by shape, and diff likely copies rather than comparing them by eye.

- **Significant:** one of the signs in [bolt-ons.md](bolt-ons.md), the same block in several places, or the same data held in two structures, such as a map beside a slice. Propose one shared piece, and say where it should live. When building, that's a refactor step of its own, placed before any step that would add another copy.
- **Small:** a line or two alike, or code that looks alike but changes for different reasons. List each one, where it is, and why it's small. Don't unify it unless asked.
