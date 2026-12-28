#!/usr/bin/env python3
"""Do the words of nephron's short form still say the same thing together?

    python3 tests/relations.py dist/nephron tests/cases[/<family>[/<case>]]

tests/facts.py asks whether a word is still there. An output in which every `+` had become a `-` would pass. So this reads the original and
the short form each with a reader of its own, and compares what they say: which line was added to or taken from which file, which file is
staged, which hit is in which file at which line, which commit has which subject, which paths a list has. Where nephron cut something, what is left has to be a true part
of the original, and the number that it gives for the rest has to be right. Nobody else's short form is read here: it is a test of nephron, not a comparison."""
import json, os, pathlib, re, subprocess, sys, tempfile

from grades import first_command
from shellwords import words

MORE = re.compile(r"^… (\d+) more changed lines? in this file$")
LEFT = re.compile(r"^… (\d+) more lines? in this file$")
BRACES = re.compile(r"^(.*?)\{([^{}]*,[^{}]*)\}(.*)$")


def spread(text):
    """`src/{a.ts,b.ts}` as two paths."""
    m = BRACES.match(text)
    return [m[1] + name + m[3] for name in m[2].split(",")] if m else [text]


# Diffs: {file: [(heading of the hunk, changed line), ...]}, and how many are said to be missing.


def diffs(text):
    said, missing, name, hunk, signs = {}, {}, None, None, 1
    commit = ""
    for line in text.split("\n"):
        if m := re.match(r"(?:commit )?([0-9a-f]{10})[0-9a-f]* ?", line):
            commit, name, hunk = m[1], None, None
        if m := re.match(r"diff --(?:git .* [a-z\d]/|cc |git .* )(.*)$", line):
            name, hunk = commit + " " + m[1], None
        elif m := re.match(r"diff .*rename to ([^,]*)", line):
            name, hunk = commit + " " + m[1], None
        elif m := re.match(r"diff (?:--cc )?(.*?), (?:[0-9a-f,]+\.\.|old mode|new file|deleted file|mode )", line):
            name, hunk = commit + " " + m[1], None
        elif m := re.match(r"(@@+) ", line):
            hunk, signs = line, len(m[1]) - 1
            continue
        elif m := MORE.match(line):
            missing[name] = int(m[1])
        elif hunk and re.search(r"[+-]", line[:signs]):
            said[name].append((hunk, line))
        elif hunk and line and line[0] not in " \\":
            hunk = None
        if name:
            said.setdefault(name, [])
    return said, missing


def same_diffs(raw, short):
    if m := re.search(r"^Changed lines in each of (\d+) files:$", short, re.M):
        known, _ = diffs(raw)
        for line in short[m.end():].split("\n"):
            for one in spread(line):
                if (n := re.match(r"(.*):(\d+)$", one)) and f" {n[1]}" in known and len(known[f" {n[1]}"]) != int(n[2]):
                    yield f"{n[1]} has {len(known[' ' + n[1]])} changed lines, not {n[2]}"
        return
    was, _ = diffs(raw)
    now, missing = diffs(short)
    if set(was) != set(now):
        yield f"other files: {sorted(set(was) ^ set(now))[:4]}"
    for name in set(was) & set(now):
        a, b = was[name], now[name]
        for (hunk, line), (as_hunk, as_line) in zip(a, b):
            if hunk != as_hunk or line != as_line and not (as_line.endswith("…") and line.startswith(as_line[:-1])):
                yield f"{name}: `{line[:80]}` in {hunk[:40]} became `{as_line[:80]}` in {as_hunk[:40]}"
                break
        if len(a) != len(b) + missing.get(name, 0):
            yield f"{name}: {len(a)} changed lines, {len(b)} shown and {missing.get(name, 0)} said to be missing"


# Status, stat, lists


def status(text):
    said, section = [], ""
    for line in text.split("\n"):
        if re.match(r"\S.*:$", line):
            section = line
        elif m := re.match(r"\t(\w[\w ]*: +)?(.*)$|([ MADRCUT?!]{2}) (.*)$", line):
            state, path = (m[1] or "").strip(), m[2]
            if m[3]:
                section, state, path = "", m[3], m[4]
            said += [(section, state, one) for one in spread(path)]
        elif line.strip() and not re.match(r"  \(|\[nephron: ", line):
            said.append(line)
    return sorted(map(str, said))


def stats(text):
    return [(m[1].rstrip(), m[2]) for m in re.finditer(r"^ (\S.*?) +\| +(\d+|Bin [^\n]*)", text, re.M)]


def paths(text):
    return sorted(one for line in text.split("\n") if line and not line.startswith("[nephron: ") for one in spread(line))


def same_paths(raw, short):
    was = paths(raw)
    counted = re.findall(r"^(.*/): (\d+) files?$", short, re.M)
    if not counted:
        if was != paths(short):
            yield f"other paths: {sorted(set(was) ^ set(paths(short)))[:4]}"
    elif sum(int(n) for _, n in counted) != len(was):
        yield f"{len(was)} paths, and the folders add up to {sum(int(n) for _, n in counted)}"


# Searches: {file: [(line number, `:` or `-`, text), ...]}


