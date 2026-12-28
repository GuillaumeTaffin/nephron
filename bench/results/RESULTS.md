# nephron and rtk OSS

2026-12-28 UTC · Linux x64, 12 logical CPUs · nephron 0.1.0 (`66c43042f77d`), rtk 1.4.0 (`faf20ef02acf`)

Quality started at load 0.77 / 0.90 / 1.20.

Time started at load 1.45 / 1.06 / 1.22.

Memory started at load 1.20 / 0.99 / 1.20.

Hook started at load 1.19 / 0.99 / 1.20.

rtk is the Apache edition. Full edition measurements cover size and startup only. See README.md for fixture and scoring limits.

## At a glance


| Tool | Total bytes | Bytes / 4 | Tokens (o200k) | Saved by volume | Lost, strict count | Needed, lost | Sometimes, gone unsaid | Changed exits | Longer Claude view |
|---|---|---|---|---|---|---|---|---|---|
| raw | 1,003,637 | 250,909 | 311,283 | 0.0% | 0 | 0 | 0 | 0 | 0 |
| nephron | 643,441 | 160,860 | 193,231 | 35.9% | 33 | 4 | 0 | 0 | 3 |
| rtk | 722,731 | 180,682 | 217,738 | 28.0% | 427 | 235 | 21 | 2 | 23 |

Large outputs dominate byte totals. The output section below gives per-family medians and the full list of trade-offs.

### Outputs an agent is shown whole

303 cases. Claude Code shows a preview of any longer output, so what is saved there counts for less.

| Family | Runs | Raw B | nephron saved | rtk saved | nephron lost | rtk lost |
|---|---|---|---|---|---|---|
| git | 98 | 175,472 | 29.4% | 18.8% | 0 in 0 | 60 in 22 |
| search | 30 | 157,479 | 32.4% | 29.3% | 0 in 0 | 57 in 6 |
| cat | 8 | 57,535 | 0.0% | -0.0% | 0 in 0 | 0 in 0 |
| ls | 20 | 46,672 | 51.6% | 76.3% | 0 in 0 | 16 in 3 |
| vptest | 17 | 38,096 | 51.6% | 0.0% | 0 in 0 | 0 in 0 |
| find | 7 | 28,875 | 29.3% | 80.3% | 0 in 0 | 4 in 1 |
| tree | 4 | 24,204 | 0.0% | 0.3% | 0 in 0 | 3 in 3 |
| blood | 30 | 16,967 | 9.4% | 9.1% | 0 in 0 | 0 in 0 |
| playwright | 9 | 15,940 | 5.6% | 0.9% | 0 in 0 | 1 in 1 |
| just | 14 | 15,244 | 13.3% | 4.5% | 0 in 0 | 5 in 2 |
| npm | 15 | 12,601 | 32.5% | 11.8% | 0 in 0 | 6 in 1 |
| vplint | 8 | 12,212 | 48.3% | 0.0% | 0 in 0 | 0 in 0 |
| cargo | 9 | 8,501 | 0.0% | 52.7% | 0 in 0 | 4 in 2 |
| tsc | 5 | 7,172 | 71.9% | -1.9% | 0 in 0 | 0 in 0 |
| fd | 4 | 6,360 | 44.5% | 0.0% | 0 in 0 | 0 in 0 |
| pytest | 8 | 5,605 | 0.0% | 72.0% | 0 in 0 | 5 in 3 |
| pnpm | 5 | 5,101 | 2.6% | 11.9% | 0 in 0 | 2 in 1 |
| build | 2 | 4,904 | 27.4% | 0.0% | 0 in 0 | 0 in 0 |
| node | 5 | 3,608 | 0.0% | 0.0% | 0 in 0 | 0 in 0 |
| wc | 3 | 2,230 | 0.0% | 40.8% | 0 in 0 | 0 in 0 |
| docker | 1 | 40 | 0.0% | 0.0% | 0 in 0 | 0 in 0 |
| ps | 1 | 16 | 0.0% | 0.0% | 0 in 0 | 0 in 0 |
| All | 303 | 644,834 | 27.7% | 23.5% | 0 in 0 | 163 in 45 |

Saved is by volume. Lost counts the needed facts that are gone, and in how many cases.

### Facts missing from nephron or exit changes

| Case | nephron lost (strict / needed / unsaid) | rtk lost | nephron cut signaled | Exit raw / nephron / rtk | Original command |
|---|---|---|---|---|---|
| git/diff-very-large | 1 / 1 / 0 | 18 / 25 / 0 | yes | 0 / 0 / 0 | `git diff HEAD~12 HEAD -- apps` |
| git/log-p | 29 / 0 / 0 | 0 / 0 / 0 | yes | 0 / 0 / 0 | `git log -p -2` |
| tsc/tsc-many-errors | 3 / 3 / 0 | 0 / 0 / 0 | yes | 2 / 2 / 2 | `pnpm exec tsc --noEmit -p packages/port` |

## Wall time

Milliseconds, median [Q1, Q3]. The last number in each cell is the difference from the raw median. All rounds are shown, including repeats under contention. Load is the one-minute average at the start and end.

| Series | Raw B | Runs | Load | Raw | nephron | nephron pipe | rtk OSS | rtk full |
|---|---|---|---|---|---|---|---|---|
| version | – | 101 | 1.5 → 1.5 | – | 0.76 [0.75, 0.78] | – | 1.69 [1.66, 1.72] | – |
| hook | – | 101 | 1.5 → 1.5 | – | 1.00 [0.93, 1.05] | – | 13.15 [13.05, 13.24] | – |
| one line | 101 | 101 | 1.5 → 1.5 | 4.14 [4.07, 4.89] | 5.39 [5.22, 6.11] +1.25 | 4.51 [4.37, 5.24] +0.36 | 10.37 [10.11, 10.96] +6.23 | – |
| 2 KB | 2031 | 101 | 1.5 → 1.7 | 4.16 [4.08, 4.84] | 5.63 [5.51, 6.40] +1.47 | 4.76 [4.67, 5.49] +0.60 | 10.47 [10.13, 10.95] +6.32 | – |
| 30 KB | 30071 | 101 | 1.7 → 1.8 | 4.21 [4.09, 5.00] | 6.23 [6.05, 6.75] +2.02 | 5.34 [5.17, 5.85] +1.12 | 15.47 [14.72, 16.13] +11.26 | – |
| 1 MB | 1000101 | 31 | 1.8 → 1.8 | 6.61 [6.40, 7.35] | 13.72 [13.13, 14.06] +7.11 | 12.15 [11.95, 12.87] +5.55 | 66.33 [66.04, 66.93] +59.72 | – |
| 10 MB | 10000014 | 11 | 1.8 → 2.2 | 30.29 [27.37, 30.62] | 73.38 [71.75, 74.78] +43.09 | 70.36 [69.57, 73.01] +40.07 | 533.05 [525.12, 539.32] +502.76 | – |

## Binary sizes and peak memory

| Tool | Shipped B | Stripped B |
|---|---|---|
| nephron | 1043632 | 1043376 |
| rtk | 14431096 | 14431096 |

Maximum observed VmHWM in KiB over seven runs per size. Each column tracks only the named process. Sampling can miss the final allocation.

