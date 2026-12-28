# Contributing

```console
$ mise trust && mise exec -- just setup    # just, Clang and Blood, in your home folder: about 2 GB
$ mise exec -- just check                  # all the checks, about two minutes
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

**Commit messages** follow [Conventional Commits](https://www.conventionalcommits.org): `just setup` puts a hook that checks them,
and `just verify` checks them again. A pull request becomes one commit, with its title as the message. Write them for the people who read the changelog, which is made from them.

| Message | Version, before 1.0 |
|---|---|
| `fix: ...` | 0.1.0 → 0.1.1 |
| `feat: ...` | 0.1.0 → 0.2.0 |
| `feat!: ...`, `fix!: ...` or a `BREAKING CHANGE:` footer | 0.1.0 → 0.2.0 |

**The checks are in the justfile**, not on a server. `main` takes a pull request when its last commit carries the mark `verified`,
which `just verify` writes after `just check` passed on that very commit, on top of the newest `main`. Only maintainers can write
it: from a fork, open the pull request, GitHub runs `just check` on it, and a maintainer does the rest.

**Releases** are made by [release-please](https://github.com/googleapis/release-please). It keeps a pull request open with the
next version and its changelog. Merging it builds the program, runs all the checks, and publishes the release.

nephron is written in [Blood](https://github.com/anomalyco/blood), which is young: `just skill` copies its skill for coding agents
out of the toolchain, and that is the quickest way to learn it.

What you send is under nephron's licence, [Apache-2.0](LICENSE), as its section 5 says. Nothing has to be signed.
