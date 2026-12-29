# Files

How code is split into files, and how each file is laid out. `sniff` checks code under review against these. `design` uses them to say which file new code goes in, and where in that file. For Go, [go-smells.md](go-smells.md) adds the file smells specific to Go, under "Files within a package".

## How code is split into files

- **A file's name tells a reader what's in it.** Something other files use, sitting in a file named for something else, moves to a file named for it, and its tests move with it.
- **A rule or helper sits beside what it serves.**
- **A file is focused enough** that a reader can tell which file holds something, and small enough to find it once there.
  - One file holding two concerns that change for different reasons should be split.
  - A file of thousands of lines, or many tiny files for one concern, should be regrouped.
- **Tests mirror their subject.** A test sits in the test file that matches the file holding what it tests.

## How each file is laid out

- **A file opens with its main type or entry point.** What serves it follows: its methods, then construction details.
- **A type's methods stay together,** and its constructor sits next to it.
- **Related declarations are adjacent.** One concern isn't interleaved with another.

Don't flag a file just for holding several types: they belong together if they change together.