| Series | Raw B | Runs | Load | Raw | nephron | nephron pipe | rtk OSS | rtk full |
|---|---|---|---|---|---|---|---|---|
| one line | 101 | 7 | 1.2 → 1.2 | 7,188 | 2,864 | 2,788 | 10,352 | – |
| 2 KB | 2031 | 7 | 1.2 → 1.2 | 7,148 | 2,980 | 2,856 | 10,404 | – |
| 30 KB | 30071 | 7 | 1.2 → 1.2 | 7,200 | 3,056 | 3,024 | 11,156 | – |
| 1 MB | 1000101 | 7 | 1.2 → 1.2 | 8,052 | 4,920 | 4,892 | 18,648 | – |
| 10 MB | 10000014 | 7 | 1.2 → 1.2 | 16,848 | 22,512 | 22,444 | 82,352 | – |

## Claude hooks

Bash trials compare exit status, consumer inputs, branch markers and redirected files. Visibility estimates whether the literal git push command still matches a deny rule after rewriting. No live agent ran.

| Mode | Lines | Changed | Different result | Lost fields | Push visible |
|---|---|---|---|---|---|
| nephron | 44 | 30 | 0 | 0 | 8/8 |
| bypass | 44 | 33 | 0 | 0 | 8/8 |
| rtk | 44 | 30 | 3 | 0 | 0/8 |

rtk changed the observed result of `git status && git log | head -3`, `git log | head -3; git status`, `git log | head -3; git status; git push`.

## Output and facts

311 comparable cases, 114 live, 197 replays and 7 exclusions. The raw rtk column counts proposals left unchanged or absent. Byte counts and percentage savings are separate medians across commands. An empty baseline counts as 0% saving. Lost: strict count / needed facts / useful sometimes and gone without a word (see docs/grading.md).

| Family | Runs | Raw rtk | Raw B | nephron B | rtk B | nephron saved | rtk saved | nephron lost | rtk lost |
|---|---|---|---|---|---|---|---|---|---|
| blood | 30 | 24 | 319.5 | 319.5 | 319.5 | 0% | 0% | 0 / 0 / 0 | 0 / 0 / 0 |
| build | 2 | 0 | 2,452 | 1,779.5 | 2,452 | 30.7% | 0% | 0 / 0 / 0 | 0 / 0 / 0 |
| cargo | 9 | 1 | 791 | 791 | 386 | 0% | 18.9% | 0 / 0 / 0 | 0 / 4 / 1 |
| cat | 10 | 1 | 3,415.5 | 3,415.5 | 3,415.5 | 0% | 0% | 0 / 0 / 0 | 0 / 0 / 0 |
| docker | 1 | 0 | 40 | 40 | 40 | 0% | 0% | 0 / 0 / 0 | 0 / 0 / 0 |
| fd | 4 | 4 | 321.5 | 234.5 | 321.5 | 23.2% | 0% | 0 / 0 / 0 | 0 / 0 / 0 |
| find | 7 | 0 | 511 | 511 | 511 | 0% | 44.1% | 0 / 0 / 0 | 117 / 4 / 0 |
| git | 99 | 19 | 227 | 207 | 148 | 0% | 0% | 30 / 1 / 0 | 72 / 85 / 6 |
| just | 14 | 0 | 347.5 | 275.5 | 345 | 0% | 0% | 0 / 0 / 0 | 3 / 5 / 0 |
| ls | 21 | 0 | 574 | 462 | 446 | 0% | 41.8% | 0 / 0 / 0 | 149 / 16 / 12 |
| node | 5 | 5 | 871 | 871 | 871 | 0% | 0% | 0 / 0 / 0 | 0 / 0 / 0 |
| npm | 15 | 12 | 502 | 502 | 388 | 0% | 0% | 0 / 0 / 0 | 6 / 6 / 0 |
| playwright | 10 | 8 | 1,453.5 | 1,453.5 | 1,453.5 | 0% | 0% | 0 / 0 / 0 | 1 / 1 / 0 |
| pnpm | 5 | 0 | 561 | 430 | 88 | 0% | 0% | 0 / 0 / 0 | 2 / 2 / 2 |
| ps | 1 | 0 | 16 | 16 | 16 | 0% | 0% | 0 / 0 / 0 | 0 / 0 / 0 |
| pytest | 8 | 1 | 626 | 626 | 114 | 0% | 76% | 0 / 0 / 0 | 3 / 5 / 0 |
| search | 32 | 0 | 2,279 | 1,881 | 1,972.5 | 26.5% | 0% | 0 / 0 / 0 | 71 / 104 / 0 |
| tree | 4 | 0 | 1,303.5 | 1,303.5 | 1,278 | 0% | 0.7% | 0 / 0 / 0 | 3 / 3 / 0 |
| tsc | 6 | 0 | 325.5 | 325.5 | 379 | 0% | -0.2% | 3 / 3 / 0 | 0 / 0 / 0 |
| vplint | 8 | 0 | 193.5 | 193.5 | 193.5 | 0% | 0% | 0 / 0 / 0 | 0 / 0 / 0 |
| vptest | 17 | 0 | 1,516 | 1,154 | 1,516 | 35.6% | 0% | 0 / 0 / 0 | 0 / 0 / 0 |
| wc | 3 | 0 | 63 | 63 | 58 | 0% | 36.4% | 0 / 0 / 0 | 0 / 0 / 0 |
| All | 311 | 75 | 495 | 430 | 353 | 0% | 0% | 33 / 4 / 0 | 427 / 235 / 21 |

3,541 facts in the strict count and 382 optional ones. A repeated fact counts each time it was annotated. By their grade: 3,083 needed, 810 useful sometimes, 20 noise.
The Claude estimate keeps a 2 KiB preview over 30,000 characters on success and about 10,000 characters of head and tail on failure. It excludes notices added by the agent and any later retrieval.

| Tool | Total B | B / 4 tokens | Changed exits | Cases losing must | Cut signals | Claude clips | Visible B | Visible must lost |
|---|---|---|---|---|---|---|---|---|
| raw | 1,003,637 | 250,909.25 | 0 | 0 | 0 | 8 | 677,596 | 149 |
| nephron | 643,441 | 160,860.25 | 0 | 3 | 39 | 3 | 531,239 | 71 |
| rtk | 722,731 | 180,682.75 | 2 | 53 | 36 | 4 | 575,475 | 503 |

Of 39 nephron recovery hints, 39 returned success and 39 reproduced the raw output byte for byte.

Of 45 rtk recovery hints, 43 returned success and 5 reproduced the raw output byte for byte. Of 43 recall hints tested with `--full`, 5 matched.

The comparison below lists independent disadvantages. A command can appear on both sides when a smaller output loses more facts. A larger output alone does not imply worse fidelity.
### Where nephron did worse than rtk

