# nephron

Shortens the output of commands before an agent reads it. Written in Blood.

## Commands

- `just setup`: first time. `just check`: types, ownership, lint, tests, and the built program against real processes.
- `just verify`: the way into `main`, see below.
- `just test -k "a name"`, `just build` (dist/nephron), `just e2e`. `just` lists them.
- `NEPHRON_BLOOD=/path/to/blood` uses another Blood than the one of mise.

## The way into main

`main` takes only pull requests, squashed into one commit, whose last commit passed `just check` on top of the newest `main`.

1. A branch per topic: `git switch -c fix/something origin/main`. Commit, then `git push -u origin HEAD` and `gh pr create`. The
   title is the message of the commit on `main`: write it for the changelog.
2. `just verify`: it rebases, runs everything in a clean checkout, pushes, and marks that commit as verified on GitHub. It says no?
   Nothing was pushed: repair, commit, again. `main` moved since? Again.
3. The owner merges. Never push to `main`, and never write the mark yourself.

The pull request of release-please is no different: `gh pr checkout <number>`, then `just verify`.

## Blood

- Read the skill `blood` before the first line. `just skill` copies it from the toolchain to `.agents/skills/blood`, at the
  version of the pin. It is not in the repository: never add or edit it.
- Look a name up, do not guess it: `just blood show std.text.Char`, or `rg` in the skill's `std.sig`.
- Work on bytes (`[u8]`, `std.bytes.Bytes`), not on `str`: outputs are not always UTF-8.

## Rules

- Faithful before short. Never hide an error, a warning that matters, a failing test, a changed file or an exit code.
- A filter only cuts what it recognises. What it does not know stays as it is.
- What is cut is said in the output, with the command that shows it all. Never longer than the original.
- nephron sends nothing over the network.
- Filters are pure: bytes in, bytes out. Files, processes and clocks stay in the frame.
- A filter comes with tests on real captured output, from a project whose licence allows it: `tests/sources.json` names it. No
  secret, no personal text in a fixture. `just private` looks for them, and reads the file that `NEPHRON_PRIVATE_WORDS` names for
  words of your own.
- English everywhere.
- Conventional Commits: a hook and `just verify` check them, because the changelog and the version come from them. `feat` and breaking
  changes (`feat!`) bump the minor version, `fix` the patch. Never edit a version or CHANGELOG.md: release-please does.
