# Comparing nephron with rtk

Needs Linux x86-64, Python 3.10, git, jq, and the two programs, wherever they are. `rg` is used when it is there, `grep` when
not. No other library, and no network: the runner forbids it to itself and to all it starts. From a clean clone:

```console
$ python3 bench/run.py --nephron dist/nephron --rtk ~/rtk/rtk --cases tests/cases --out bench/results
$ python3 bench/run.py --nephron dist/nephron --rtk ~/rtk/rtk --cases tests/cases --out bench/results --only time
```

It takes some two minutes. `just compare ~/rtk/rtk` builds nephron and does the first.

rtk is the Apache edition (`rtk-oss`), from its [release 1.4.0](https://github.com/rtk-ai/rtk/releases/tag/v1.4.0). It
runs with `RTK_TELEMETRY_DISABLED=1` and a home of its own. With `--full` the default edition is measured too, for its size and
start-up only.

| Part | What it does | Writes |
|---|---|---|
| `quality` | each captured command, raw, through nephron and through rtk: size, exit code, facts lost, whether the hint gives the output back | `quality.json` |
| `time` | start-up, the hook, and `rg` on five sizes of output: 101, 31 or 11 runs each, the bare command, nephron and rtk in turns, with medians, quartiles and the load of the machine beside each series. A series with a wide spread is run again, up to three times, and all of them are shown | `time.json` |
| `memory` | the highest memory of each process over 7 runs, and the size of the programs | `memory.json` |
| `hook` | 44 shell lines before and after each hook: exit code, what other programs read, files written, whether a rule about `git push` still sees it | `hook.json` |

`RESULTS.md` is written from these files. [What came out](../docs/comparison.md) is discussed apart.

## Cases that have to run live

A stand-in for the real program gives the captured output, but only when it is asked for exactly the captured command. rtk often
runs a command with other options, or runs another one. Such a case has to run for real, in the folder it was captured in:

```console
$ bench/lab/build.sh ~/nephron-lab                 # public repositories at fixed commits, and small ones. Needs the network
$ python3 bench/run.py … --lab ~/nephron-lab
```

What such a case needs is in [lab/](lab/README.md): its tools have to be on PATH. Without `--lab` they are left out, and
`RESULTS.md` says how many. That would flatter neither tool, but it leaves out most of the outputs that rtk shortens best, so do
not judge by it.

## How a case is compared

- A case is a real command with its output, its exit code, and the facts in it, listed by hand or by a script **before** any
  filter was run on it: file names, line numbers, error texts, counts. [tests/sources.json](../tests/sources.json) says where each
  one comes from.
- Facts are counted in two ways. The **strict** count weighs all of them alike. The other grades them: **needed** for the next
  step, useful **sometimes**, or **noise**. The rule for it is in [docs/grading.md](../docs/grading.md), and a script applies it.
  A fact that is useful sometimes and gone counts only when the output does not say that anything was left out.
- A fact counts as kept in any spelling a reader understands: `src/{a.ts,b.ts}` holds `src/a.ts`, and rtk's own short
  forms are read the same way ([shorthand.py](shorthand.py)).
- Each tool runs the line that its own hook writes for that command.

## What it does not show

- The captured commands are chosen for variety, not by how often agents run them. [mix.py](mix.py) measures your own days of work,
  from the sessions that Claude Code keeps: `just mix ~/.claude/projects/<folder>`. It prints only sums and names of programs.
- That a fact is still there does not prove that it still stands next to the right file. The tests of nephron do more there.
- Tokens are bytes / 4 for both. With [tiktoken](https://github.com/openai/tiktoken) installed and its `o200k_base` in
  `TIKTOKEN_CACHE_DIR`, they are counted too. No tokenizer of Claude can be had offline.
- A short output is no saving if the agent asks again, or reads it wrong. The next part looks at the second.

## Does an agent read the short form right?

```console
$ python3 bench/reads.py dist/nephron --runs 3
```

This asks a small model questions about captured outputs, once with the original and once with what nephron makes of it, and
compares the answers with the truth. It needs `claude`, signed in, and sends those captured outputs to it.
