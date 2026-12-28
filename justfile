# nephron

# The pin. One place says it: package.blood.
version := `sed -n 's/.*toolchain: "\(.*\)".*/\1/p' package.blood`
toolchain := home_directory() / ".blood/toolchains/v" + version

[private]
default:
    @{{ just_executable() }} --list --unsorted

# First time, and after a pull: tools, and Blood at the pin, in the home folder. In a new clone: mise trust && mise exec -- just setup
setup:
    mise trust --quiet
    mise install --quiet
    @test -x {{ toolchain }}/blood || {{ just_executable() }} _blood
    @npm ci --prefix tools/commits --ignore-scripts --no-audit --no-fund --loglevel=error
    @git config core.hooksPath tools/hooks

# The hook of git: does the message follow Conventional Commits?
_commit-msg file:
    @tools/commits/lint --edit {{ quote(file) }}

# Blood's own installer, at the tag of the pin. It checks the SHA-256 of what it downloads.
_blood:
    curl -fsSL https://raw.githubusercontent.com/anomalyco/blood/v{{ version }}/tools/install/install.sh -o dist/install-blood.sh --create-dirs
    sh dist/install-blood.sh --version {{ version }}

# The way into main: this branch on the newest main, `just check` in a clean checkout, then its push and the mark that main asks for
verify:
    @python3 ci/verify.py

# Everything: private words, types, ownership, lint, unit tests, then the built program against real processes and outputs.
check: private verify-test bench-test && e2e cases
    @tools/blood check
    @tools/blood lint
    @tools/blood test

# Secrets, home folders, addresses, and the words in the file that NEPHRON_PRIVATE_WORDS names: none may be in the repository.
private:
    @python3 tests/private.py

# The unit tests, or some: just test -k "a name"
[positional-arguments]
test *args:
    @tools/blood test "$@"

# The program, for this kind of machine: dist/nephron
build:
    @mkdir -p dist
    @BLOOD_CPU=generic tools/blood build -o dist/nephron

# The built program against real processes: exit codes, signals, order, big outputs, and shell lines before and after.
e2e: build
    @python3 tests/e2e.py dist/nephron
    @python3 tests/shell_diff.py dist/nephron

# The filters on captured outputs: no fact may go without a notice, what is left still says the same, and damaged outputs crash nothing.
cases: build
    @python3 tests/try.py dist/nephron tests/cases --check
    @python3 tests/relations.py dist/nephron tests/cases
    @python3 tests/fuzz.py dist/nephron tests/cases 1

# The tests of `just verify`, against throwaway repositories
verify-test:
    @cd ci && python3 -m unittest --quiet test_verify

# The tests of the comparison itself: whether it reads the short forms of both tools
bench-test:
    @cd bench && python3 -m unittest --quiet test_bench

# What nephron makes of the captured outputs of one command: just saves git
saves family="":
    @python3 tests/try.py dist/nephron tests/cases/{{ family }}

# The comparison with rtk: just compare <path of its Apache build>. Results: bench/results/RESULTS.md
compare rtk: build
    @python3 bench/run.py --nephron dist/nephron --rtk {{ rtk }} --cases tests/cases --out bench/results

# How much nephron would have saved in the sessions Claude Code keeps: just mix ~/.claude/projects/<folder>
[positional-arguments]
mix *folders: build
    @python3 bench/mix.py dist/nephron "$@"

# Copy nephron to ~/.local/bin. It changes no setting: `nephron init` does that, and says what it does first.
install: build
    @mkdir -p ~/.local/bin
    @cp dist/nephron ~/.local/bin/.nephron.new && mv ~/.local/bin/.nephron.new ~/.local/bin/nephron
    @echo "installed: ~/.local/bin/nephron"

# What a release holds: dist/nephron-linux-x64.tar.gz, with the notices of what is built in, and SHA256SUMS.
dist: check
    rm -rf dist/nephron-linux-x64
    mkdir -p dist/nephron-linux-x64
    cp -r dist/nephron LICENSE NOTICE THIRD-PARTY.md licences dist/nephron-linux-x64/
    tar -C dist --sort=name --owner=0 --group=0 --numeric-owner --mtime=@$(git log -1 --format=%ct) -czf dist/nephron-linux-x64.tar.gz nephron-linux-x64
    cd dist && sha256sum nephron-linux-x64.tar.gz > SHA256SUMS && cat SHA256SUMS

# Any blood command, with the compiler of this project: just blood show std.text
[positional-arguments]
blood *args:
    @tools/blood "$@"

# Copy Blood's skill, for Claude Code and Codex, from the toolchain of the pin. It is not in the repository.
skill:
    rm -rf .agents/skills/blood
    mkdir -p .agents/skills .claude/skills
    cp -r {{ toolchain }}/share/skill .agents/skills/blood
    ln -sfn ../../.agents/skills/blood .claude/skills/blood