| Case | Extra losses, changed exit or extra bytes |
|---|---|
| blood/workspace-just-check | 722 B |
| blood/workspace-just-list | 19 B |
| cargo/build-errors | 142 B |
| cargo/build-ok | 16 B |
| cargo/build-warnings | 174 B |
| cargo/check-borrow | 142 B |
| cargo/clippy | 2,474 B |
| cargo/test-failure | 392 B |
| cargo/test-green | 748 B |
| cargo/test-panic | 394 B |
| find/large | 7,787 B |
| find/missing-path | 4 B |
| find/permission | 57 B |
| find/with-node-modules | 6,893 B |
| git/add-crlf-warning | 267 B |
| git/branch-a | 151 B |
| git/checkout-blocked | 69 B |
| git/checkout-detached | 582 B |
| git/commit-amend | 69 B |
| git/commit-hook-output | 158 B |
| git/commit-many-files | 1,569 B |
| git/commit-ok | 171 B |
| git/diff-large-range | 1,409 B |
| git/fetch-news | 107 B |
| git/log-default | 319 B |
| git/log-default-long | 4,176 B |
| git/log-default-n5-long-bodies | 122 B |
| git/log-graph-all | 77 B |
| git/log-merges-graph | 428 B |
| git/log-oneline-all | 6,818 B |
| git/log-p | 29 strict |
| git/pull-fast-forward | 237 B |
| git/pull-up-to-date | 4 B |
| git/push-no-upstream | 3 B |
| git/show-commit | 43 B |
| git/show-large | 619 B |
| git/show-merge | 69 B |
| git/stash-list | 40 B |
| git/stash-pop-conflict | 340 B |
| git/stash-push | 80 B |
| git/status-ahead-behind | 158 B |
| git/status-cherry-pick | 380 B |
| git/status-clean | 18 B |
| git/status-detached | 161 B |
| git/status-many | 208 B |
| git/status-merge-conflict | 225 B |
| git/status-not-a-repo | 48 B |
| git/status-rebase-conflict | 679 B |
| git/status-sb-ahead-behind | 1 B |
| git/status-short-many | 1 B |
| git/status-untracked-only | 76 B |
| git/worktree-add | 94 B |
| git/worktree-list | 13 B |
| just/check-failures | 284 B |
| just/fix-errors-left | 114 B |
| just/list | 23 B |
| ls/R-src | 527 B |
| ls/l-medium | 1,634 B |
| ls/la-medium-src | 2,983 B |
| ls/la-root | 697 B |
| ls/la-several | 1,163 B |
| ls/la-small | 202 B |
| ls/la-spaces-links | 366 B |
| ls/large-pnpm-store | 3,823 B |
| ls/lt-head | 231 B |
| ls/medium | 587 B |
| ls/several-folders | 16 B |
| npm/run-lint-warnings | 1,482 B |
| pnpm/install-fresh | 349 B |
| pnpm/install-up-to-date | 128 B |
| pytest/collection-error | 888 B |
| pytest/failures | 961 B |
| pytest/fixture-error-and-output | 742 B |
| pytest/green | 345 B |
| pytest/green-q | 72 B |
| pytest/none-selected | 295 B |
| pytest/warnings | 731 B |
| search/grep-binary-match | 38 B |
| search/grep-n-one-file | 896 B |
| search/grep-rn-include | 4,438 B |
| search/rg-alternation-defs | 6,139 B |
| search/rg-long-lines-lockfile | 6,025 B |
| search/rg-n-hundreds | 1,461 B |
| tree/L2 | 26 B |
| tree/large | 27 B |
| tree/package | 25 B |
| tsc/tsc-many-errors | 3 strict, 3 needed |
| wc/l-many | 896 B |
| wc/missing | 5 B |
| wc/one | 8 B |

### Where rtk did worse than nephron

| Case | Extra losses, changed exit or extra bytes |
|---|---|
| blood/workspace-lint-advice | 795 B |
| build/vp-build-page | 159 B |
| build/vp-build-syntax-error | 1,186 B |
| cargo/build-errors | 1 needed |
| cargo/clippy | 3 needed, 1 unsaid |
| cat/missing | 13 B |
| fd/ext-ts | 174 B |
| fd/many | 2,654 B |
| find/large | 53 strict |
| find/name-ts | 5 B |
| find/permission | exit, 4 strict, 4 needed |
| find/with-node-modules | 60 strict |
| git/add-crlf-warning | 4 strict, 4 needed |
| git/add-ignored | 17 B |
| git/add-pathspec-error | 17 B |
| git/add-silent | 52 B |
| git/branch-delete-refused | 40 B |
| git/checkout-blocked | 1 needed |
| git/checkout-detached | 1 strict, 1 unsaid |
| git/commit-amend | 1 strict, 2 needed |
| git/commit-hook-output | 3 strict, 3 needed |
| git/commit-many-files | 3 strict, 4 needed, 2 unsaid |
| git/commit-ok | 2 strict, 5 needed |
| git/diff-cached | 1 strict, 1 needed, 51 B |
| git/diff-conflict | 37 B |
| git/diff-empty | 1 B |
| git/diff-lockfile | 11,948 B |
| git/diff-rename-mode-binary | 1 strict, 1 needed, 34 B |
| git/diff-several | 1 strict, 1 needed, 43 B |
| git/diff-small | 56 B |
| git/diff-stat | 69 B |
| git/diff-stat-large | 3,011 B |
| git/diff-very-large | 17 strict, 24 needed, 14,390 B |
| git/diff-whitespace | 1 strict, 1 needed, 37 B |
| git/fetch-news | 5 strict, 5 needed |
| git/fetch-nothing | 11 B |
| git/log-default | 6 strict, 6 needed |
| git/log-empty-range | 1 B |
| git/log-graph-all | 4 strict, 4 needed |
| git/log-oneline-all | 1 strict, 1 needed |
| git/log-p | 12,071 B |
| git/log-stat | 304 B |
| git/ls-files-large | 8,493 B |
| git/pull-conflict | 19 B |
| git/pull-divergent-refused | 18 B |
| git/pull-fast-forward | 5 strict, 5 needed, 1 unsaid |
| git/push-new-branch | 20 B |
| git/push-ok | 8 B |
| git/push-up-to-date | 16 B |
| git/show-large | 2 strict, 2 needed |
| git/show-merge | 2 strict, 2 unsaid |
| git/show-stat | 63 B |
| git/stash-list | 1 strict, 1 needed |
| git/stash-pop-conflict | 3 strict, 3 needed |
| git/stash-push | 1 strict, 2 needed |
| git/status-cherry-pick | 1 strict, 1 needed |
| git/status-large | 2,095 B |
| git/status-rebase-conflict | 3 strict, 5 needed |
| git/worktree-add | 2 strict, 2 needed |
| git/worktree-add-error | 55 B |
| just/build | 159 B |
| just/build-fails | 1,186 B |
| just/check-failures | 1 strict, 2 needed |
| just/fix-errors-left | 2 strict, 3 needed |
| just/test-green | 139 B |
| just/test-one-failure | 268 B |
| ls/R-src | 25 strict, 8 needed |
| ls/l-medium | 12 strict |
| ls/la-large-logs | 2 strict, 620 B |
| ls/la-medium-src | 26 strict |
| ls/la-root | 6 unsaid |
| ls/la-several | 3 strict, 3 needed |
| ls/la-spaces-links | 6 unsaid |
| ls/large-pnpm-store | 47 strict |
| ls/medium | 26 strict |
| ls/several-folders | 5 strict, 5 needed |
| ls/small | 1 B |
| ls/very-large-lines | 3 strict, 718 B |
| npm/ci-out-of-sync | 3,576 B |
| npm/run-lint-warnings | exit, 6 strict, 6 needed |
| npm/test-import-crash | 262 B |
| npm/test-one-failure | 260 B |
| playwright/just-e2e-failure | 1 strict, 1 needed, 605 B |
| playwright/just-e2e-green | 154 B |
| pnpm/install-fresh | 2 strict, 2 needed, 1 unsaid |
| pnpm/install-up-to-date | 1 unsaid |
| pytest/collection-error | 1 needed |
| pytest/fixture-error-and-output | 1 needed |
| pytest/warnings | 3 strict, 3 needed |
| search/grep-binary-match | 1 strict, 1 needed |
| search/grep-missing-file | 312 B |
| search/grep-n-one-file | 16 strict, 16 needed |
| search/grep-ril-E | 525 B |
| search/grep-rl | 81 B |
| search/grep-rn-context | 1,470 B |
| search/grep-rn-few | 222 B |
| search/grep-rn-hundreds | 11 strict, 31 needed, 2,288 B |
| search/grep-rn-include | 4 strict, 4 needed |
| search/rg-alternation-defs | 1 strict, 1 needed |
| search/rg-context-B2 | 19 strict, 19 needed, 1,581 B |
| search/rg-context-C3 | 8,458 B |
| search/rg-files-list | 743 B |
| search/rg-glob-exclude-md | 470 B |
| search/rg-glob-tests | 1,142 B |
| search/rg-i-word | 1,113 B |
| search/rg-json-stats | 3,195 B |
| search/rg-l-files | 205 B |
| search/rg-missing-path | 260 B |
| search/rg-n-few-hits | 251 B |
| search/rg-n-hundreds | 3 strict, 16 needed |
| search/rg-no-line-numbers | 16 strict, 16 needed, 2,386 B |
| search/rg-o-only-matching | 92 B |
| tree/L2 | 1 strict, 1 needed |
| tree/large | 1 strict, 1 needed |
| tree/package | 1 strict, 1 needed |
| tsc/check-several-files | 5,156 B |
| tsc/tsc-clean | 28 B |
| tsc/tsc-many-errors | 36,308 B |
| tsc/tsc-one-error | 32 B |
| tsc/tsc-several-files | 75 B |
| vplint/lint-many-errors | 5,901 B |
| vptest/console-output-failing | 217 B |
| vptest/console-output-human | 1,067 B |
| vptest/crash-in-setup | 209 B |
| vptest/green-human-default | 3,823 B |
| vptest/green-package | 144 B |
| vptest/many-failures-same-cause | 3,322 B |
| vptest/missing-import | 1,149 B |
| vptest/name-filter | 144 B |
| vptest/one-failure | 268 B |
| vptest/one-failure-human | 4,796 B |
| vptest/packages-green-skipped | 144 B |
| vptest/syntax-error-in-source | 2,560 B |
| vptest/timeout-and-unhandled | 1,822 B |

