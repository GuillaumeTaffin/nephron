"""Which facts of an output are still in its shorter form, for both tools?

`tests/facts.py` reads the short forms of nephron. This adds those of rtk, so that neither is blamed for a spelling."""
import os
import re
import sys

sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests"))
import facts

ANSI = re.compile(r"\x1b\[[0-9;]*m")
PREFIX = re.compile(r"^(.+/) \((\d+) files?\)$")
STAT_RENAME = re.compile(r"(?<!\S)(\S*?)\{([^{}]*?) => ([^{}]*?)\}(\S*)")
CONFLICT = {"UU": "both modified", "AA": "both added", "DD": "both deleted",
            "DU": "deleted by us", "UD": "deleted by them",
            "AU": "added by us", "UA": "added by them"}


def compact(lines):
    """Read explicit path prefixes, diffstat renames and Git status codes."""
    prefix, left = "", 0
    paths = remote = False
    for i, line in enumerate(lines):
        if m := PREFIX.match(line):
            prefix, left = m[1], int(m[2])
        elif left and line and not line.startswith(("+", "...")):
            yield prefix + line
            left -= 1
        else:
            left = 0
        if re.fullmatch(r"\d+F \d+D:", line):
            paths = True
        elif paths and (m := re.match(r"^(\S+/) (.+)$", line)):
            for name in m[2].split():
                yield m[1] + name
        if " => " in line and (m := STAT_RENAME.search(line)):
            old, new = (m[1] + name + m[4] for name in (m[2], m[3]))
            yield f"rename from {old}\nrename to {new}\nrenamed: {old} -> {new}"
        if re.match(r"^R[ M] .+ -> ", line):
            yield "renamed: " + line[3:]
        if line[:2] in CONFLICT and line[2:3] == " ":
            yield "Unmerged paths: unmerged"
            yield CONFLICT[line[:2]] + ": " + line[3:]
        if line.lower() == "not a git repository":
            yield "not a git repository"
        if line == "ok (up-to-date)":
            yield "Already up to date"
        if re.fullmatch(r"ok \d+ files? \+\d+ -\d+", line):
            yield line[3:].split(" +")[0] + " changed"
        if line.startswith("clean ") and "nothing to commit" in line:
            yield "nothing to commit, working tree clean"
        remote = remote and line.startswith("    ") or line.startswith("  remote-only (")
        if remote and line.startswith("    "):
            yield "remotes/origin/" + line.strip()
        if line == "ok" and len(lines) == 1:
            yield "Done in"
        if line == "ok stashed":
            yield "Saved"
        if line.startswith("ok HEAD ") and re.fullmatch(r"[0-9a-f]{7,40}", line[8:]):
            yield "detached HEAD"
        if re.match(r"^\* \S+\.\.\.\S+ \[ahead \d+, behind \d+\]", line):
            yield "diverged"
        if line.startswith("*   ") and i + 1 < len(lines) and lines[i+1].strip() == "|\\":
            # A two-parent merge with both immediate parents actually drawn.
            graph = [s for s in lines[i+2:i+8] if s.strip() not in ("| |", "|/")]
            if len(graph) >= 2:
                right = re.match(r"^\| \* ([0-9a-f]{7,40}) ", graph[0])
                left_parent = re.match(r"^\* \| ([0-9a-f]{7,40}) ", graph[1])
                if right and left_parent:
                    yield left_parent[1] + " " + right[1]


def lost(wanted, text, command=""):
    """The facts of `wanted` that `text` lacks."""
    clean = ANSI.sub("", text)
    more = [clean, *compact(clean.splitlines())]
    # The agent sees the command beside the answer. A single glob gives the folder of each name that wc printed.
    if m := re.fullmatch(r"wc -l ([\w./-]+/)\*\.\w+", command):
        for line in text.splitlines():
            if count := re.fullmatch(r"\s*(\d+) ([^/\s]+)", line):
                more.append(count[1] + " " + m[1] + count[2])
    if re.fullmatch(r"wc [\w./]+", command) and re.fullmatch(r"\d+L \d+W \d+B", text.strip()):
        more.append(command[3:])
    return facts.lost(wanted, text, "\n".join(more))
