# nephron

Shortens the output of commands before an agent reads it. Written in Blood.

## Commands

- `just setup`: first time. `just check`: types, ownership, lint, tests, and the built program against real processes.
- `just test -k "a name"`, `just build` (dist/nephron), `just e2e`. `just` lists them.
- `NEPHRON_BLOOD=/path/to/blood` uses another Blood than the one of mise.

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
- Conventional Commits: a hook and CI check them, because the changelog and the version come from them. `feat` and breaking
  changes (`feat!`) bump the minor version, `fix` the patch. Never edit a version or CHANGELOG.md: release-please does.
