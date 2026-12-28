# The folders behind the captured cases

The cases of git, search, ls, find, fd, tree, cat, wc and curl ran in these folders. With these scripts you can make them again.

    bash bench/lab/folders/build.sh /tmp/lab                                  # an empty folder; about 15 seconds, 340 MB
    python3 bench/lab/folders/states.py /tmp/lab git/push-rejected /tmp/s     # one case: prints {"cwd": …, "env": …}
    python3 bench/lab/folders/capture.py /tmp/lab /tmp/cases git search/rg-l-files

`build.sh` needs git, python3, GNU tools and the network. `pnpm` (10 or later, with node) is needed for three cases only:
`ls/large-pnpm-store`, `find/with-node-modules` and `cat/minified-js`. `states.py` and `capture.py` work offline (the curl commands
themselves do not, but for `curl/refused`). The commands need `rg`, `fd` and `tree`; other versions may word an error differently.

- `cases.py`: each case, its command, and what is done to the folder before. `states.sh` and `clock.sh` hold the words it uses.
- `rewrite.py`: gives the history of a public project made-up authors, and takes the names of people out of the messages.
- `shop.sh`, `own.sh`, `log.py`: the small folders made for these tests. Dates are fixed, so the hashes are always the same.

`states.py` copies the folder for git cases. The other commands only read, so they run in the lab itself. In the captures the folder of
the state is written `/work/g/w`, the lab `/work`, and the user `adaex`: `neutral` in `capture.py` does it.

## What is not the same on another machine, or in another run

The lab was built twice and every case run again. All gave the same `merged`, but for:

- Dates, owner, sizes of folders, and the order of equal times: `ls/la-root`, `ls/la-small`, `ls/la-medium-src`, `ls/la-several`,
  `ls/l-medium`, `ls/lt-head`, `ls/la-large-logs`, `ls/la-spaces-links`, `ls/R-permission-denied`; also inode numbers in `find/ls-size`.
- The order of files, as rg searches with several threads: every `search/rg-*` over more than one file. The lines are the same.
- The order of files in `find/*` and `fd/*`, which depends on the disk. It was the same here.
- Times that are measured: the last two lines of `search/rg-json-stats`, and `curl/progress`.
- What a server says: `curl/head`, `curl/small-page`, `curl/progress`, `curl/json-404`, `curl/json-api`.
- As root, `find/permission` and `ls/R-permission-denied` have no error.
