#!/usr/bin/env python3
"""Does a shell line do the same after the hook changed it? Generated lines run in a real shell, before and
after: same exit code, same output, same files, same variables.

usage: shell_diff.py path/to/nephron

Only harmless generated scripts reach a shell. Random and mutated inputs are only given to the hook."""

import argparse
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import tempfile


PROGRAMS = "git just vitest grep rg find ls".split()
STUB = r"""#!/bin/sh
printf 'cmd=<%s> var=<%s>' "$D" "$V"
rc=0
for arg do
    printf ' <%s>' "$arg"
    case "$arg" in
        --error) printf 'error from %s\n' "$D" >&2 ;;
        --fail) rc=9 ;;
        --one) rc=1 ;;
    esac
done
printf '\n'
cat
exit "$rc"
"""
MISE = """#!/bin/sh
while [ "$#" -gt 0 ] && [ "$1" != -- ]; do shift; done
shift
exec "$@"
"""
# Claude Code's shell has functions of its own for these, which only the untouched words reach. Codex has none.
FUNCTIONS = """rg() { command rg --function "$@"; }
grep() { command grep --function "$@"; }
find() { command find --function "$@"; }
"""
POSTLUDE = r"""
rc=$?
{ pwd; printf 'V=%s X=%s\n' "$V" "$X"; } > "$STATE"
exit "$rc"
"""


# What agents put behind a command, to see less of it.
CUTS = ["head", "head -1", "head -n 3", "tail -2", "tail -n +2", "head -c 12", "sort", "sort -u", "uniq", "cat",
        "cut -c1-9", "grep -v other", "grep cmd", "tee all.log", "wc -l", "sed -n 1p", "sed -n '2,40p'"]


def install(folder):
    folder.mkdir()
    for name, script in [("mise", MISE)] + [
        (name, STUB.replace("$D", name)) for name in PROGRAMS
    ]:
        path = folder / name
        path.write_text(script)
        path.chmod(0o755)


def run(shell, root, script, functions):
    work = root / "work"
    if work.exists():
        shutil.rmtree(work)
    for directory in (work, work / "sub"):
        directory.mkdir()
        (directory / "input").write_text("stdin from file\n")
        (directory / "abc.txt").write_text("old\n")
        (directory / "env").write_text("V=sourced\nfalse | true && X=joined\n")
        (directory / "strict").write_text("V=strict\nset -o pipefail\n")
    env = dict(NEPHRON_HOME=str(root / "home"), PATH=f"{root}/bin:/usr/bin:/bin", HOME=str(root),
               LC_ALL="C", STATE=str(work / "state"))
    result = subprocess.run([shell, "-c", functions + "V=before\n" + script + POSTLUDE],
                            cwd=work, env=env, input=b"default input\n",
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10)
    files = {str(p.relative_to(work)): p.read_bytes()
             for p in work.rglob("*") if p.is_file()}
    return result.returncode, result.stdout, files


