#!/usr/bin/env python3
"""How much nephron would have saved an agent, from the session files Claude Code keeps.

    python3 bench/mix.py dist/nephron ~/.claude/projects/<folder> [<folder> ...] [--json]

It reads every Bash call and what the agent was shown of its output, asks nephron what its hook would have made of the
line, and replays the output through nephron where that can be done: when one command wrote all of it. In a line of
several nobody can tell afterwards which bytes are whose. There it looks for blocks that tell by themselves what they
are, search results, `ls -l`, a diff, a status, and replays those: what the other commands wrote counts as not shortened.

It prints numbers only, runs none of the commands, writes nothing, and sends nothing anywhere. For that it gives nephron
a NEPHRON_HOME that does not exist, /nonexistent, whatever yours is: nothing is kept for `nephron show`, and `nephron gain` does not
count the replay. Do not run it as root, which could make that folder.
"""
import collections, json, os, pathlib, re, subprocess, sys

FILTER = re.compile(r"nephron pipe ([a-z0-9-]+)")
# What writes nothing, or a line: the rest of the output is that of the other commands.
SILENT = {"cd", "export", ".", "source", "set", "echo", "printf", "true", ":", "sleep", "mkdir", "[", "[[", "test", "wait",
          "cp", "mv", "rm", "touch", "chmod", "kill", "do", "done", "then", "fi", "else", "for", "if", "while"}
READS = {"cat", "sed", "head", "tail", "awk", "nl", "less", "bat"}
ENV = {**os.environ, "NEPHRON_HOME": "/nonexistent"}


def calls(path):
    """(line, what the agent read, whether it failed) for every Bash call, once: a session taken up again writes
    its past into the file a second time."""
    asked, done = {}, set()
    for raw in open(path, errors="replace"):
        try:
            entry = json.loads(raw)
        except ValueError:
            continue
        content = (entry.get("message") or {}).get("content") if isinstance(entry, dict) else None
        for part in content if isinstance(content, list) else []:
            if part.get("type") == "tool_use" and part.get("name") == "Bash":
                asked[part["id"]] = part["input"].get("command", "")
            elif part.get("type") == "tool_result" and part.get("tool_use_id") in asked.keys() - done:
                done.add(part["tool_use_id"])
                body = part.get("content") or ""
                if isinstance(body, list):
                    body = "\n".join(p.get("text", "") for p in body)
                yield asked.pop(part["tool_use_id"]), body, bool(part.get("is_error"))


def pipelines(line):
    """For every pipeline of a line that writes something: its first program, and the filter nephron put behind it."""
    line = re.sub(r"<<-?\s*(['\"]?)(\w+)\1.*?\n\2(?=\n|$)", " ", line, flags=re.S)
    line = re.sub(r"\$'(?:\\.|[^'\\])*'|'[^']*'|\"(?:\\.|[^\"\\])*\"", "Q", line, flags=re.S)
    line = re.sub(r"\$\([^()]*\)|`[^`]*`", "Q", line)
    line = re.sub(r"\(set -o pipefail; |set [-+]o pipefail( &&|;)", " ", line)
    out = []
    for piece in re.split(r"&&|\|\||[;\n]", line):
        words = [w for w in re.split(r"[\s(){}]+", piece) if w and not re.match(r"^\w+=", w)]
        while words and words[0] in ("do", "then", "else", "if", "while", "!"):
            words.pop(0)
        if words and os.path.basename(words[0]) not in SILENT and not re.search(r"(?<![0-9&])>[^&]", piece):
            key = FILTER.search(piece)
            out.append((os.path.basename(words[0]), key and key[1]))
    return out


BLOCKS = [
    ("search", re.compile(r"(?:[\w.@+-]+/)*[\w.@+-]+\.\w+[:-]\d+[:-]|--$"), ["rg", "-n", "x"]),
    ("ls", re.compile(r"total \d+$|[-dlbcps][-rwxsStT]{9}[.+@]? +\d+ "), ["ls", "-la"]),
    ("git-status", re.compile(r"\t(?:modified|deleted|new file|renamed|both \w+): "), ["git", "status"]),
    ("git-diff", re.compile(r"diff --git |[ +\-@\\]|(?:index|new file|deleted file|similarity|rename|old mode|new mode|Binary) "), ["git", "diff"]),
]


