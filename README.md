# nephron

nephron makes the output of commands shorter before a coding agent reads it, and says what that saves. It works with Claude Code
and Codex, on Linux x64. It knows git, searches and listings, and the tools of TypeScript and
[Blood](https://github.com/anomalyco/blood) projects, and is itself one small program written in Blood.

A nephron is the part of a kidney that filters the blood: it takes back what is useful and lets the rest out.

```console
$ rg -n createServer src                  $ nephron rg -n createServer src
src/http/server.ts:12: …                  src/http/server.ts
src/http/server.ts:48: …                  12: …
src/http/server.ts:130: …                 48: …
                                          130: …
```

- **Faithful first.** The same command runs, with the same exit code, signals, input and order. Most of the time nothing is
  cut: what every line repeats is said once. What is cut is told on the last line, with the command that shows it all:
  `[nephron: cut 11 lines of what passed. All: nephron show k3m9x]`.
- **Never longer** than the original. An output that nephron does not recognise is printed as it is. If a filter crashes, or
  the full text cannot be kept, the output is printed as it is too.
- **Nothing leaves the machine.** nephron never opens a network connection.

**What to expect:** in the sessions we replayed, an agent read 1 to 3% less from its shell. That is small. Most of what agents
read is files, which nephron leaves alone, and they already cut long outputs themselves with `| head`. Search results, the largest
part of what nephron knows, got a quarter shorter there.

The idea is [rtk](https://github.com/rtk-ai/rtk)'s, which knows many more commands and systems. [Below](#against-rtk) is how the
two compare, and when to take rtk.

## Install

nephron is one file of about 1 MB, for Linux x64 with glibc 2.34 or later: Ubuntu 22.04, Debian 12, Fedora 35.

```console
$ curl -fLO https://github.com/GuillaumeTaffin/nephron/releases/latest/download/nephron-linux-x64.tar.gz
$ curl -fLO https://github.com/GuillaumeTaffin/nephron/releases/latest/download/SHA256SUMS
$ sha256sum -c SHA256SUMS && tar xzf nephron-linux-x64.tar.gz && install -Dm755 nephron-linux-x64/nephron ~/.local/bin/nephron
```

From source, with [mise](https://mise.jdx.dev):

```console
$ git clone https://github.com/GuillaumeTaffin/nephron && cd nephron
$ mise trust && mise exec -- just setup    # just, Clang and Blood, in the home folder: about 2 GB
$ mise exec -- just install                # builds nephron and copies it to ~/.local/bin
```

There is Linux-only code in [sys.blood](src/sys.blood), so it does not build on a Mac or on Windows.

## Let your agent use it

```console
$ nephron init claude --dry-run    # shows ~/.claude/settings.json as it would become
$ nephron init claude              # adds the hook, and keeps a copy of the file
$ nephron init claude --undo       # takes it out again
```

`nephron init codex` does the same with `~/.codex/hooks.json`; approve the hook in `/hooks` in Codex. `--file` takes the
settings of one repository instead. Then nothing else changes: the agent writes its commands as before.

| The agent writes | Claude Code runs | Codex runs |
|---|---|---|
| `git diff` | `set -o pipefail; git diff 2>&1 \| nephron pipe git-diff` | `nephron git diff` |
| `rg foo src \| head -50` | `rg foo src \| head -50 \| nephron pipe rg@src` | the same, with `rg@src:codex` |
| `cd a && git push; ls -la` | `set -o pipefail; cd a && git push; ls -la 2>&1 \| nephron pipe ls` | `cd a && git push; nephron ls -la` |
| `git diff \| wc -l`, `x=$(git log)`, `rg foo > f` | the same line | the same line |

- **Your permission rules keep working.** Claude Code compares them with the changed line, so the command keeps its own
  words there: a rule about `git push` still sees `git push`. Codex applies its rules to the changed line too. There nephron
  reads them first, and leaves alone any line a rule is about.
- **No question is lost.** Codex takes a changed line only if the hook also answers `allow`. That word does not approve the
  command: Codex still asks, and still refuses, as it would for the line without nephron. This was tried with Codex 0.179.0 in a
  separate `CODEX_HOME`, with and without the hook: 53 lines (`git commit`, `git push`, `npm install`, `npm publish`, `rm`, `sudo`
  and others), under the policies `untrusted`, `on-request`, `granular` and `never`, and each sandbox mode, with and without a
  request to leave the sandbox. In the 1,272 cases no question and no refusal was lost, and none was added. Two things were not
  tried: a sandbox that really runs, and the automatic reviewer, a model that is shown the changed line. In Claude Code's default
  mode, without any rule, `git push`, `git commit` and `npm install x` still ask on a line nephron changed.
- `init` allows `nephron pipe`, `nephron show` and `set -o pipefail` in Claude Code, so that no new question comes up. None of
  them runs anything.
- `nephron rewrite '<line>'` shows what the hook makes of a line. `NEPHRON=off` in front of a command turns nephron off for it.
- Nothing tells the agent about nephron. In a trial a small model took the line `[nephron: cut …]` for an order from a stranger,
  and ignored it. That does no harm, and one line in `CLAUDE.md` or `AGENTS.md` avoids it: "Outputs may end with a line
  `[nephron: cut …]`: it says what was left out, and the command in it prints everything."

An agent that a program of yours starts reads the settings that this program gives it. For Claude Code that is a `PreToolUse` hook
on `Bash` with the command `nephron hook claude`. In a sandbox, let `NEPHRON_HOME` name a folder that commands may write: without
one nephron still works, but cuts nothing it cannot give back, and counts nothing.

## See what it saves

```console
$ nephron gain
Since 2026-12-28, nephron read 211 outputs; 5 of a line too long for the agent are apart, below.

  output  500.7 KB from these commands became 323.0 KB: 177.6 KB less, 35%
  tokens  about 44,421 fewer (4 bytes for a token, a guess)
  time    0.9 ms added to a command in the middle case, 233.6 ms to all; they ran for 875.9 ms

By command                runs       from         to   less   share of the saving
  rg                        18   110.5 KB    69.7 KB    37%   23% █████
  ls                        19    46.2 KB    22.1 KB    52%   14% ███
  vp                        23    43.5 KB    22.9 KB    47%   12% ██
  git-diff                  12    54.3 KB    34.4 KB    37%   11% ██
  …
```

These are captured outputs, not a day of work. The days and the latest runs follow. `--json` gives the same to a program, and
`--days 7` only the last week.

The tables add up, and hold only what the agent is shown. What it is not shown whole, or nephron does not see, is under "Not in
these numbers": lines so long that the agent itself cuts them to a preview, commands nephron only started, lines the hook left
alone, what agents cut with `| head`, and what other commands wrote on the same line.

`nephron show <id>` prints a full output again. They are kept in `~/.local/state/nephron`, for you alone, for 3 days, 64 MB at
most. They can hold secrets, as any output can: see [SECURITY.md](SECURITY.md). `nephron raw <command>` runs a command untouched.

## How it decides what to cut

1. **It has to know the command and the options.** `--json`, `--porcelain`, `-z`, `--format`: somebody asked for a format, so
   nothing is touched. Nor is a line whose output another program reads: `| jq`, `$(…)`, `> file`.
2. **It has to recognise the output.** Each filter reads the lines it knows. One line it cannot place, and the whole output is
   printed as it is.
3. **It says things once, before it leaves anything out**: the file name above its matches, the folder above its files, the owner
   that all files share, the error that forty places have in common.
4. **It leaves out what no next step needs**: the header lines of a diff that say the same thing three times, progress bars, hints
   on how to use git, the names of tests that passed. What was left out is counted, and named.
5. **Errors, warnings, failing tests, conflicts, changed files and exit codes always stay.**
6. **Only an output that is too long for the agent is cut for its size.** Claude Code shows 2,000 characters of an output over
   30,000. There nephron keeps 10,000 to 28,000, with a part of every file.

Every case in `tests/cases` is a real output with a list of facts that have to survive, and `just check` holds nephron to them.

## What it knows

"Saves" is by volume, on the captured outputs in `tests/cases`.

| Command | Saves | What happens to the output |
|---|---|---|
| `rg`, `grep`, `git grep` | 39% | each file is named once; very long lines keep their start and end |
| `ls` | 68% (`ls -l` of a usual folder: 20%) | the owner and group that all files share are said once; a long run of numbered names becomes a range; other plain names stay as they are |
| `git diff`, `show`, `log`, `stash show` | 61%, 4%, 29% | one line for each file's header; padding of `--stat` goes; a huge diff keeps the start of every file |
| `git status`, `commit`, `merge`, `pull`, `rebase`, … | 36% (`status`) | files of a folder together; hints go |
| `vp test`, `vitest` | 52% | passed tests are counted; failures stay whole; stack lines inside libraries go |
| `playwright test` | 3% | the same, and an error that repeats is told once |
| `tsc`, `effect-tsgo`, `vp lint`, `oxlint` | 79%, 61%, 48% | errors with the same text are listed together |
| `just`, `npm`, `pnpm`, `vp build` | 13%, 33%, 3%, 27% | progress, colours and overwritten lines go |
| `blood check`, `build`, `test`, `lint` | 9% | the same as above |
| `find`, `fd`, `git ls-files`, `rg -l` | 29%, 45%, 43% | names of a folder together |

They are found behind `mise exec --`, `npx`, `pnpm exec`, `timeout`, `env` and the like.

## What it does not do

- **Reads** (`cat`, `sed`, `head` of a file), `python3`, `node`, `curl`, `ps`: printed as they are. An agent that reads a file
  wants the file. This is the larger part of what most agents read, so **do not expect nephron to halve your bill**:
  `nephron gain` tells what it does for you, and `python3 bench/mix.py dist/nephron ~/.claude/projects/<folder>` what it would
  have done in the sessions you already have.
- **`cargo`, `pytest`, `tree`, `wc`** and the many others that [rtk](https://github.com/rtk-ai/rtk) knows.
- **Loops and groups**, `for … done` and `( … )`, are left alone unless Claude Code runs without asking for permissions.
- **Lines nephron cannot read for sure**: functions, `case`, `trap`, process substitution. They run as they are. So does what
  follows `source file` or `eval` on a line, since `git` may be a function by then.

Good to know:

- When a search finds nothing, Claude Code now says "Exit code 1". The exit code is the same without nephron, but Claude Code
  knows that `rg` alone means nothing by it, and does not know that of a pipe.
- Behind `| tail -20`, `nephron show` gives back what `tail` let through, not the whole output.
- **Long commands.** A command that nephron filters shows nothing until it ends. Searches wait 20 seconds at most. Tests and
  builds wait until 4 seconds before Claude Code's time limit, which nephron knows from the call and from its settings. From then
  on everything is printed as it comes. So the file that Claude Code reads, once it has moved a command to the background, is
  never empty. Moving a command there by hand (Ctrl+B) is the exception: until that moment
  comes, its file stays empty. If it is killed with `SIGKILL` meanwhile, what it had written is lost.
- If your shell profile turns `pipefail` on, a changed line may turn it off for its later pipelines. If it turns `set -u`
  on, a name that nothing has no longer ends a line where nephron filters the command that uses it. If it turns `failglob` on,
  nephron finds that in the files bash starts with, `BASH_ENV` included, but not in others that those read. In zsh, `~name` ends
  a line when there is no such user, and with nephron only that command.
- When the names of files are put together by folder, their order can change.
- Limits are counted in characters, and `nephron gain` counts bytes. In text that is mostly not English it says a little too much.
- A shell function that sets variables loses them when nephron filters it, as it would in any pipe.
- The name of a file ends at its first `:12:`, and in a search without line numbers at its first `:`. Where the name itself holds
  one, nothing is lost, only split in the wrong place. A name with a line feed in it is taken for two, in lists too. In a diff
  and in `ls -l`, `nephron show <id> src` also gives what is in `src backup`.
- `a.log-3-old:1:x` can be line 3 of `a.log` or line 1 of `a.log-3-old`. When the lines around it do not tell, nephron prints it
  as it is, and `nephron show <id> <file>` gives it with both files and says how many of its lines could be of another one. It does not say so when a search for `*.log`
  had one log to read, and its lines start with the names of other files.
- `git diff "$x"` tells a lock file in full only when nothing else changed. Otherwise it is cut as in `git diff`, which nephron says.
- If the file that `RIPGREP_CONFIG_PATH` names changes how `rg` prints what it finds, or nephron cannot read that file, it prints
  what `rg` found as it is.
- `nephron gain` counts a failed search as if it had succeeded: in the pipe nephron does not see the exit code.

## Against rtk

[rtk](https://github.com/rtk-ai/rtk) had the idea first. Both were given the same captured outputs:

| | nephron | rtk 1.4.0 |
|---|---|---|
| Less to read, on 311 outputs that nephron was tuned on | 36% | 28% |
| **Less to read, on 93 outputs that it was not tuned on** | **14%** | **31%** |
| Outputs among these 93 in which a fact is gone | none | 20 |
| Facts needed for the next step that are gone in the 311, of 3,083 | 4 | 235 |
| Exit codes changed | 0 | 2 |
| Added to every shell line of the agent | 1 ms | 13 ms |
| Commands known | about 25 | more than 100 |
| Systems | Linux x64 | Linux, macOS, Windows |

**The second line is the one to go by.** Those 93 were kept aside until the filters were final, and run once. They are not in this
repository, so for now it is only our word; a new set, captured from public projects, will replace the number.

rtk is shorter where nephron keeps every name: `ls -l`, `find`, `git commit` and `push`, long `git log --oneline`; and where
nephron knows nothing, as with `cargo` and `pytest`. **Take rtk** if you work in Rust, Python or Go, on a Mac, or want the
shortest output. Take nephron if a missing name costs you more than a longer list. [The comparison](docs/comparison.md) has every
number, what each tool loses, and how to run it again.

## Work on it

[CONTRIBUTING.md](CONTRIBUTING.md) has the first steps, [AGENTS.md](AGENTS.md) the rules, [bench/](bench/README.md) the
comparison.

## Licence

[Apache-2.0](LICENSE), with a [NOTICE](NOTICE). What nephron is built with, and the projects whose outputs its tests show, have
their own: [THIRD-PARTY.md](THIRD-PARTY.md).
