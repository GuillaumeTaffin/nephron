"""How much does an agent need each fact of an output? The rules are in docs/grading.md; this applies them.

    python3 tests/grades.py tests/cases[/<family>[/<case>]] [-v]    how many facts have which grade; -v: each of them

It cuts the raw output into spans with a grade each, finds where a fact stands, and takes the highest grade there. What no rule
speaks of is needed. `facts.json` can overrule it: {"grades": {"<fact>": ["sometimes", "<why>"]}}."""
import collections, json, os, pathlib, re, shlex, sys

NEEDED, SOMETIMES, NOISE = "needed", "sometimes", "noise"
RANK = {NOISE: 0, SOMETIMES: 1, NEEDED: 2}
LONG, HITS, COMMITS = 60, 100, 30
ERROR = re.compile(r"error|warn|fatal|fail|refus|reject|conflict|denied|cannot|can't|not found|No such|panic|deprecat", re.I)
WRITTEN = re.compile(r"(^|/)(pnpm-lock\.yaml|package-lock\.json|yarn\.lock|bun\.lock|Cargo\.lock|uv\.lock|poetry\.lock|go\.sum|package\.lock)$|\.min\.(js|css)$")

# A line is a list of spans (from, to, grade); a later span wins where two overlap. None: all of it is needed.


def whole(line, grade):
    return [(0, len(line), grade)]


def spans(line, default, *found):
    """The whole line has the grade `default`, but for the groups of a match: (match, group, grade)."""
    return whole(line, default) + [(*m.span(group), grade) for m, group, grade in found if m and m[group] is not None]


# git


def named(path, words):
    return any(w == path or path.endswith("/" + w) for w in words)


class Diff:
    """Follows a diff line by line: which file it is in, and how many columns of signs a hunk has."""

    def __init__(self, words):
        self.words, self.path, self.signs = words, "", 1
        self.around = NEEDED if any(re.match(r"-U\d|--unified|-W$|--function-context|--word-diff", w) for w in words) else SOMETIMES

    def line(self, line):
        if m := re.match(r"diff --(?:git a/.* b/|cc |combined )(.*)$", line):
            self.path, self.signs = m[1], 1
            return whole(line, NEEDED)
        if line.startswith("index "):
            return whole(line, NOISE)
        if m := re.match(r"(@@+) ", line):
            self.signs = len(m[1]) - 1
            return whole(line, NEEDED)
        if line.startswith(("+++", "---", "\\")) or not line:
            return whole(line, NEEDED)
        if re.search(r"[+-]", line[: self.signs]):
            return whole(line, SOMETIMES if WRITTEN.search(self.path) and not named(self.path, self.words) else NEEDED)
        return whole(line, self.around if line[0] == " " else NEEDED)


STAT = re.compile(r"^ (.+?) +\| +(\d+|Bin.*?)( [+-]+)?$")
TOTAL = re.compile(r"^ ?(\d+ files? changed)(.*)$")


def stat(line, numbers=NEEDED):
    """One line of a summary of changes, or None when it is something else."""
    if m := STAT.match(line):
        return spans(line, NEEDED, (m, 2, numbers), (m, 3, NOISE))
    if m := TOTAL.match(line):
        return spans(line, NEEDED, (m, 2, numbers))
    if re.match(r" (create mode|delete mode|rename|copy|mode change) ", line):
        return whole(line, NEEDED)


def number_asked(words):
    for i, w in enumerate(words):
        if m := re.match(r"^(?:-n|-|--max-count=)(\d+)$", w):
            return int(m[1])
        if w in ("-n", "--max-count") and i + 1 < len(words) and words[i + 1].isdigit():
            return int(words[i + 1])


def git_log(lines, words, body=SOMETIMES):
    if any(w.startswith(("--format", "--pretty")) for w in words):
        yield from (None for _ in lines)
        return
    chosen = any(".." in w or w == "--" or re.match(r"--(since|until|after|before|author|grep|follow)|-[SGL]", w) for w in words[1:])
    limit = number_asked(words) or (10**9 if chosen else COMMITS)
    graph, short, diff = "--graph" in words, "--oneline" in words, Diff(words)
    n, state, breaking = 0, "", False
    for line in lines:
        bare = re.sub(r"^[|\\/_* ]+(?=commit [0-9a-f]{7,}|Merge:|Author:|Date:|    |[0-9a-f]{7,} )", "", line) if graph else line
        shift = len(line) - len(bare)
        if short and re.match(r"[0-9a-f]{7,} ", bare):
            n, state, out = n + 1, "head", whole(bare, NEEDED)
        elif m := re.match(r"commit ([0-9a-f]{7,10})([0-9a-f]*)(.*)", bare):
            n, state, breaking = n + 1, "head", False
            out = spans(bare, NEEDED, (m, 2, NOISE if "--no-abbrev-commit" not in words else NEEDED))
        elif state != "diff" and re.match(r"(Merge|Author|AuthorDate|Commit|CommitDate|Date): ", bare):
            out = whole(bare, NEEDED if graph and bare.startswith("Merge") else SOMETIMES)
        elif bare.startswith("diff --") or state == "diff":
            state, out = "diff", diff.line(bare)
        elif made := stat(bare):
            out = made
        elif bare.startswith("    ") and bare.strip():
            breaking = breaking or "BREAKING CHANGE" in bare
            out = whole(bare, NEEDED if state == "head" or breaking else body)
            state = "body"
        else:
            out = whole(bare, SOMETIMES if bare.strip() else NOISE)
        yield [(a + shift, b + shift, g if n <= limit else min(g, SOMETIMES, key=RANK.get)) for a, b, g in out]


