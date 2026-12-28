#!/usr/bin/env python3
"""Runs nephron's filters on a folder of captured outputs, and says what each saves and whether the facts survive.

    tests/try.py dist/nephron tests/cases[/<family>[/<case>]] [-v] [--check]

With --check it prints only what is wrong, and fails: a crash, a longer output, a fact gone without a notice, a case whose
source is not in sources.json.

A case is a folder with `cmd` (the shell words), `cwd` (a source, a folder in it, and what was done there before), `out`, `err`,
`merged`, `code`, and `facts.json`:
`must` lists what an agent has to find in the output. A list in `must` stands for any one of its spellings.
The outputs are replayed through the pipe form, so nothing is run again.
"""
import json, os, pathlib, subprocess, sys, tempfile

from facts import lost as kept
from shellwords import words


def cases(root):
    root = pathlib.Path(root)
    return sorted(p.parent for p in root.rglob("cmd"))


def unknown(root):
    """Cases and sources that do not say where they come from, or under which licence."""
    here = pathlib.Path(__file__).resolve().parent
    sources = json.loads((here / "sources.json").read_text())
    for name, source in sources.items():
        if "url" in source and not ("licence" in source and (here.parent / source.get("notice", "-")).is_file()):
            yield f"sources.json: {name} has no licence, or no notice in tests/licences"
        if "url" not in source and "made" not in source:
            yield f"sources.json: {name} is neither from somewhere nor made for these tests"
    for case in cases(root):
        named = (case / "cwd").read_text().split(":")[0].split("/")[0].strip()
        if named not in sources:
            yield f"{case}: its source `{named}` is not in tests/sources.json"


def main():
    nephron, root = os.path.abspath(sys.argv[1]), sys.argv[2]
    verbose, check = "-v" in sys.argv, "--check" in sys.argv
    wrong = count = 0
    total_in = total_out = 0
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, NEPHRON_HOME=home)
        for case in cases(root):
            cmd = (case / "cmd").read_text().strip()
            raw = (case / "merged").read_bytes()
            code = (case / "code").read_text().strip() or "0"
            done = subprocess.run([nephron, "filter", code, *words(cmd)], input=raw, capture_output=True, env=env)
            out = done.stdout
            facts = case / "facts.json"
            must = json.loads(facts.read_text()).get("must", []) if facts.exists() else []
            lost = kept(must, out.decode("utf-8", "replace"))
            broken = [m for m in kept(must, raw.decode("utf-8", "replace"))]
            total_in += len(raw)
            total_out += len(out)
            saved = 100 - 100 * len(out) / len(raw) if raw else 0
            mark = "raw" if out == raw else f"{saved:3.0f}%"
            cut = "cut" if b"[nephron: cut" in out else "   "
            real = [f for f in lost if f not in broken]
            count += 1
            if check:
                if done.returncode or done.stderr or len(out) > len(raw) or (real and cut != "cut"):
                    wrong += 1
                    print(f"WRONG {case}: exit {done.returncode}, {len(raw)} -> {len(out)} bytes, lost {real[:3]} {done.stderr[:200]}")
                continue
            print(f"{len(raw):8} {len(out):8} {mark:>5} {cut} {str(case.relative_to(case.parent.parent)):40} {cmd[:70]}")
            if done.returncode or done.stderr:
                print("   !!", done.returncode, done.stderr[:200])
            if real:
                print(f"   LOST {len(real)} of {len(must)}:", *(repr(f)[:100] for f in real[: 50 if verbose else 4]), sep="\n      ")
    if check:
        for fault in unknown(root):
            wrong += 1
            print("WRONG", fault)
        print(f"{count} captured outputs, {wrong} wrong")
        sys.exit(1 if wrong else 0)
    if total_in:
        print(f"{total_in:8} {total_out:8} {100 - 100 * total_out / total_in:4.0f}%")


main()
