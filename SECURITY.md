# Security

**nephron keeps outputs, and outputs can hold secrets.** When it shortens one, it stores the original, so that `nephron show <id>`
can print it. They are in `~/.local/state/nephron/out` (`$XDG_STATE_HOME/nephron/out`, or `$NEPHRON_HOME/out`), in files that only
you can read (0600, folder 0700), for 3 days, at most 64 MB and 400 files. Where that folder cannot be written, as in a sandbox,
nephron uses `nephron-<your id>` in the temporary folder, with the same rights. `ledger.tsv` beside them holds names of commands,
sizes and times, never arguments or text. Delete the folder to forget everything.

**nephron opens no network connection.** There is no telemetry and no update check.

**The hook changes commands.** It reads the line an agent wants to run and may put `| nephron pipe …` behind a command, or
`nephron` in front. It never approves a command: the questions and rules of the agent apply to the changed line. What was tried
about that is in the [README](README.md).

nephron is not a sandbox and not a guard. It does not look for secrets in what an agent reads.

## Tell us

Please do not open an issue for a hole. Use "Report a vulnerability" on the Security page of the repository. Only the newest
version is looked after.
