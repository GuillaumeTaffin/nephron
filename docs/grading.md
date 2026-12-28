# What an agent needs from an output

Every captured output in `tests/cases` has a list of facts: pieces of its text that an agent may look for. At first they all had
the same weight, so the date of a file in `ls -l` counted like a failing test. That count is strict and simple, and it is kept: it
is called **strict** everywhere. Beside it, each fact now has a grade. This page is the rule and
[tests/grades.py](../tests/grades.py) applies it. It was written, attacked by a model of another family that was told to find
where it lets too much go, and corrected, before any filter was changed because of it.
[What came of that](#what-the-challenge-changed) is at the end.

| Grade | Meaning | What a filter may do |
|---|---|---|
| **needed** | Without it the next step goes wrong, or costs another command | It stays |
| **sometimes** | Some next steps want it, most do not | It may go, if the output says so and one command that changes nothing gives it back |
| **noise** | No next step wants it | It may go, and need not be told |

Four rules come before all others.

1. **What the options ask for is needed.** `ls -lt` asks for the order and the times, `ls -lS` for the sizes, `git log -5` for
   five commits, `rg -A 5` for five lines more, `git show --stat` for the numbers, `git branch -v` for the hashes. The one
   exception is `-l` in `ls -l`: see below.
2. **What went wrong is needed**: errors, warnings, conflicts, refusals, failing tests with their reason and their place, what a
   hook printed when it complained, an exit code that is not 0. The same text a second time is noise, once it is said how often it
   came and where.
3. **What changed is needed, however much it is**: each file of a status, a stat, a commit, with what happened to it; each branch
   that moved; each place with an error. Files that a program writes (lock files, `*.min.js`) are the exception: their changed
   lines are useful sometimes, unless the command names the file.
4. **A long inventory is asked for its shape.** `ls`, `find`, `fd`, `tree`, `git ls-files` and `rg --files` list what is there. Up
   to 60 entries each one is needed. In a longer list the number of entries in each folder is needed, and each single name is
   useful sometimes: who looks for one name searches for it. 60 is a judgement. No measurement says that it should not be 40 or
   100.

## By command

| Command | The next step | Needed | Sometimes | Noise |
|---|---|---|---|---|
| `git status` | add, commit, look at a change, solve a conflict | branch, ahead and behind, detached or not; each file with its state, staged and not staged apart; that nothing is changed; a merge, rebase or cherry-pick under way, at which commit | | the hints on which command to use |
| `git log` | show one commit, or say what happened | hash and subject of each commit asked for: by a number, a range or a path; else of the first 30. In a graph the parents. Tags and branches on them. What a message says after `BREAKING CHANGE` | author, date, body, `Merge:`, the commits after the 30th | the hash beyond its first 10 letters |
| `git show` | understand this one commit | hash, subject, body, each changed line with its sign, file and place, the message of a tag | author, date, `Merge:`, unchanged lines around a change | `index` lines, the same path three times |
| `git diff` | judge or continue the change | each changed line with its sign, its file, its place and the function it is in; renames, modes, binary files that changed; both sides of a conflict | unchanged lines around a change | `index` lines, the same path three times |
| `git diff --stat`, `--name-status` | open some of the files | every file with its number or letter, the totals | | the bars |
| `git commit` | push, or go on | hash, branch, subject, how many files; files made, removed or renamed; what a hook warned of | insertions and deletions | "all checks passed", the date of an amended commit |
| `git push` | tell where it is, open a pull request | what went where, that a branch is new, what it tracks, the link that the server gives, why it was refused, with the server's words | the command that a refusal suggests | counting, compressing, writing objects |
| `git fetch`, `pull`, `merge`, `rebase`, `cherry-pick` | look at what came | which branches moved, from and to which hash; conflicts and their files; each file that changed, how many | the numbers for each file, "Fast-forward" | "Merge made by the 'ort' strategy", advice on how to end a conflict |
| `git checkout`, `switch`, `reset`, `stash` | work there | the branch or commit one is on now, that it is detached, ahead or behind, files that stop it, what was kept or restored | the subject of that commit | the advice on a detached HEAD |
| `git branch`, `worktree`, `tag`, `stash list`, `remote`, `blame` | take one of them | each name, the current one, where it is, "gone", ahead and behind, "locked"; hash and subject where asked for | hash and subject where not | |
| `ls`, `ls -l` | open a file | each name, what is a folder, what can be run, where a link goes; an owner that differs from the others | size, date, mode, the owner that all share | link counts, `total`, `.` and `..` |
| `find`, `fd`, `git ls-files`, `rg --files`, `rg -l`, `tree` | open a file | each path, by rule 4; the totals | | drawing of the tree |
| `rg`, `grep` | open a place, or change all of them | up to 100 hits: each with file, line and text, and the lines of context that were asked for. Beyond: each file with its number of hits, and the first hit of each | the further hits | |
| `wc` | say how much | every number with its name, the total | | |
| Tests: `vitest`, `vp test`, `playwright`, `pytest`, `cargo test`, `node --test`, `blood test` | mend what fails | how many passed, failed, were skipped or not even run; for a failure its name, reason, expected and received value, file and line; what a failing test printed | the lines of code around it, stack lines inside libraries, what passing tests printed, how long all took, names of passed tests when some were picked by name | names of passed tests, times of each, versions, banners |
| Checkers: `tsc`, `effect-tsgo`, `oxlint`, `eslint`, `cargo check`, `clippy`, `blood check` | mend each error | each error and warning: file, line, column, code, text, and the second place that it points at | the drawing of the code, "help" lines | times, thread counts |
| Builds: `vp build`, `cargo build`, `just` | go on, or mend it | that it worked, errors, warnings; what a recipe printed itself | names and sizes of what was built | progress, "Compiling x", "transforming", unless that is the last thing said |
| Installs: `npm`, `pnpm` | go on | that it worked, how many packages, errors, warnings, holes that were found, peer conflicts, scripts that were not run | versions of what was added | progress, funding, an update of the tool itself |
| Files, `curl`, `node`, `python3`, `ps`, `docker` | read it | all of it | | |

`ls -l` is the one place where an option is not taken at its word. Agents type `ls -la` where a person types `ls`, to see what is
there. Whoever wants the date or the mode of a file does want it, so they are useful sometimes, and what was left out is said.
With `-t`, `-S`, `-h`, `-i`, `-n` or `-s` somebody asked for more, and gets it.

## How it is counted

A script finds the lines a fact stands in and grades them by this table. A fact that stands in several lines gets the highest
grade of them. Where the script is not sure, the fact is needed. `facts.json` can overrule it for one fact, with a reason.

For every output the comparison then says, for nephron and for rtk alike: strict facts lost; needed facts lost; and facts useful
sometimes that are gone **without a word**. The last is what neither tool should do.

**What this count cannot show.** It looks for words, not for what they say together. An output in which every `+` is a `-` would
lose no fact. So "no needed fact lost" is not "the agent knows what happened", and nothing here claims so.
[tests/relations.py](../tests/relations.py) looks at that: it reads nephron's short form back, and compares which line was added
to which file, which file is staged, which hit is in which file at which line.

## What the challenge changed

The first version of this page let more go. It was corrected where the challenger showed a scene in which an agent goes wrong:

- Changed files had fallen under the rule of 60 entries. They are needed now, all of them: rule 3 is new.
- Errors in more than 60 places could be counted by file. Every place is needed now.
- Deprecated packages, `BREAKING CHANGE`, "working tree clean", ahead and behind after a switch, the message of a tag, the second
  place of an error, the link after a push: all needed now.
- Merge parents, the owner that all files share, the time of a test run and the date of a file were noise in places, and may no
  longer go without a word.
- The script had 20 grades that did not follow the page.

It was not followed in three things. It wanted every name of a long inventory and every hit of a long search to be needed, since
some task may want all of them: an agent that wants all of them can get them with one more command, and most do not. And it wanted
the mode, owner and date in every `ls -l`, for the same reason.
