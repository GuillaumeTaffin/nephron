# nephron next to rtk

[rtk](https://github.com/rtk-ai/rtk) is where the idea comes from. It knows far more commands than nephron and runs on more
systems. This page compares the two on 318 captured outputs, 311 of which could be compared. One command makes the numbers again
([bench/](../bench/README.md)), and the raw results are in [RESULTS.md](../bench/results/RESULTS.md).

rtk is its Apache edition (`rtk-oss` 1.4.0). All of it was measured on 28 December 2026 on one laptop with six cores and Linux.

**Read this first.** nephron and this comparison were made by the same hands, and nephron's filters were tuned on these very
outputs. On 93 others, kept aside until the filters were final and then run once, nephron took away 14% and rtk 31%. rtk lost 65
of the 1,069 facts written down before, in 20 of these outputs, and nephron none. That is what to expect on outputs nephron has
not seen. The 93 are not in this repository, so for now it is only our word: a new set, captured from public projects, will
replace these numbers.

## In short

| | nephron | rtk |
|---|---|---|
| Less to read, 303 outputs that an agent is shown whole (645 KB) | 27.7% | 23.5% |
| Less to read, all 311 (1.0 MB) | 35.9% | 28.0% |
| **Less to read, 93 outputs that nephron was not tuned on** (154 KB) | **14%** | **31%** |
| All facts weighed alike, gone in these 93, of 1,069 | 0 | 65, in 20 outputs |
| Facts needed for the next step that are gone in the 311, of 3,083 | 4, in 2 outputs | 235, in 48 outputs |
| Facts that are sometimes useful, gone without a word | 0 | 21, in 9 outputs |
| All facts weighed alike, gone, of 3,541 | 33, in 3 outputs | 427, in 53 outputs |
| Exit codes changed | 0 | 2 |
| Shorter than the other one, in cases | 84 | 88 |
| Time added to a command that prints 30 KB | 2.0 ms, as a pipe 1.1 ms | 11.3 ms |
| Time of the hook, for every shell line | 1.0 ms | 13 ms |
| Peak memory, 30 KB and 10 MB of output | 3 and 22 MB | 11 and 80 MB |
| Size of the program | 1.0 MB | 14.4 MB |
| Commands known | about 25 | more than 100 |
| Systems | Linux x64 | Linux, macOS, Windows |

What counts as needed is written down in [grading.md](grading.md), and a script applies it. The strict count beside it does not
depend on anybody's judgement of what matters.

These are single outputs, chosen for variety. They say nothing about your day of work: agents mostly read files, which neither
tool shortens by default. `just mix ~/.claude/projects/<folder>` tells what nephron would have done in your own sessions.

## Where rtk is shorter

| Outputs | nephron | rtk | Why, and what it costs |
|---|---|---|---|
| `ls -l` | 81% | 91% | rtk writes `gain.blood  18.3K`: no date, no owner, no exact size. nephron leaves out only the owner that all share. Without one listing of 57 KB it is 20% and 66% |
| `find` | 29% | 80% | rtk shows the first paths of a long list and counts the others. nephron names them all |
| `git commit`, `add`, `push`, `fetch`, `pull`, `checkout`, `merge`, `stash`, `rebase`, … | 6% | 42% | rtk often answers `ok 5840b47`. That is enough most of the time, but see below |
| `git log --oneline` | 0% | 57% | rtk keeps the first commits. nephron leaves it alone: it is one line for each commit already |
| `cargo`, `pytest` | 0% | 53%, 72% | nephron has no filter for them |
| `wc` of many files | 0% | 41% | the same |
| `npm run lint` with warnings only | 0% | 95% | rtk ran ESLint's way of reading over an oxlint output and answered `ESLint output (JSON parse failed…)`: the five warnings are gone, and the exit code is 1 instead of 0 |
| `pnpm install` | 19% | 88% | rtk answers `ok` |

## Where nephron is shorter

| Outputs | nephron | rtk | |
|---|---|---|---|
| `vp test` | 52% | 0% | rtk knows `vitest`, but not behind `vp` |
| `vp check`, `vp lint` | 48% | 0% | the same error in ten files is said once |
| `effect-tsgo` | 61% | 0% | the same |
| `tsc` with 295 errors | 81% | 0% | the same; nephron also counts the last ones instead of naming them |
| `git diff` | 61% | 37% | both cut a diff of 64 KB; nephron keeps a part of every file |
| `git ls-files`, `fd` | 43%, 45% | 0% | names of a folder together |
| `npm`, `just`, `vp build` | 33%, 13%, 27% | 12%, 5%, 0% | |

## What each one loses

Every case has a list of facts: file names, line numbers, error texts, counts. A script looks for them in any spelling a reader
understands, and knows rtk's short forms.

- **nephron** loses 4 facts that are needed: 1 in a diff of 64 KB, 3 in 45 KB of errors from `tsc`. Without nephron an agent would
  have been shown the first 2 KB of either. The last line says what is missing, and the command in it prints it. By the strict
  count it is 33: the other 29 are lines of a lock file in a `git log -p`.
- **rtk** loses 235 that are needed, in 48 outputs: 104 are hits and files of searches, 85 are about git, 16 about `ls`. Most
  stand further down a long list, and in 19 of these outputs rtk says that something was cut. Some matter more: after a
  `git stash pop` with a conflict it answers `FAILED: git stash pop` and does not name the file, after `git add` the warning about
  line ends is gone, and so is the warning a commit hook printed.
- **Getting it back.** nephron names a command that prints the whole output, and in all 39 cases it gave back every byte. rtk's
  hint did so in 5 of 33; in the others it leads to a log that is shorter than the original, since rtk runs many commands with
  options of its own.
- **Exit codes.** `find` in a folder it may not read ends with 0 under rtk instead of 1, and the `npm run lint` above with 1
  instead of 0.

A fact that is there is not yet a fact that is read right. `python3 bench/reads.py dist/nephron` asks a small model questions
about some of these outputs, with the original and with nephron's form.

## In the shell lines of an agent

Agents write lines, not commands. 44 of them were run before and after each hook, in bash:

| | nephron | nephron, when no question is asked | rtk |
|---|---|---|---|
| Lines changed | 30 | 33 | 30 |
| Lines where another program reads something else than before | 0 | 0 | 3 |
| Rules about `git push` that still see `git push` | 8 of 8 | 8 of 8 | 0 of 8 |

- The three lines hold `git log | head -3`. rtk shortens the log before `head` takes three lines of it, nephron after. Either can
  be what one wants. No exit code differed.
- Claude Code compares permission rules with the changed line. rtk writes `rtk git push`, reads the settings files itself, and
  leaves a line alone when it finds a rule that forbids it. nephron keeps the words of the command in the line.

## Time and memory

Milliseconds for one command, the middle of 101 runs (31 for 1 MB, 11 for 10 MB), taken in turns. In brackets, what the tool adds.
`nephron pipe` is the form Claude Code gets, where the command is still started by the shell.

| `rg` printing | alone | `nephron rg` | `rg \| nephron pipe` | `rtk rg` |
|---|---|---|---|---|
| one line | 4.1 | 5.4 (+1.3) | 4.5 (+0.4) | 10.4 (+6.2) |
| 2 KB | 4.2 | 5.6 (+1.5) | 4.8 (+0.6) | 10.5 (+6.3) |
| 30 KB | 4.2 | 6.2 (+2.0) | 5.3 (+1.1) | 15.5 (+11.3) |
| 1 MB | 6.6 | 13.7 (+7.1) | 12.2 (+5.6) | 66.3 (+59.7) |
| 10 MB | 30.3 | 73.4 (+43.1) | 70.4 (+40.1) | 533.1 (+502.8) |

Neither can be felt next to a model that thinks for seconds.

## What this does not show

- A token is taken to be 4 bytes for both; `o200k_base` is counted beside it. No tokenizer of Claude can be had offline.
- rtk has much that was not looked at: pipelines, its proxy, `rtk gain` with its history, project filters, and the commands of
  other languages. Whoever works in Go, Ruby or on a Mac should take rtk.
- One machine, one day, one version of each.
- That a fact is still there does not mean that an agent reads it right, and a short output saves nothing if the agent asks again.
