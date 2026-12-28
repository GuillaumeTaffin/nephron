# Contributing

```console
$ mise trust && mise exec -- just setup    # just, Clang and Blood, in your home folder: about 2 GB
$ mise exec -- just check                  # what CI runs, about two minutes
```

`just` alone lists the recipes. [AGENTS.md](AGENTS.md) holds the rules for people and agents alike.

**The most useful thing you can send is an output.** nephron is only as good as the outputs it was made with. When it hides
something you needed, or leaves something long, open an issue with the command, its output, and what you were looking for in
it. Read the output first: it may hold names, paths or secrets.

**A change to a filter** comes with a case in `tests/cases`: a folder with the command, its output as it was, the exit code, and
`facts.json`, the pieces of text that have to survive. Write the facts before the filter. Take the output from a run of
your own, in a project whose licence allows it, and name that project in `tests/sources.json`. `python3 tests/try.py dist/nephron
tests/cases/git` shows what nephron makes of each case.

**Before you write a big one**, open an issue. A filter for a command that few agents run costs everybody some start-up time and
all of us some upkeep.

nephron is written in [Blood](https://github.com/anomalyco/blood), which is young: `just skill` copies its skill for coding agents
out of the toolchain, and that is the quickest way to learn it.

What you send is under nephron's licence, [Apache-2.0](LICENSE), as its section 5 says. Nothing has to be signed.