def blocks(body):
    """The parts of an output that say by their looks what they are: (name, command, text)."""
    lines = body.split("\n")
    i = 0
    while i < len(lines):
        for name, looks, command in BLOCKS:
            j = i
            if name != "git-diff" or lines[i].startswith("diff --git "):
                while j < len(lines) and looks.match(lines[j][:300]):
                    j += 1
            if j - i > 1:
                yield name, command, "\n".join(lines[i:j]) + "\n"
                i = j
                break
        else:
            i += 1


def main():
    args = [a for a in sys.argv[1:] if a != "--json"]
    if len(args) < 2:
        sys.exit(__doc__)
    nephron = os.path.abspath(args[0])
    files = [f for a in args[1:] for f in ([pathlib.Path(a)] if os.path.isfile(a) else sorted(pathlib.Path(a).rglob("*.jsonl")))]
    kinds = collections.defaultdict(lambda: [0, 0])  # name -> lines, bytes read
    keys = collections.defaultdict(lambda: [0, 0, 0])  # filter -> runs, from, to
    found = collections.defaultdict(lambda: [0, 0, 0])  # kind of block -> blocks, from, to
    for path in files:
        for line, body, failed in calls(path):
            size = len(body.encode("utf-8", "replace"))
            new = subprocess.run([nephron, "rewrite", line], capture_output=True, env=ENV)
            wrote = pipelines(new.stdout.decode("utf-8", "replace") if new.returncode == 0 else line)
            filters = [key for _, key in wrote if key]
            if "<persisted-output>" in body[:200]:
                kind = "too long, the agent got a preview"
            elif not filters:
                kind = "only reads files" if wrote and {name for name, _ in wrote} <= READS else "nothing for nephron in it"
            elif len(wrote) == 1:
                kind = "one command, replayed"
                # Claude Code's own first line.
                text = re.sub(r"^Exit code \d+\n", "", body) if failed else body
                raw = text.encode("utf-8", "replace")
                done = subprocess.run([nephron, "pipe", filters[0]], input=raw, capture_output=True, env=ENV)
                row = keys[filters[0]]
                row[0] += 1
                row[1] += len(raw)
                row[2] += len(done.stdout)
            else:
                kind = "several commands, some for nephron"
                for name, command, text in blocks(body):
                    raw = text.encode("utf-8", "replace")
                    done = subprocess.run([nephron, "filter", "0", *command], input=raw, capture_output=True, env=ENV)
                    row = found[name]
                    row[0] += 1
                    row[1] += len(raw)
                    row[2] += len(done.stdout)
            kinds[kind][0] += 1
            kinds[kind][1] += size
    lines, total = sum(k[0] for k in kinds.values()), sum(k[1] for k in kinds.values())
    saved, inside = (sum(a - b for _, a, b in rows.values()) for rows in (keys, found))
    if "--json" in sys.argv:
        print(json.dumps({"files": len(files), "lines": lines, "bytes": total, "kinds": kinds, "replayed": keys,
                          "blocks": found, "saved": saved, "saved_in_blocks": inside}))
        return
    share = lambda n, of: f"{100 * n / of:.1f}%" if of else "-"
    print(f"{len(files)} session files, {lines} shell lines, {total} bytes read by the agent\n")
    for name, (n, size) in sorted(kinds.items(), key=lambda k: -k[1][1]):
        print(f"  {name:34} {n:6} lines {share(n, lines):>6}  {size:10} bytes {share(size, total):>6}")
    for title, rows in ("replayed", keys), ("blocks in the others", found):
        print(f"\n  {title:20} {'runs':>5} {'from':>9} {'to':>9}   less")
        for name, (n, a, b) in sorted(rows.items(), key=lambda k: k[1][2] - k[1][1]):
            print(f"  {name:20} {n:5} {a:9} {b:9} {share(a - b, a):>6}")
    print(f"\n  Saved: {saved} bytes in the replays and {inside} in the blocks, {share(saved + inside, total)} of all the agent read.")


if __name__ == "__main__":
    main()