def git_show(lines, words):
    if any(":" in w for w in words[1:]) or not lines or not re.match(r"(commit|tag) ", lines[0]) and "--oneline" not in words:
        yield from (None for _ in lines)
        return
    start = next((i for i, line in enumerate(lines) if re.match(r"commit [0-9a-f]{7,}", line)), len(lines))
    for line in lines[:start]:
        yield whole(line, SOMETIMES if re.match(r"(Tagger|Date): ", line) else NEEDED)
    yield from git_log(lines[start:], ["log", *words[1:], "-1000000"], NEEDED)


def git_diff(lines, words):
    diff = Diff(words)
    for line in lines:
        yield stat(line) or diff.line(line)


def git_status(lines, words):
    for line in lines:
        if re.match(r"\s*\((use|fix) ", line):
            yield whole(line, NOISE)
        elif m := re.match(r"(?:nothing added|no changes added) to commit( .*)$", line):
            yield spans(line, NEEDED, (m, 1, NOISE))
        else:
            yield None


def git_commit(lines, words):
    if not any(re.match(r"\[.+ [0-9a-f]{7,}\]", line) for line in lines):
        yield from git_status(lines, words)
        return
    for line in lines:
        if made := stat(line, SOMETIMES):
            yield made
        elif re.match(r" Date:", line) or re.search(r"pass|success|✔|\bok\b|done", line, re.I) and not ERROR.search(line) and line[0] != "[":
            yield whole(line, NOISE)
        else:
            yield None


def git_moves(lines, words):
    """push, fetch, pull, merge, rebase, cherry-pick, checkout, switch, reset, stash"""
    advice = False
    conflict = any("CONFLICT" in line or "could not apply" in line for line in lines)
    for line in lines:
        if m := re.match(r"You are in 'detached HEAD' state(.*)$", line):
            advice = True
            yield spans(line, NEEDED, (m, 1, NOISE))
            continue
        if re.match(r"HEAD is now at|Switched to|Previous HEAD", line):
            advice = False
        if made := stat(line, SOMETIMES):
            yield made
        elif advice or re.match(r"(remote: )?(Enumerating|Counting|Compressing|Writing|Delta|Resolving|Total) ", line) or re.match(r"(Auto-merging|Merge made by|Note: switching)|\s*\(use ", line):
            yield whole(line, NOISE)
        elif line.startswith("hint: "):
            yield whole(line, NOISE if conflict else SOMETIMES)
        elif re.match(r"Fast-forward$|Previous HEAD|    git ", line):
            yield whole(line, SOMETIMES)
        elif m := re.match(r"HEAD is now at [0-9a-f]+( .*)$", line):
            yield spans(line, NEEDED, (m, 1, SOMETIMES))
        else:
            yield None


def git_refs(lines, words):
    asked = NEEDED if any(re.match(r"-v+$|--verbose|-n", w) for w in words) else SOMETIMES
    for line in lines:
        if m := re.match(r"[*+ ] (\S+|\(.*?\)) +([0-9a-f]{7,}) (?:\[.*?\] )?(.*)$", line):
            yield spans(line, NEEDED, (m, 2, asked), (m, 3, asked))
        elif m := re.match(r"/\S+ +([0-9a-f]{7,})", line):
            yield spans(line, NEEDED, (m, 1, SOMETIMES))
        else:
            yield None


# Listings and searches

ROW = re.compile(r"^([-dlbcps][-rwxsStT]{9}[.+@]?) +(\d+) (\S+) +(\S+) +([\d.,]+[KMGT]?) (\w{3} +\d+ +[\d:]+|[\d-]+ [\d:.]+(?: [+-]\d+)?) (.*)$")


def notice(line):
    return re.match(r"[\w./-]+: .*(No such|denied|cannot|not |error)", line) or line.startswith("[fd error]")


