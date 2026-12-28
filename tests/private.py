#!/usr/bin/env python3
"""Looks for what has no place in a public repository: secrets, home folders, e-mail addresses, hosts of a private network.

    python3 tests/private.py [<folder>]

Captured outputs are full of such things. A list of words of your own (names, projects, machines) can be added in a file
that NEPHRON_PRIVATE_WORDS names. Keep that file elsewhere: it is what nobody should read. One entry a line: `~word` is found
anywhere and in any case, `!text` is allowed where it stands, anything else is found as a whole word or phrase."""
import os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
PATTERNS = {
    "a home folder": r"(?<![\w.-])/(?:home|Users)/(?!(?:you|ann|adaex)\b)[A-Za-z0-9_.-]+",
    "an e-mail address": r"[A-Za-z0-9_.+-]+@(?!example\.(?:com|org)\b)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b",
    "a private key": r"-----BEGIN [A-Z ]*PRIVATE KEY",
    "a token": r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|npm_[A-Za-z0-9]{30,}|sk-[A-Za-z0-9_-]{20,}|xox[abprs]-[\w-]{10,}"
               r"|AKIA[A-Z0-9]{16}|AIza[\w-]{35}|glpat-[\w-]{20}|eyJ[\w-]{10,}\.eyJ[\w-]{10,})",
    "a private address": r"\b(?:10\.\d+|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7]))\.\d+\.\d+\b",
    "a private host": r"\b(?!settings\.)[\w-]+\.(?:ts\.net|local|lan|internal)\b",
}
# Addresses that are no person's. Versions of packages, as in `pnpm@12.26.0`, are none by their form.
FINE = re.compile(r"^(?:git@github\.com|noreply@\S+)$")
# Notices of licences keep the names and addresses they have.
SKIP = re.compile(r"(^|/)licences/")


def files():
    done = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True)
    if done.returncode == 0:
        return [ROOT / name for name in done.stdout.decode().split("\0") if name]
    return [p for p in ROOT.rglob("*") if p.is_file()]


def own_words():
    path = os.environ.get("NEPHRON_PRIVATE_WORDS")
    if not path:
        return [], set(), [], []
    lines = [line for line in pathlib.Path(path).read_text().splitlines() if line.strip()]
    anywhere = [line[1:].lower() for line in lines if line.startswith("~")]
    rest = [line for line in lines if line[0] not in "~!"]
    return (anywhere, {w for w in rest if re.fullmatch(r"[\w.-]+", w)}, [w for w in rest if not re.fullmatch(r"[\w.-]+", w)],
            [line[1:] for line in lines if line.startswith("!")])


def main():
    anywhere, tokens, phrases, allowed = own_words()
    checks = [(what, re.compile(pattern)) for what, pattern in PATTERNS.items()]
    found = count = 0
    for path in files():
        name = str(path.relative_to(ROOT))
        if path.is_symlink() or not path.is_file():
            continue
        count += 1
        # The name of a file tells as much as its text.
        text = name + "\n" + path.read_bytes().decode("utf-8", "replace")
        for fine in allowed:
            text = text.replace(fine, "_" * len(fine))
        low = text.lower()
        hits = [(w, low.find(w)) for w in anywhere if w in low]
        hits += [(w, text.find(w)) for w in tokens.intersection(re.findall(r"[\w-]+(?:\.[\w-]+)*", text))]
        hits += [(w, text.find(w)) for w in phrases if w in text]
        if not SKIP.search(name):
            hits += [(f"{what}: {m[0]}", m.start()) for what, p in checks for m in p.finditer(text) if not FINE.match(m[0])]
        for what, at in hits:
            found += 1
            print(f"{name}:{text.count(chr(10), 0, at)}: {what}")
    print(f"{count} files, {found} findings, {len(anywhere) + len(tokens) + len(phrases)} words of your own")
    sys.exit(1 if found else 0)


main()
