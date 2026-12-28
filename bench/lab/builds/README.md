# The lab

Small workspaces that outputs come from: `harbour` (pnpm, vite-plus, Playwright), `lamps` (Blood), and in
`own/` kiosk (npm), play (Playwright), tally (Blood), meter (Rust), bakery (Python).

    sh build.sh /tmp/lab                                       # once, with a network: 1.2 GB
    python3 states.py /tmp/lab vptest/one-failure /tmp/state   # offline, half a second

`states.py` copies a workspace, makes the changes of one case, and prints the folder and the variables
to run its `cmd` with. The lab stays as it is. Exit code 2: it cannot, and says why.

**Needs** Linux on x86-64, git, node 26.15 (npm 11.21), pnpm 12.30, just 1.59, Python 3.15, Rust 1.100
with clippy, Blood 0.0.25 with clang and `wasm-ld` 23.1 (`BLOOD_CC`, `BLOOD_WASM_LD`), and the system
libraries of Chromium (`npx playwright install-deps`). Captured on 3 cores, without a terminal, in UTF-8.
In the captured files, the state is in `/work`, the tools are in `/work/.tools`, and the user is `adaex`.

**Differs from run to run**, the exit code never:

- times, clocks, process numbers, addresses; in vitest the shares after `Duration`, and a slow test's own line
- the order of files in vitest, of tests in cargo, of the two `"use client"` warnings, and of tests that run side by side
  (`playwright/just-e2e-*`), with the lines that page and server print between them
- threads in `npm/run-lint-warnings`; the browser's folders in `playwright/browser-does-not-start`,
  which needs a machine without the libraries of Chromium
- offline, npm leaves out "audited" and "found 0 vulnerabilities" (`npm/ci`, `npm/install-*`)
- not offline at all: `npm/install-no-such-version`, `install-not-found`, `install-peer-conflict`