def ls(lines, words):
    letters = "".join(w[1:] for w in words if re.match(r"^-[a-zA-Z0-9]+$", w))
    rows = [ROW.match(line) for line in lines]
    entries = sum(bool(line.strip()) and not notice(line) and not re.match(r"total \d|.*:$", line) and not (m and m[7] in (".", "..")) for line, m in zip(lines, rows))
    name = SOMETIMES if entries > LONG else NEEDED
    owners = {(m[3], m[4]) for m in rows if m}
    size = NEEDED if set(letters) & set("Shs") or "--sort=size" in words else SOMETIMES
    date = NEEDED if set(letters) & set("tuc") or any(re.match(r"--(sort=time|time|full-time)", w) for w in words) else SOMETIMES
    for line, m in zip(lines, rows):
        if line in (".", "..") or m and m[7] in (".", "..") or "l" in letters and re.match(r"total \d+$", line):
            yield whole(line, NOISE)
        elif m:
            owner = NEEDED if len(owners) > 1 else SOMETIMES
            yield spans(line, name, (m, 1, SOMETIMES), (m, 2, NOISE), (m, 3, owner), (m, 4, owner), (m, 5, size), (m, 6, date))
        else:
            yield whole(line, NEEDED if notice(line) or re.match(r".*:$", line) else name)


def listing(lines, words):
    name = SOMETIMES if sum(bool(line.strip()) and not notice(line) for line in lines) > LONG else NEEDED
    for line in lines:
        yield whole(line, NEEDED if notice(line) else name)


def tree(lines, words):
    drawn = re.compile(r"^((?:[│ \u00a0]+|├── |└── )+)")
    name = SOMETIMES if sum(bool(drawn.match(line)) for line in lines) > LONG else NEEDED
    for line in lines:
        m = drawn.match(line)
        yield spans(line, name, (m, 1, NOISE)) if m else None


def search(lines, words):
    letters = "".join(w[1:] for w in words if re.match(r"^-[a-zA-Z0-9]+$", w))
    if set(letters) & set("lcL") or any(w in ("--files", "--count", "--files-with-matches") for w in words):
        yield from listing(lines, words)
        return
    hit = re.compile(r"^(?:(.+?):)?(\d+):")
    numbered = any(hit.match(line) for line in lines)
    if sum(bool(hit.match(line)) if numbered else bool(line) for line in lines) <= HITS:
        yield from (None for _ in lines)
        return
    seen, head = collections.Counter(), ""
    for line in lines:
        m = hit.match(line) if numbered else re.match(r"^([^\s:]+):", line)
        if m and m[1]:
            head = m[1]
        elif not m and line and not re.match(r"(.*?-)?\d+-|--$", line):
            head = line  # `rg --heading`: the name of a file on a line of its own
        seen[head] += bool(m)
        yield whole(line, SOMETIMES if seen[head] > 1 else NEEDED)


# Tests, checkers, builds, installs

CODE = re.compile(r"^\s*(?:[│|] +)?(?:\d+ *[|│┆]|[|│·:] *[~^─┬╭╰▲-]* *$|[|:] {2,}[^\s^~])")
ADVICE = re.compile(r"^\s*(?:= *)?(?:help|note|hint)\b:?", re.I)
RULE = re.compile(r"clippy::\w+|index\.html#\w+|#\[(?:warn|deny|allow)\([\w:]+\)\]")
PASSED = re.compile(r"^\s*(✓|√|✔|ok \d+ - |PASSED|test .* \.\.\. ok$|\S+\.py [.sxX]+ +\[)")
# What only this program writes on its way.
WAY = {
    "cargo": r"\s*(Compiling|Checking|Downloading|Downloaded|Updating|Locking|Running|Finished|Doc-tests) |running \d+ tests?",
    "pytest": r"(platform |rootdir|plugins|cachedir|configfile|collected|collecting)|=+ test session starts",
    "vitest": r"\s*(Start at|RUN ) ", "vp": r"\s*(Start at|RUN |transforming|rendering chunks|computing gzip)",
    "npm": r"npm notice|.*(looking for funding|npm fund|run `npm audit)", "pnpm": r"Progress: resolved [\d, a-z]+$|\++$|(· )?Lockfile is up to date",
    "playwright": r"Running \d+ tests? using",
}


def report(program):
    way = re.compile(WAY.get(program, r"(?!)"))

    def how(lines, words):
        picked = any(w in ("-k", "-t", "--grep", "-g") for w in words)
        for line in lines:
            if PASSED.match(line):
                yield whole(line, SOMETIMES if picked else NOISE)
            elif way.match(line) and not re.search(r"error|fail|panic", line, re.I):
                yield whole(line, NOISE)
            elif re.match(r"\s*Duration ", line) or re.match(r"\s+(at |❯ ).*node_modules/", line) or re.match(r"\s*(dist|build)/\S+ +[\d.]+ kB", line):
                yield whole(line, SOMETIMES)
            elif CODE.match(line) or ADVICE.match(line):
                yield whole(line, SOMETIMES) + [(*m.span(), NEEDED) for m in RULE.finditer(line)]
            elif m := re.search(r"\^+ (help: .*)$", line) or re.match(r"Done in (\S+ using pnpm v.*)$", line):
                yield spans(line, NEEDED, (m, 1, SOMETIMES))
            else:
                yield None
    return how