def examples(rng, count):
    yield from [
        'git show "$(git rev-parse HEAD)"',
        'git show $(git rev-parse HEAD)',
        'git show `git rev-parse HEAD`',
        'rg --fail; echo $?',
        'rg --one && just; git show $?',
        'git --fail; rg "$?"',
        'rg --error 2>&1; printf "%s\\n" "$?"',
        '[ -f input ] && git diff; ls',
        'timeout --kill-after=1s 4 git show',
        'timeout -sTERM 4 git log',
        'stdbuf --input=0 --output=L git log',
        'git a; cat <<EOF\n$_\nEOF',
        'git log; echo "$(git status)"',
        "git status; cd sub && X=after; V=new; ls",
        "cd sub && rg x; X=$V; git diff",
        "git --fail || rg --error; V=done",
        "git --one && cd sub || find --fail",
        "cat input | grep x 2>&1",
        "git --one | grep --fail | rg --error",
        "git --error |& grep x",
        "grep --error 2>&1 && git --fail",
        "V=outside; V=inside rg x; git log",
        "git <<'E'\nrg --fail\nE\nls",
        "cat <<-E <<'F' | rg ok\n\tgit show\n\tE\nrg x\nF\njust",
        "git apply <<A; grep z <<B\nrg x\nA\ngit y\nB\njust",
        "if git --fail; then cd sub; else V=yes; grep x; fi",
        "if git --one; then ls; elif just; then rg --one; else git; fi",
        "if git log; then ls; fi >abc.txt",
        "! rg --fail && git show",
        "git --error 2>>abc.txt; rg --error 2>err",
        "git log && # note\n rg --error <input",
        "git status \\\n --error; git show # rg x",
        "rg 'a; b | c' \"a\\\"b\" $'x\\ny' 👋",
        "rg a 2>&1 >abc.txt; just",
        "git a #end\\\njust",
        "grep foo | cat; ls -a",
        "rg --fail; git diff | cat; X=done",
        "for f in a b; do rg --one $f; done",
        "for f in $(echo a b | cat); do git $f --fail; done; ls",
        "for f in a b; do rg $f; done | cat; git --one",
        "for f in a b; do rg --error $f; done 2>err; git --one",
        "while read -r f; do rg --error \"$f\"; done < input; ls --one",
        "cat input | while read -r f; do git $f; done; ls",
        "until git log; do rg x; done",
        "for f in 1 2 3; do git $f --fail || break; done; rg --one",
        "(cd sub && rg --fail); pwd; ls",
        "(cd sub && rg --error) 2>&1 | cat; ls",
        "(V=x; git a; exit 4); rg \"$V\"",
        "{ git a; V=x; rg --one; } && ls \"$V\"",
        "{ git a; V=x; } >abc.txt; ls",
        "[[ -f input && $V == bef* ]] && git diff; ls",
        "[[ -f none ]] || rg --one",
        ". ./env; rg --fail \"$V\"",
        ". ./strict; rg --fail \"$V\"; ls",
        ". ./strict && ls; false | true",
        "rg --one; . ./strict; ls; echo end",
        ". ./env; false | true && ls; git --one",
        "eval 'V=evaluated; f() { true; }'; rg \"$V\"; f",
        "set -e; rg --one; echo not reached",
        "set -e; false | true; ls; echo reached",
        "set -euo pipefail; ls; false | true; echo not reached",
        "set -euo pipefail; ls; if false | true; then echo no; else rg --one; fi; echo not reached",
        "set -o pipefail; ls; set +o pipefail; rg a; false | true && ls b",
        "X=$(false | true) && rg x; X=$(rg a | cat) && ls",
        "rg a && X=$(false | true) && ls",
        "export X=out; rg --fail; echo $?",
        "rg --fail; echo \"exit $?\"; false | true; echo $?",
        "rg --one | cat; echo $?; git --fail",
        "false | true; echo $?; ls",
        "git a >/dev/null & wait; rg --one",
        "sleep 0 && git a >/dev/null & wait $!; ls",
        "rg a <<EOF; ls --one\n$V ${X:-none} $(echo a | cat)\nEOF\ngit --fail",
        "rg {a,b}/c \"foo$\" ${V%fore} ${#V} $((1 + 2))",
        "rg \"$(echo ')' \")\" | cat)\"; ls \"$(echo ')' \")\")\"",
        "rg --fail | head -3; echo $?; ls",
        "rg --one | tail -n 5 && git diff | cat; echo $?",
        "set -o pipefail; rg --one | head; echo $?; ls | sort -u | head -1",
        "just --fail 2>&1 | tail -3; echo ${PIPESTATUS[0]} ${pipestatus[1]}; ls",
        "just --fail 2>&1 | tail -3 >abc.txt; echo ${PIPESTATUS[0]}; rg --one",
        "rg --one; echo \"${PIPESTATUS[0]} ${pipestatus[1]}\"; false | true",
        "just --error 2>&1 | tee out.log | tail -n +1; cat out.log",
        "rg a | grep -v cmd | head; echo $?; rg a | grep -v other | sort",
        "rg a | tee none/out | head -2; rg a | tee none/out",
        "for f in a b; do rg $f | head -1; done; git log | head -c 20",
        "(ls -la); git --one",
        "(git diff --fail) && echo ok; (rg --one)",
        "( ls --fail ) || echo failed",
        "for f in a; do (ls --one); done; (ls && (rg a; git b))",
        "(rg a | head -2) | cat; (rg --fail | head -2); echo $?",
        "if [ -f input ]; then for f in a b; do rg $f --one; done; fi; ls | cat",
        # The last command fails, and nephron behind it does not.
        "ls -d . | sort -nV && echo OK",
        "rg a | sed -n 0p && echo OK; rg a | cut -c1-0 || echo no",
        "ls | head -n 99999999999999999999 && echo OK; ls | head --5 && echo OK",
        "rg a | tee none/out && echo OK; echo $?",
        "rg a | sort -u | head -2 && echo OK",
        "rg a | grep nothing && echo OK; rg a | sort | grep -c a",
        # What is read elsewhere on the line.
        "ls --error 2>errors; wc -l <errors",
        "ls -d .; cat <<EOF >written\n$(false | true && echo OK)\n`false | true && echo OK`\nEOF\ncat written",
        "ls -d .; cat <<'EOF' >written\n$(false | true && echo OK)\nEOF\ncat written; false | true",
        "ls -d .; false; for f in ${PIPESTATUS[0]}; do echo \"$f\" | cat; done",
        "ls -d .; false; for f in ${pipestatus[1]} $?; do echo \"$f\" | cat; done; ls",
        "ls -d .; for f in $(false | true || echo FAIL); do echo \"$f\"; done; ls",
        "ls -d .; for f in a $(false | true && echo b); do rg \"$f\" | cat; done; ls",
        "set -u; ls \"$unset\"; echo SURVIVED",
        "set -u; rg \"$V\" | head -3; ls; git \"$unset\"; echo SURVIVED",
        "set -u; set +u; ls \"$unset\"; echo SURVIVED",
        "i=0; grep \"$((++i))\" /dev/null; echo \"$i\"",
        "i=0; git log | tail -n +$((i += 1)) | head; echo \"$i\"",
        "ls -d \"$((1/0))\"; echo SURVIVED",
        "ls -d .; [[ -o pipefail ]] && echo YES; ls",
        "ls -d .; test -o pipefail && echo YES; ls | cat",
        "false; ls -d . | head -1 2>\"$?\"; ls",
        "ls -d . | head -1 2>missing/e && echo OK; ls -d . | head -1 -2 && echo OK",
        "ls -d .; false; { echo OK | cat; } >\"$?\"; ls",
        "ls; if true; then echo a | cat; fi >\"$(false | true && echo OK)\"",
        "set -u; set +u 2>missing/e; ls \"$unset\"; echo OK",
        "ls -d .; false; for f in \"$((PIPESTATUS))\"; do echo \"$f\" | cat; done",
        "ls -d .; [[ -o PIPE_FAIL ]] && echo YES; test -o pipe\"fail\" && echo YES",
        "ls -d .; for f in $(test -o pipefail && echo YES); do echo \"$f\"; done; false | true",
        "ls -d .; cat <<EOF >written\n${#PIPESTATUS[@]} ${#SHELLOPTS}\nEOF\nfalse | true",
        "ls -d .; echo $SHELLOPTS | tr : '\\n' | sed -n /pipefail/p; ls",
    ]

    def command():
        name = rng.choice(PROGRAMS)
        wrapper = rng.choice(["", "", "", "V=inner ", "env V=wrapped ",
                              "timeout 4 ", "nice -n 1 ", "command ",
                              "mise exec node@20 -- ", "stdbuf -oL ",
                              "V=scope timeout --foreground 4s "])
        arg = rng.choice(["arg", "'one two'", '"$V"', "$V", "'; echo no'",
                          r"escaped\ space", r"x\|y", "'*'", "*.txt",
                          "$'ab\\tcd'", "Ω", '"${V}"', "''", '"a#b"'])
        rc = rng.choice(["", "", " --fail", " --one", " --error --fail",
                         " --error"])
        redir = rng.choice(["", "", "", " <input", " 2>&1", " 2>err",
                            " 2>>err", " >>abc.txt", " 1>out", " <<<xyz"])
        return wrapper + name + " " + arg + rc + redir

    for _ in range(count):
        a, b = command(), command()
        # Single stderr writer for a pipeline and no concurrent file writes.
        c = command()
        # Nor a file and a pipe at once: zsh writes to both, and `head` may stop it at any point.
        shown = a.replace(" 1>out", "").replace(" >>abc.txt", "")
        quiet = shown.replace(" --error", "")
        yield rng.choice([
            quiet + " | cat && " + b, b + " && " + quiet + " | cat", b + " && " + quiet + " | cat && " + c,
            b + " || " + quiet + " | cat; " + c, "cd sub && " + b + "; " + quiet + " | cat\n" + c,
            "if " + b + "; then " + c + "; fi; " + quiet + " | cat", "! " + quiet + " | cat; " + b,
            a, "! " + a, a + " && " + b, a + " || " + b, a + "; " + b,
            a + " # note\n " + b, "cat input | " + a, "git --one | " + b,
            "cd sub && " + a + "; X=yes; V=new; " + b,
            "if " + a + "; then V=ok; " + b + "; else X=fail; fi",
            a.replace(" --error", "") + " | cat; " + b, "V=x; " + a + " &&\n  " + b,
            "for f in x y; do " + a + "; done; " + b, "for f in x y; do " + a + " && " + b + "; done",
            "for f in x y; do " + quiet + "; done | cat; " + b, "(cd sub && " + a + "); " + b,
            "{ " + a + "; " + b + "; } || " + c, "( " + a + " ) 2>err; " + b,
            ". ./env; " + a + "; " + b, ". ./strict; " + a + " || " + b, "set -e; " + a + "; " + b,
            "set -euo pipefail; " + a + "; " + quiet + " | cat; " + b,
            a + "; echo $?; " + quiet + " | cat; echo $?; " + b,
            "V=$(" + quiet + " | cat) && " + b, "while " + a + "; do " + b + "; break; done; " + c,
            quiet + " | " + rng.choice(CUTS) + "; " + b, b + " && " + quiet + " | " + rng.choice(CUTS) + "; echo $?",
            quiet + " | " + rng.choice(CUTS) + " | " + rng.choice(CUTS) + " || " + b,
            "set -o pipefail; " + quiet + " | " + rng.choice(CUTS) + " && " + b,
            shown + " 2>&1 | " + rng.choice(CUTS) + "; echo ${PIPESTATUS[0]} $?; " + b,
            "(" + a + "); " + b, "(" + a + " && " + b + ") || " + c,
            "[[ -n $V ]] && " + a + "; " + b, "eval 'V=e'; " + a + "; false | true; " + b,
        ])