def hits(text, headed):
    said, missing, name = {}, {}, None
    files = {m[1] for m in re.finditer(r"^([^\s:][^:\n]*):\d+:", text, re.M)}
    for i, line in enumerate(lines := text.split("\n")):
        if headed and (not line or line == "--"):
            name = name if line else None
            continue
        if headed and name is None and line and (i == 0 or not lines[i - 1]) and not re.match(r"(.*?):\d+:|\d+[:-]", line):
            name = line
            continue
        if headed and name and (m := LEFT.match(line)):
            missing[name] = int(m[1])
        elif headed and name and (m := re.match(r"(\d+)([:=-])(.*)$", line)):
            said.setdefault(name, []).append((m[1], m[2], m[3]))
        elif m := re.match(r"([^\s:][^:]*):(\d+):(.*)$", line):
            said.setdefault(m[1], []).append((m[2], ":", m[3]))
        else:
            for file in files:
                if m := re.match(re.escape(file) + r"([-=])(\d+)\1(.*)$", line):
                    said.setdefault(file, []).append((m[2], m[1], m[3]))
    return said, missing


def same_hits(raw, short):
    if "\nLines found in each file:\n" in "\n" + short:
        return
    was, _ = hits(raw, False)
    now, missing = hits(short, True)
    if set(was) != set(now):
        yield f"other files: {sorted(set(was) ^ set(now))[:4]}"
    for name in set(was) & set(now):
        a, b = sorted(was[name]), sorted(now[name])
        whole = {(n, mark, text) for n, mark, text in a}
        for n, mark, text in b:
            if (n, mark, text) not in whole and not any(n == x and mark == y and (cut := re.match(r"(.*)… \(\d+ bytes\)$", text)) and z.startswith(cut[1]) for x, y, z in a):
                yield f"{name}:{n}{mark}{text[:80]} is not in the original"
        if len(a) != len(b) + missing.get(name, 0):
            yield f"{name}: {len(a)} lines, {len(b)} shown and {missing.get(name, 0)} said to be missing"


# Histories: [(hash, subject), ...]


def commits(text):
    said, lines = [], text.split("\n")
    for i, line in enumerate(lines):
        if m := re.match(r"commit ([0-9a-f]{7})", line):
            subject = next((one.strip() for one in lines[i + 1:] if re.match(r" {2,}\S", one)), "")
            said.append((m[1], subject))
        elif m := re.match(r"([0-9a-f]{10}) \d{4}-\d\d-\d\d", line):
            said.append((m[1][:7], lines[i + 1].strip() if i + 1 < len(lines) else ""))
    return said


def faults(command, raw, short):
    first = first_command(command)
    while first[:1] == ["git"] and len(first) > 1 and first[1].startswith("-"):
        first = [first[0], *first[3 if first[1] in ("-C", "-c") else 2:]]
    name, verb = first[0], first[1] if len(first) > 1 else ""
    if name == "git" and verb in ("diff", "show", "log"):
        yield from same_diffs(raw, short)
        if stats(raw) != stats(short):
            yield "other numbers in the summary of files"
        if verb == "log" and commits(raw) != commits(short) and "the rest, " not in short:
            yield "other commits, or other subjects"
    elif name == "git" and verb == "status":
        if status(raw) != status(short):
            yield f"another status: {sorted(set(status(raw)) ^ set(status(short)))[:4]}"
    elif name in ("find", "fd") or first[:2] == ["git", "ls-files"] or name == "rg" and ("--files" in first or "-l" in first):
        yield from same_paths(raw, short)
    elif name in ("rg", "grep") and re.search(r"^[^\s:]+:\d+:", raw, re.M):
        yield from same_hits(raw, short)


def itself():
    """This check has to notice what the count of facts does not."""
    diff = "diff --git a/a.ts b/a.ts\nindex 1111111..2222222 100644\n--- a/a.ts\n+++ b/a.ts\n@@ -1,2 +1,2 @@\n-old\n+new\n same\n"
    short = "diff a.ts, 1111111..2222222 100644\n@@ -1,2 +1,2 @@\n-old\n+new\n same\n"
    found = "src/a.ts:1:one\nsrc/a.ts:2:two\nsrc/b.ts:3:three\n"
    state = "Changes to be committed:\n\tmodified:   a.ts\n\nChanges not staged for commit:\n\tmodified:   b.ts\n"
    for command, raw, good, bad in [
        ("git diff", diff, short, short.replace("-old\n+new", "+old\n-new")),
        ("git diff", diff, short, short.replace("+new\n", "")),
        ("rg -n x", found, "src/a.ts\n1:one\n2:two\n\nsrc/b.ts:3:three\n", "src/a.ts\n1:one\n\nsrc/b.ts:2:two\nsrc/b.ts:3:three\n"),
        ("git status", state, state, state.replace("a.ts", "c.ts").replace("b.ts", "a.ts").replace("c.ts", "b.ts")),
        ("fd .", "src/a\nsrc/b\n", "src/{a,b}\n", "src/{a,c}\n"),
    ]:
        assert not list(faults(command, raw, good)), (command, list(faults(command, raw, good)))
        assert list(faults(command, raw, bad)), (command, bad)


def main():
    itself()
    nephron, root = os.path.abspath(sys.argv[1]), pathlib.Path(sys.argv[2])
    read = wrong = 0
    with tempfile.TemporaryDirectory() as home:
        for case in sorted(p.parent for p in root.rglob("cmd")):
            command, raw = (case / "cmd").read_text().strip(), (case / "merged").read_bytes()
            done = subprocess.run([nephron, "filter", (case / "code").read_text().strip(), *words(command)], input=raw, capture_output=True, env=dict(os.environ, NEPHRON_HOME=home))
            if done.stdout == raw:
                continue
            read += 1
            for fault in faults(command, raw.decode("utf-8", "replace"), done.stdout.decode("utf-8", "replace")):
                wrong += 1
                print(f"WRONG {case}: {fault}")
    print(f"{read} short forms read back, {wrong} faults")
    sys.exit(1 if wrong else 0)


if __name__ == "__main__":
    main()
