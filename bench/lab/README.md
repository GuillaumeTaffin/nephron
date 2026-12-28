# The folders behind the captured cases

Every output in `tests/cases` came from a command that ran in one of these folders. With these scripts you can make them again.

```console
$ bench/lab/build.sh ~/nephron-lab                                    # an empty folder; some minutes, about 2.5 GB
$ python3 bench/lab/states.py ~/nephron-lab git/push-rejected /tmp/s  # one case: prints {"cwd": …, "env": …}
```

| Part | Families | What it needs |
|---|---|---|
| [folders/](folders/README.md) | git, search, ls, find, fd, tree, cat, wc, curl | git, python3, GNU tools; pnpm for three cases. Public projects at fixed commits, and small folders |
| [builds/](builds/README.md) | vptest, vplint, tsc, build, just, pnpm, playwright, npm, node, blood, cargo, pytest, ps, docker | node, pnpm, just, cargo, python3 and Blood. Projects made for these tests |

Each part has a `build.sh` and a `states.py` of its own; those here call both. `build.sh` needs the network. `states.py` works
offline, puts up a copy, and leaves the lab as it was.