def everything(lines, words):
    yield from (None for _ in lines)


GIT = {"log": git_log, "show": git_show, "diff": git_diff, "status": git_status, "commit": git_commit, "ls-files": listing, "grep": search,
       **dict.fromkeys("push fetch pull merge rebase cherry-pick checkout switch reset stash revert restore".split(), git_moves),
       **dict.fromkeys("branch worktree tag".split(), git_refs)}
PROGRAMS = {"ls": ls, "tree": tree, **dict.fromkeys("find fd fdfind".split(), listing), **dict.fromkeys("rg grep egrep fgrep".split(), search),
            **{p: report(p) for p in "vitest vp jest playwright pytest tsc effect-tsgo oxlint eslint cargo just make npm pnpm yarn blood ruff mypy go".split()}}


def first_command(cmd):
    """The words of the first command on the line, without what only starts it: `timeout 60`, `pnpm exec`, `mise exec --`."""
    lex = shlex.shlex(cmd, posix=True, punctuation_chars="|&;<>")
    lex.whitespace_split, lex.commenters = True, ""
    words = []
    for word in lex:
        if re.fullmatch(r"[|&;]+", word):
            break
        words.append(word)
    while words:
        first, after = os.path.basename(words[0]), 1
        if re.match(r"\w+=", words[0]) or first == "env":
            words = words[1:]
            continue
        if first in ("timeout", "nice"):
            while after < len(words) and re.match(r"-|\d", words[after]):
                after += 1
        elif first == "mise" and "--" in words:
            after = words.index("--") + 1
        elif first in ("npx", "bunx", "pnpx") or first in ("pnpm", "npm", "yarn", "bun") and words[1:2] and words[1] in ("exec", "dlx", "x"):
            after = 1 if first in ("npx", "bunx", "pnpx") else 2
            while after < len(words) and words[after].startswith("-"):
                after += 1
        elif not (first == "effect-tsgo" and words[1:2] == ["vp"]):
            return [first, *words[1:]]
        words = words[after:]
    return words


def rule(cmd):
    words = first_command(cmd)
    if words[:1] != ["git"]:
        return PROGRAMS.get(words[0] if words else "", everything), words
    rest = words[1:]
    while rest and rest[0].startswith("-"):
        rest = rest[2 if rest[0] in ("-C", "-c") else 1:]
    if rest[:2] == ["stash", "list"]:
        return everything, rest
    return GIT.get(rest[0] if rest else "", everything), rest


def grades(case):
    """{fact: grade}, for the facts of `must` and `nice`. A fact with several spellings is named by its first."""
    case = pathlib.Path(case)
    given = json.loads((case / "facts.json").read_text())
    raw = (case / "merged").read_bytes().decode("utf-8", "replace")
    how, words = rule((case / "cmd").read_text().strip())
    lines = raw.split("\n")
    known = [s if s is not None else whole(line, NEEDED) for line, s in zip(lines, how(lines, words))]
    out = {}
    for fact in given.get("must", []) + given.get("nice", []):
        ways = fact if isinstance(fact, list) else [fact]
        best = None
        for way in ways:
            for m in re.finditer(re.escape(way), raw):
                row = raw.count("\n", 0, m.start())
                for i, piece in enumerate(way.split("\n")):
                    at = m.start() - raw.rfind("\n", 0, m.start()) - 1 if i == 0 else 0
                    best = max(best or NOISE, at_place(known[row + i], at, at + len(piece)), key=RANK.get)
        out[ways[0]] = best or NEEDED
    out.update({fact: said[0] for fact, said in given.get("grades", {}).items()})
    return out


def at_place(line, a, b):
    """The last span that covers a place wins there; of all the places of a fact, the highest."""
    marks = {}
    for start, end, grade in line:
        marks.update(dict.fromkeys(range(max(a, start), min(b, end)), grade))
    return max(marks.values(), key=RANK.get) if marks else NOISE


def main():
    total = collections.Counter()
    for case in sorted(p.parent for p in pathlib.Path(sys.argv[1]).rglob("facts.json")):
        found = grades(case)
        count = collections.Counter(found.values())
        total += count
        print(f"{case.parent.name}/{case.name}  {dict(count)}  $ {(case / 'cmd').read_text().strip()[:90]}")
        if "-v" in sys.argv:
            for fact, grade in found.items():
                print(f"    {grade:9} {fact[:120]!r}")
    print(dict(total))


if __name__ == "__main__":
    main()