### Case methods and exit codes

A dash in the rewrite column means rtk kept the raw output. The JSON has the proposal, argument trace, missing facts, and retrieval checks.

| Case | Method | Rewrite | Exit raw / nephron / rtk | Bytes raw / nephron / rtk |
|---|---|---|---|---|
| blood/build-fails | replay | – | 1 / 1 / 1 | 312 / 312 / 312 |
| blood/build-ok | replay | – | 0 / 0 / 0 | 34 / 34 / 34 |
| blood/check-clean | replay | – | 0 / 0 / 0 | 10 / 10 / 10 |
| blood/check-ownership-error | replay | – | 1 / 1 / 1 | 455 / 455 / 455 |
| blood/check-packages-not-fetched | replay | – | 1 / 1 / 1 | 120 / 120 / 120 |
| blood/check-several-errors | replay | – | 1 / 1 / 1 | 854 / 854 / 854 |
| blood/check-type-error | replay | – | 1 / 1 / 1 | 220 / 220 / 220 |
| blood/check-unbound-name | replay | – | 1 / 1 / 1 | 217 / 217 / 217 |
| blood/lint-dead | replay | – | 2 / 2 / 2 | 53 / 53 / 53 |
| blood/lint-findings | replay | – | 1 / 1 / 1 | 539 / 539 / 539 |
| blood/lint-fix | replay | – | 1 / 1 / 1 | 539 / 539 / 539 |
| blood/run-ok | replay | – | 0 / 0 / 0 | 2 / 2 / 2 |
| blood/syntax-error | replay | – | 1 / 1 / 1 | 327 / 327 / 327 |
| blood/test-filter | replay | – | 0 / 0 / 0 | 70 / 70 / 70 |
| blood/test-green | replay | – | 0 / 0 / 0 | 70 / 70 / 70 |
| blood/test-list | replay | – | 0 / 0 / 0 | 298 / 298 / 298 |
| blood/test-no-match | replay | – | 2 / 2 / 2 | 138 / 138 / 138 |
| blood/test-one-failure | replay | – | 1 / 1 / 1 | 328 / 328 / 328 |
| blood/test-refused-does-not-compile | replay | – | 2 / 2 / 2 | 568 / 568 / 568 |
| blood/test-several-failures | replay | – | 1 / 1 / 1 | 734 / 734 / 734 |
| blood/test-trap-division | replay | – | 1 / 1 / 1 | 534 / 534 / 534 |
| blood/unknown-verb | replay | – | 2 / 2 / 2 | 1284 / 1284 / 1284 |
| blood/workspace-build | replay | yes | 0 / 0 / 0 | 76 / 76 / 76 |
| blood/workspace-check-clean | replay | – | 0 / 0 / 0 | 10 / 10 / 10 |
| blood/workspace-check-type-error | replay | yes | 1 / 1 / 1 | 1789 / 1789 / 1789 |
| blood/workspace-just-check | replay | yes | 0 / 0 / 0 | 2851 / 2056 / 1334 |
| blood/workspace-just-list | replay | yes | 0 / 0 / 0 | 1241 / 1241 / 1222 |
| blood/workspace-lint-advice | replay | – | 0 / 0 / 0 | 2768 / 1973 / 2768 |
| blood/workspace-test-failure | replay | yes | 1 / 1 / 1 | 453 / 453 / 453 |
| blood/workspace-test-green | replay | yes | 0 / 0 / 0 | 73 / 73 / 73 |
| build/vp-build-page | replay | yes | 0 / 0 / 0 | 2774 / 2615 / 2774 |
| build/vp-build-syntax-error | replay | yes | 1 / 1 / 1 | 2130 / 944 / 2130 |
| cargo/build-errors | replay | yes | 101 / 101 / 101 | 892 / 892 / 750 |
| cargo/build-ok | replay | yes | 0 / 0 / 0 | 116 / 116 / 100 |
| cargo/build-warnings | replay | yes | 0 / 0 / 0 | 922 / 922 / 748 |
| cargo/check-borrow | replay | yes | 101 / 101 / 101 | 1335 / 1335 / 1193 |
| cargo/clippy | replay | yes | 0 / 0 / 0 | 2718 / 2718 / 244 |
| cargo/run | replay | – | 0 / 0 / 0 | 160 / 160 / 160 |
| cargo/test-failure | replay | yes | 101 / 101 / 101 | 791 / 791 / 399 |
| cargo/test-green | replay | yes | 0 / 0 / 0 | 787 / 787 / 39 |
| cargo/test-panic | replay | yes | 101 / 101 / 101 | 780 / 780 / 386 |
| cat/json | live | yes | 0 / 0 / 0 | 1894 / 1894 / 1894 |
| cat/json-lock | live | yes | 0 / 0 / 0 | 18494 / 18494 / 18494 |
| cat/log-repeats | live | yes | 0 / 0 / 0 | 59143 / 59143 / 59143 |
| cat/markdown | live | yes | 0 / 0 / 0 | 28403 / 28403 / 28403 |
| cat/minified-js | live | yes | 0 / 0 / 0 | 3267 / 3267 / 3267 |
| cat/missing | live | yes | 1 / 1 / 1 | 62 / 62 / 75 |
| cat/sed-range | replay | – | 0 / 0 / 0 | 1561 / 1561 / 1561 |
| cat/source | live | yes | 0 / 0 / 0 | 3564 / 3564 / 3564 |
| cat/source-large | live | yes | 0 / 0 / 0 | 51355 / 51355 / 51355 |
| cat/two-files | live | yes | 0 / 0 / 0 | 290 / 290 / 290 |
| docker/absent | replay | yes | 127 / 127 / 127 | 40 / 40 / 40 |
| fd/error | replay | – | 1 / 1 / 1 | 290 / 290 / 290 |
| fd/ext-ts | replay | – | 0 / 0 / 0 | 353 / 179 / 353 |
| fd/many | replay | – | 0 / 0 / 0 | 5717 / 3063 / 5717 |
| fd/none | replay | – | 0 / 0 / 0 | 0 / 0 / 0 |
| find/large | live | yes | 0 / 0 / 0 | 17041 / 9037 / 1250 |
| find/ls-size | live | yes | 0 / 0 / 0 | 511 / 511 / 511 |
| find/missing-path | live | yes | 1 / 1 / 1 | 53 / 53 / 49 |
| find/name-ts | live | yes | 0 / 0 / 0 | 1014 / 562 / 567 |
| find/none | live | yes | 0 / 0 / 0 | 0 / 0 / 0 |
| find/permission | live | yes | 1 / 1 / 0 | 79 / 79 / 22 |
| find/with-node-modules | live | yes | 0 / 0 / 0 | 10177 / 10177 / 3284 |
| git/add-crlf-warning | live | yes | 0 / 0 / 0 | 303 / 303 / 36 |
| git/add-ignored | replay | yes | 1 / 1 / 1 | 197 / 197 / 214 |
| git/add-pathspec-error | replay | yes | 128 / 128 / 128 | 56 / 56 / 73 |
| git/add-silent | live | yes | 0 / 0 / 0 | 0 / 0 / 52 |
| git/blame | replay | – | 0 / 0 / 0 | 929 / 929 / 929 |
| git/branch-a | live | yes | 0 / 0 / 0 | 251 / 251 / 100 |
| git/branch-delete-refused | replay | yes | 1 / 1 / 1 | 219 / 219 / 259 |
| git/branch-vv | live | yes | 0 / 0 / 0 | 283 / 283 / 283 |
| git/checkout-blocked | replay | yes | 1 / 1 / 1 | 175 / 175 / 106 |
| git/checkout-detached | replay | yes | 0 / 0 / 0 | 598 / 598 / 16 |
| git/checkout-error | replay | yes | 1 / 1 / 1 | 70 / 70 / 70 |
| git/cherry-pick-conflict | replay | – | 1 / 1 / 1 | 533 / 533 / 533 |
| git/cherry-pick-ok | replay | – | 0 / 0 / 0 | 125 / 125 / 125 |
| git/commit-am-nothing | replay | yes | 1 / 1 / 1 | 53 / 53 / 53 |
| git/commit-amend | replay | yes | 0 / 0 / 0 | 80 / 80 / 11 |
| git/commit-hook-fails | replay | yes | 1 / 1 / 1 | 121 / 121 / 121 |
| git/commit-hook-output | replay | yes | 0 / 0 / 0 | 169 / 169 / 11 |
| git/commit-many-files | replay | yes | 0 / 0 / 0 | 2170 / 1580 / 11 |
| git/commit-nothing-staged | replay | yes | 1 / 1 / 1 | 361 / 361 / 361 |
| git/commit-ok | replay | yes | 0 / 0 / 0 | 182 / 182 / 11 |
| git/diff-bad-revision | replay | yes | 128 / 128 / 128 | 191 / 191 / 191 |
| git/diff-cached | live | yes | 0 / 0 / 0 | 588 / 415 / 466 |
| git/diff-conflict | live | yes | 0 / 0 / 0 | 681 / 681 / 718 |
| git/diff-empty | live | yes | 0 / 0 / 0 | 0 / 0 / 1 |
| git/diff-large-range | live | yes | 0 / 0 / 0 | 20389 / 18778 / 17369 |
| git/diff-lockfile | live | yes | 0 / 0 / 0 | 17056 / 2578 / 14526 |
| git/diff-name-status | replay | yes | 0 / 0 / 0 | 1195 / 1195 / 1195 |
| git/diff-rename-mode-binary | live | yes | 0 / 0 / 0 | 820 / 664 / 698 |
| git/diff-several | live | yes | 0 / 0 / 0 | 944 / 759 / 802 |
| git/diff-small | live | yes | 0 / 0 / 0 | 371 / 305 / 361 |
| git/diff-stat | replay | yes | 0 / 0 / 0 | 246 / 177 / 246 |
| git/diff-stat-large | replay | yes | 0 / 0 / 0 | 12141 / 9130 / 12141 |
| git/diff-very-large | live | yes | 0 / 0 / 0 | 65699 / 12271 / 26661 |
| git/diff-whitespace | live | yes | 0 / 0 / 0 | 918 / 723 / 760 |
| git/fetch-news | replay | yes | 0 / 0 / 0 | 131 / 131 / 24 |
| git/fetch-nothing | replay | yes | 0 / 0 / 0 | 0 / 0 / 11 |
| git/log-default | live | yes | 0 / 0 / 0 | 2242 / 1158 / 839 |
| git/log-default-long | live | yes | 0 / 0 / 0 | 23458 / 19298 / 15122 |
| git/log-default-n5-long-bodies | live | yes | 0 / 0 / 0 | 2113 / 1723 / 1601 |
| git/log-empty-range | live | yes | 0 / 0 / 0 | 0 / 0 / 1 |
| git/log-format | replay | yes | 0 / 0 / 0 | 696 / 696 / 696 |
| git/log-graph-all | live | yes | 0 / 0 / 0 | 714 / 714 / 637 |
| git/log-merges-graph | live | yes | 0 / 0 / 0 | 741 / 741 / 313 |
| git/log-one-file | live | yes | 0 / 0 / 0 | 192 / 192 / 192 |
| git/log-oneline-20 | replay | yes | 0 / 0 / 0 | 1269 / 1269 / 1269 |
| git/log-oneline-all | live | yes | 0 / 0 / 0 | 9942 / 9942 / 3124 |
| git/log-p | replay | yes | 0 / 0 / 0 | 18680 / 6609 / 18680 |
| git/log-stat | replay | yes | 0 / 0 / 0 | 2335 / 2031 / 2335 |
| git/ls-files-large | replay | – | 0 / 0 / 0 | 19549 / 11056 / 19549 |
| git/ls-files-others | replay | – | 0 / 0 / 0 | 68 / 68 / 68 |
| git/merge-abort-untracked | replay | – | 1 / 1 / 1 | 174 / 174 / 174 |
| git/merge-conflict | replay | – | 1 / 1 / 1 | 143 / 143 / 143 |
| git/merge-ff | replay | – | 0 / 0 / 0 | 160 / 160 / 160 |
| git/merge-ok-commit | replay | – | 0 / 0 / 0 | 111 / 111 / 111 |
| git/pull-conflict | replay | yes | 1 / 1 / 1 | 207 / 207 / 226 |
| git/pull-divergent-refused | replay | yes | 128 / 128 / 128 | 714 / 714 / 732 |
| git/pull-fast-forward | replay | yes | 0 / 0 / 0 | 254 / 254 / 17 |
| git/pull-up-to-date | replay | yes | 0 / 0 / 0 | 20 / 20 / 16 |
| git/push-hook-refused | replay | yes | 1 / 1 / 1 | 126 / 126 / 126 |
| git/push-new-branch | replay | yes | 0 / 0 / 0 | 142 / 142 / 162 |
| git/push-no-upstream | replay | yes | 128 / 128 / 128 | 300 / 300 / 297 |
| git/push-ok | replay | yes | 0 / 0 / 0 | 49 / 49 / 57 |
| git/push-rejected | replay | yes | 1 / 1 / 1 | 448 / 448 / 448 |
| git/push-up-to-date | replay | yes | 0 / 0 / 0 | 22 / 22 / 38 |
| git/rebase-conflict | replay | – | 1 / 1 / 1 | 610 / 610 / 610 |
| git/rebase-dirty | replay | – | 1 / 1 / 1 | 85 / 85 / 85 |
| git/rebase-ok | replay | – | 0 / 0 / 0 | 90 / 90 / 90 |
| git/remote-v | replay | – | 0 / 0 / 0 | 53 / 53 / 53 |
| git/reset-hard | replay | – | 0 / 0 / 0 | 57 / 57 / 57 |
| git/reset-mixed | replay | – | 0 / 0 / 0 | 42 / 42 / 42 |
| git/rev-parse | replay | – | 0 / 0 / 0 | 41 / 41 / 41 |
| git/show-commit | live | yes | 0 / 0 / 0 | 534 / 445 / 402 |
| git/show-file | live | yes | 0 / 0 / 0 | 730 / 730 / 730 |
| git/show-large | live | yes | 0 / 0 / 0 | 11529 / 11181 / 10562 |
| git/show-merge | live | yes | 0 / 0 / 0 | 183 / 183 / 114 |
| git/show-stat | replay | yes | 0 / 0 / 0 | 1139 / 1076 / 1139 |
| git/show-tag | replay | yes | 0 / 0 / 0 | 332 / 332 / 332 |
| git/stash-list | replay | yes | 0 / 0 / 0 | 140 / 140 / 100 |
| git/stash-pop-conflict | replay | yes | 1 / 1 / 1 | 362 / 362 / 22 |
| git/stash-push | live | yes | 0 / 0 / 0 | 91 / 91 / 11 |
| git/status-ahead-behind | live | yes | 0 / 0 / 0 | 227 / 227 / 69 |
| git/status-cherry-pick | live | yes | 0 / 0 / 0 | 499 / 442 / 62 |
| git/status-clean | live | yes | 0 / 0 / 0 | 53 / 53 / 35 |
| git/status-detached | live | yes | 0 / 0 / 0 | 279 / 201 / 40 |
| git/status-large | live | yes | 0 / 0 / 0 | 7621 / 3912 / 6007 |
| git/status-many | live | yes | 0 / 0 / 0 | 562 / 364 / 156 |
| git/status-merge-conflict | live | yes | 0 / 0 / 0 | 288 / 288 / 63 |
| git/status-not-a-repo | live | yes | 128 / 128 / 128 | 69 / 69 / 21 |
| git/status-porcelain-clean | replay | yes | 0 / 0 / 0 | 0 / 0 / 0 |
| git/status-rebase-conflict | live | yes | 0 / 0 / 0 | 733 / 733 / 54 |
| git/status-sb-ahead-behind | live | yes | 0 / 0 / 0 | 55 / 55 / 54 |
| git/status-short-many | replay | yes | 0 / 0 / 0 | 149 / 149 / 148 |
| git/status-untracked-only | live | yes | 0 / 0 / 0 | 804 / 804 / 728 |
| git/switch-new | replay | – | 0 / 0 / 0 | 40 / 40 / 40 |
| git/switch-tracking | replay | – | 0 / 0 / 0 | 162 / 162 / 162 |
| git/tag-list | replay | – | 0 / 0 / 0 | 120 / 120 / 120 |
| git/worktree-add | replay | yes | 0 / 0 / 0 | 97 / 97 / 3 |
| git/worktree-add-error | replay | yes | 128 / 128 / 128 | 136 / 136 / 191 |
| git/worktree-list | replay | yes | 0 / 0 / 0 | 145 / 145 / 132 |
| just/build | replay | yes | 0 / 0 / 0 | 1670 / 1511 / 1670 |
| just/build-fails | replay | yes | 1 / 1 / 1 | 2599 / 1413 / 2599 |
| just/check-failures | replay | yes | 1 / 1 / 1 | 3132 / 2865 / 2581 |
| just/check-green | replay | yes | 0 / 0 / 0 | 154 / 154 / 154 |
| just/commit-msg-no-file | replay | yes | 1 / 1 / 1 | 168 / 168 / 168 |
| just/commitlint-fails | replay | yes | 1 / 1 / 1 | 315 / 315 / 315 |
| just/fix-changes | replay | yes | 0 / 0 / 0 | 138 / 138 / 138 |
| just/fix-clean | replay | yes | 0 / 0 / 0 | 138 / 138 / 138 |
| just/fix-errors-left | replay | yes | 1 / 1 / 1 | 2529 / 2529 / 2415 |
| just/knip-dead-code | replay | yes | 1 / 1 / 1 | 107 / 107 / 107 |
| just/list | replay | yes | 0 / 0 / 0 | 2368 / 2368 / 2345 |
| just/test-green | replay | yes | 0 / 0 / 0 | 380 / 236 / 375 |
| just/test-one-failure | replay | yes | 1 / 1 / 1 | 1478 / 1210 / 1478 |
| just/unknown-recipe | replay | yes | 1 / 1 / 1 | 68 / 68 / 68 |
| ls/R-permission-denied | live | yes | 1 / 1 / 1 | 297 / 297 / 297 |
| ls/R-src | live | yes | 0 / 0 / 0 | 1260 / 1260 / 733 |
| ls/empty | live | yes | 0 / 0 / 0 | 0 / 0 / 0 |
| ls/glob-files | live | yes | 0 / 0 / 0 | 574 / 574 / 574 |
| ls/l-medium | live | yes | 0 / 0 / 0 | 3966 / 3154 / 1520 |
| ls/la-large-logs | live | yes | 0 / 0 / 0 | 57023 / 857 / 1477 |
| ls/la-medium-src | live | yes | 0 / 0 / 0 | 5623 / 4350 / 1367 |
| ls/la-root | live | yes | 0 / 0 / 0 | 1580 / 1210 / 513 |
| ls/la-several | live | yes | 0 / 0 / 0 | 3025 / 2419 / 1256 |
| ls/la-small | live | yes | 0 / 0 / 0 | 260 / 260 / 58 |
| ls/la-spaces-links | live | yes | 0 / 0 / 0 | 742 / 638 / 272 |
| ls/large-pnpm-store | live | yes | 0 / 0 / 0 | 5385 / 5385 / 1562 |
| ls/lt-head | live | yes | 0 / 0 / 0 | 375 / 375 / 144 |
| ls/medium | live | yes | 0 / 0 / 0 | 1421 / 1421 / 834 |
| ls/missing-and-found | live | yes | 2 / 2 / 2 | 258 / 258 / 258 |
| ls/missing-path | live | yes | 2 / 2 / 2 | 61 / 61 / 61 |
| ls/root | live | yes | 0 / 0 / 0 | 190 / 190 / 190 |
| ls/several-folders | live | yes | 0 / 0 / 0 | 462 / 462 / 446 |
| ls/small | live | yes | 0 / 0 / 0 | 31 / 31 / 32 |
| ls/spaces | live | yes | 0 / 0 / 0 | 141 / 141 / 141 |
| ls/very-large-lines | live | yes | 0 / 0 / 0 | 21021 / 87 / 805 |
| node/module-not-found | replay | – | 1 / 1 / 1 | 950 / 950 / 950 |
| node/script-ok | replay | – | 0 / 0 / 0 | 27 / 27 / 27 |
| node/stack-trace-enoent | replay | – | 1 / 1 / 1 | 871 / 871 / 871 |
| node/stack-trace-json | replay | – | 1 / 1 / 1 | 746 / 746 / 746 |
| node/throws-deep | replay | – | 1 / 1 / 1 | 1014 / 1014 / 1014 |
| npm/ci | replay | – | 0 / 0 / 0 | 750 / 750 / 750 |
| npm/ci-out-of-sync | replay | – | 1 / 1 / 1 | 4269 / 693 / 4269 |
| npm/install-fresh-deprecated | replay | – | 0 / 0 / 0 | 750 / 750 / 750 |
| npm/install-no-such-version | replay | – | 1 / 1 / 1 | 313 / 313 / 313 |
| npm/install-not-found | replay | – | 1 / 1 / 1 | 502 / 502 / 502 |
| npm/install-peer-conflict | replay | – | 1 / 1 / 1 | 844 / 844 / 844 |
| npm/install-up-to-date | replay | – | 0 / 0 / 0 | 132 / 132 / 132 |
| npm/json-bad | replay | – | 1 / 1 / 1 | 388 / 388 / 388 |
| npm/ls | replay | – | 0 / 0 / 0 | 122 / 122 / 122 |
| npm/run-lint-warnings | live | yes | 0 / 0 / 1 | 1562 / 1562 / 80 |
| npm/run-list | replay | yes | 0 / 0 / 0 | 163 / 163 / 163 |
| npm/run-missing | replay | yes | 1 / 1 / 1 | 315 / 315 / 315 |
| npm/test-green | replay | – | 0 / 0 / 0 | 310 / 310 / 310 |
| npm/test-import-crash | replay | – | 1 / 1 / 1 | 940 / 678 / 940 |
| npm/test-one-failure | replay | – | 1 / 1 / 1 | 1241 / 981 / 1241 |
| playwright/all-fail-navigation | replay | – | 1 / 1 / 1 | 3249 / 3249 / 3249 |
| playwright/browser-does-not-start | replay | – | 1 / 1 / 1 | 16269 / 16269 / 16269 |
| playwright/failure-line-reporter | replay | – | 1 / 1 / 1 | 1380 / 1380 / 1380 |
| playwright/flaky-retry | replay | – | 0 / 0 / 0 | 1290 / 1290 / 1290 |
| playwright/green | replay | – | 0 / 0 / 0 | 242 / 242 / 242 |
| playwright/just-e2e-failure | replay | yes | 1 / 1 / 1 | 5479 / 4746 / 5351 |
| playwright/just-e2e-green | replay | yes | 0 / 0 / 0 | 2422 / 2258 / 2412 |
| playwright/list | replay | – | 0 / 0 / 0 | 185 / 185 / 185 |
| playwright/no-tests | replay | – | 1 / 1 / 1 | 166 / 166 / 166 |
| playwright/one-failure | replay | – | 1 / 1 / 1 | 1527 / 1527 / 1527 |
| pnpm/install-fresh | replay | yes | 0 / 0 / 0 | 561 / 430 / 81 |
| pnpm/install-lockfile-outdated | replay | yes | 1 / 1 / 1 | 562 / 562 / 562 |
| pnpm/install-up-to-date | replay | yes | 0 / 0 / 0 | 131 / 131 / 3 |
| pnpm/ls-depth0 | replay | yes | 0 / 0 / 0 | 3759 / 3759 / 3759 |
| pnpm/run-missing-script | replay | yes | 1 / 1 / 1 | 88 / 88 / 88 |
| ps/no-such | replay | yes | 1 / 1 / 1 | 16 / 16 / 16 |
| pytest/collection-error | live | yes | 2 / 2 / 2 | 1235 / 1235 / 347 |
| pytest/failures | live | yes | 1 / 1 / 1 | 1387 / 1387 / 426 |
| pytest/fixture-error-and-output | live | yes | 1 / 1 / 1 | 944 / 944 / 202 |
| pytest/green | live | yes | 0 / 0 / 0 | 371 / 371 / 26 |
| pytest/green-q | live | yes | 0 / 0 / 0 | 98 / 98 / 26 |
| pytest/none-selected | live | yes | 5 / 5 / 5 | 318 / 318 / 23 |
| pytest/traceback-python | replay | – | 1 / 1 / 1 | 495 / 495 / 495 |
| pytest/warnings | live | yes | 0 / 0 / 0 | 757 / 757 / 26 |
| search/grep-binary-match | live | yes | 0 / 0 / 0 | 264 / 264 / 226 |
| search/grep-missing-file | live | yes | 2 / 2 / 2 | 1039 / 736 / 1048 |
| search/grep-n-one-file | live | yes | 0 / 0 / 0 | 2258 / 2258 / 1362 |
| search/grep-no-match | live | yes | 1 / 1 / 1 | 0 / 0 / 0 |
| search/grep-rc-zero-counts | replay | yes | 0 / 0 / 0 | 1002 / 1002 / 1002 |
| search/grep-ril-E | live | yes | 0 / 0 / 0 | 2343 / 1818 / 2343 |
| search/grep-rl | replay | yes | 0 / 0 / 0 | 366 / 269 / 350 |
| search/grep-rn-context | live | yes | 0 / 0 / 0 | 5557 / 4087 / 5557 |
| search/grep-rn-few | live | yes | 0 / 0 / 0 | 1074 / 852 / 1074 |
| search/grep-rn-hundreds | live | yes | 0 / 0 / 0 | 32721 / 9395 / 11683 |
| search/grep-rn-include | live | yes | 0 / 0 / 0 | 26215 / 18502 / 14064 |
| search/rg-alternation-defs | live | yes | 0 / 0 / 0 | 22707 / 15089 / 8950 |
| search/rg-c-counts | replay | yes | 0 / 0 / 0 | 2300 / 2300 / 2300 |
| search/rg-context-A5-one-file | live | yes | 0 / 0 / 0 | 167 / 167 / 167 |
| search/rg-context-B2 | live | yes | 0 / 0 / 0 | 25767 / 15519 / 17100 |
| search/rg-context-C3 | live | yes | 0 / 0 / 0 | 17728 / 9270 / 17728 |
| search/rg-files-list | replay | yes | 0 / 0 / 0 | 5605 / 2951 / 3694 |
| search/rg-glob-exclude-md | live | yes | 0 / 0 / 0 | 1645 / 1175 / 1645 |
| search/rg-glob-tests | live | yes | 0 / 0 / 0 | 3620 / 2478 / 3620 |
| search/rg-i-word | live | yes | 0 / 0 / 0 | 3057 / 1944 / 3057 |
| search/rg-json-stats | live | yes | 0 / 0 / 0 | 7182 / 3987 / 7182 |
| search/rg-l-files | replay | yes | 0 / 0 / 0 | 482 / 277 / 482 |
| search/rg-long-lines-lockfile | live | yes | 0 / 0 / 0 | 9948 / 8352 / 2327 |
| search/rg-missing-path | live | yes | 2 / 2 / 2 | 989 / 729 / 989 |
| search/rg-multiple-patterns-heading | live | yes | 0 / 0 / 0 | 4540 / 4540 / 4540 |
| search/rg-n-few-hits | live | yes | 0 / 0 / 0 | 1276 / 1025 / 1276 |
| search/rg-n-hundreds | live | yes | 0 / 0 / 0 | 31690 / 19395 / 17934 |
| search/rg-n-one-file | live | yes | 0 / 0 / 0 | 181 / 181 / 181 |
| search/rg-no-line-numbers | live | yes | 0 / 0 / 0 | 9832 / 6403 / 8789 |
| search/rg-no-match | live | yes | 1 / 1 / 1 | 0 / 0 / 0 |
| search/rg-o-only-matching | replay | yes | 0 / 0 / 0 | 268 / 176 / 268 |
| search/rg-regex-error | live | yes | 2 / 2 / 2 | 67 / 67 / 67 |
| tree/L2 | replay | yes | 0 / 0 / 0 | 1898 / 1898 / 1872 |
| tree/large | replay | yes | 0 / 0 / 0 | 21538 / 21538 / 21511 |
| tree/missing | live | yes | 2 / 2 / 2 | 59 / 59 / 59 |
| tree/package | replay | yes | 0 / 0 / 0 | 709 / 709 / 684 |
| tsc/check-clean | replay | yes | 0 / 0 / 0 | 83 / 83 / 83 |
| tsc/check-several-files | replay | yes | 1 / 1 / 1 | 6438 / 1282 / 6438 |
| tsc/tsc-clean | live | yes | 0 / 0 / 0 | 0 / 0 / 28 |
| tsc/tsc-many-errors | live | yes | 2 / 2 / 2 | 44903 / 8751 / 45059 |
| tsc/tsc-one-error | live | yes | 2 / 2 / 2 | 125 / 125 / 157 |
| tsc/tsc-several-files | live | yes | 2 / 2 / 2 | 526 / 526 / 601 |
| vplint/fmt-check-bad | replay | yes | 1 / 1 / 1 | 243 / 243 / 243 |
| vplint/fmt-check-clean | replay | yes | 0 / 0 / 0 | 113 / 113 / 113 |
| vplint/fmt-write | replay | yes | 0 / 0 / 0 | 47 / 47 / 47 |
| vplint/lint-boundary | replay | yes | 1 / 1 / 1 | 358 / 358 / 358 |
| vplint/lint-clean | replay | yes | 0 / 0 / 0 | 0 / 0 / 0 |
| vplint/lint-config-error | replay | yes | 1 / 1 / 1 | 144 / 144 / 144 |
| vplint/lint-errors | replay | yes | 1 / 1 / 1 | 2223 / 2223 / 2223 |
| vplint/lint-many-errors | replay | yes | 1 / 1 / 1 | 9084 / 3183 / 9084 |
| vptest/console-output | replay | yes | 0 / 0 / 0 | 176 / 176 / 176 |
| vptest/console-output-failing | replay | yes | 1 / 1 / 1 | 1644 / 1427 / 1644 |
| vptest/console-output-human | replay | yes | 0 / 0 / 0 | 3440 / 2373 / 3440 |
| vptest/crash-in-setup | replay | yes | 1 / 1 / 1 | 1516 / 1307 / 1516 |
| vptest/green-human-default | replay | yes | 0 / 0 / 0 | 4160 / 337 / 4160 |
| vptest/green-one-file | replay | yes | 0 / 0 / 0 | 174 / 174 / 174 |
| vptest/green-package | replay | yes | 0 / 0 / 0 | 380 / 236 / 380 |
| vptest/many-failures-same-cause | replay | yes | 1 / 1 / 1 | 5616 / 2294 / 5616 |
| vptest/missing-import | replay | yes | 1 / 1 / 1 | 2347 / 1198 / 2347 |
| vptest/name-filter | replay | yes | 0 / 0 / 0 | 405 / 261 / 405 |
| vptest/no-test-files | replay | yes | 1 / 1 / 1 | 207 / 207 / 207 |
| vptest/one-failure | replay | yes | 1 / 1 / 1 | 1422 / 1154 / 1422 |
| vptest/one-failure-human | replay | yes | 1 / 1 / 1 | 6069 / 1273 / 6069 |
| vptest/packages-green-skipped | replay | yes | 0 / 0 / 0 | 391 / 247 / 391 |
| vptest/snapshot-failure | replay | yes | 1 / 1 / 1 | 1099 / 1099 / 1099 |
| vptest/syntax-error-in-source | replay | yes | 1 / 1 / 1 | 5216 / 2656 / 5216 |
| vptest/timeout-and-unhandled | replay | yes | 1 / 1 / 1 | 3834 / 2012 / 3834 |
| wc/l-many | replay | yes | 0 / 0 / 0 | 2145 / 2145 / 1249 |
| wc/missing | replay | yes | 1 / 1 / 1 | 63 / 63 / 58 |
| wc/one | replay | yes | 0 / 0 / 0 | 22 / 22 / 14 |

### Exclusions

| Case | Reason |
|---|---|
| curl/head | live exit differs from capture |
| curl/json-404 | live exit differs from capture |
| curl/json-api | live exit differs from capture |
| curl/progress | live exit differs from capture |
| curl/refused | raw baseline lacks annotated facts |
| curl/small-page | live exit differs from capture |
| ps/children | process-specific shell state |