MODES = {
    "default": ["claude", "default"],
    "bypass": ["claude", "bypassPermissions"],
    "codex": ["codex", "default"],
}


def rewrite(tool, raw, mode):
    """What the hook makes of the line. Bytes that are no text cannot reach it: JSON holds text."""
    agent, permission = MODES[mode]
    given = json.dumps({"tool_name": "Bash", "permission_mode": permission, "cwd": "/",
                        "tool_input": {"command": raw.decode("utf-8", "replace")}})
    result = subprocess.run([tool, "hook", agent], input=given.encode(), capture_output=True, timeout=10,
                            env=dict(PATH=os.environ["PATH"], HOME="/nonexistent", NEPHRON_HOME="/nonexistent/nephron"))
    if result.returncode or result.stderr:
        raise AssertionError((raw[:500], result.returncode, result.stderr))
    if not result.stdout:
        return raw
    return json.loads(result.stdout)["hookSpecificOutput"]["updatedInput"]["command"].encode()


def freeze(result):
    return result[0], result[1], tuple(sorted(result[2].items()))


def differential(tool, scripts, root):
    shells = [path for name in ("bash", "zsh") if (path := shutil.which(name))]
    if not shells:
        raise RuntimeError("no bash or zsh")
    changed = dict.fromkeys(MODES, 0)
    for script in scripts:
        variants = {}
        for mode in changed:
            edited = rewrite(tool, script.encode(), mode).decode()
            if edited != script:
                changed[mode] += 1
                assert rewrite(tool, edited.encode(), mode) == edited.encode(), edited
            variants.setdefault(edited, []).append(mode)
        for shell in shells:
            for edited, modes in variants.items():
                if script == edited:
                    continue
                functions = "" if modes == ["codex"] else FUNCTIONS
                before = run(shell, root, script, functions)
                after = run(shell, root, edited, functions)
                if before != after and "| tee" in script and "| head" in script:
                    # How much tee writes to its file before it finds that head reads no more is a matter of time, with
                    # nephron and without. One file has to be the start of the other.
                    if before[:2] == after[:2] and before[2].keys() == after[2].keys() and all(
                            x.startswith(after[2][name]) or after[2][name].startswith(x) for name, x in before[2].items()):
                        continue
                if before != after and "| tail" in script and freeze(after) in {
                        freeze(run(shell, root, script, functions)) for _ in range(60)}:
                    # The tail of uutils 0.10 now and then miscounts what it gets in pieces, without nephron as well.
                    continue
                if before != after:
                    print(shell, modes, repr(script), "->", repr(edited))
                    for what, x, y in zip(("exit", "combined output", "files"), before, after):
                        if x != y:
                            print(what, x, y)
                    raise AssertionError("shell behavior changed")
    assert all(n > len(scripts) // 3 for n in changed.values())
    print(f"{', '.join(shells)}: {len(scripts)} scripts per shell, "
          f"changed: {changed}")


def fuzz(tool, scripts, rng, count):
    alphabet = "abgit rg;|&(){}[]$`!<>:/=?~#'\"\\\n\t0😀中"
    seeds = scripts + ["git <<-'EOF'\n\tgit x\n\tEOF\nls", "git $((1<<2))",
                       "git diff; git status", "grep $'a\\nb' || rg --error",
                       "if git x; then git y; fi", "git 2>&1; rg foo"]
    changed = 0
    for n in range(count):
        mode = list(MODES)[n % 3]
        for raw in (rng.randbytes(rng.randrange(512)),
                    "".join(rng.choices(alphabet, k=rng.randrange(160))).encode()):
            out = rewrite(tool, raw, mode)
            assert out == raw or rewrite(tool, out, mode) == out, (raw, out)
        line = rng.choice(seeds)
        for _ in range(rng.randint(1, 6)):
            i = rng.randrange(len(line) + 1)
            fragment = rng.choice(["", rng.choice(alphabet), "git ", "\\\n",
                                   " 2>&1 ", "&&", ";rg ", "<<", " # "])
            line = line[:i] + fragment + line[i + rng.randrange(4):]
        raw = line.encode()
        if n % 5 == 0:
            i = rng.randrange(len(raw) + 1)
            raw = raw[:i] + rng.randbytes(2) + raw[i:]
        out = rewrite(tool, raw, mode)
        if raw != out:
            changed += 1
            assert rewrite(tool, out, mode) == out, (raw, out)
    for raw in [b"git " + b"a" * 1048576, b"if " * 12000, b"git;" * 12000,
                b"\xffgit", b"git \0 x", b"git " + b"\\" * 100000]:
        for mode in MODES:
            rewrite(tool, raw, mode)
    print(f"{count} random bytestrings, {count} UTF-8 strings, {count} mutations "
          f"({changed} changed), 6 boundary cases")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("tool", type=Path)
    parser.add_argument("--seed", type=int, default=3749)
    parser.add_argument("--lines", type=int, default=300)
    parser.add_argument("--fuzz", type=int, default=600)
    args = parser.parse_args()
    rng = random.Random(args.seed)
    scripts = list(examples(rng, args.lines))
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        install(root / "bin")
        differential(args.tool.resolve(), scripts, root)
    fuzz(args.tool.resolve(), scripts, rng, args.fuzz)


if __name__ == "__main__":
    main()

