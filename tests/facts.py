"""Which facts of an output are still in its shorter form?

Shorter forms say things once: `src/{a.ts,b.ts}` holds the path `src/a.ts`, and a line `12:x` under the heading
`src/a.ts` holds `src/a.ts:12:x`. `unfold` says it all again, as a reader does without thinking. It never adds what is
not there."""
import re

BRACES = re.compile(r"(?<![^\s])([^\s{}]*)\{([^{}\s]*,[^{}]*)\}")
RANGE = re.compile(r"^(\S*?)(\d+)(\S*) \.\.\. (\S*?)(\d+)(\S*) \((\d+) names, no number missing\)$")
PLACES = re.compile(r"^  (\S+)((?: \d+:\d+(?: \([^)]*\))?)+)$")
HEADED = re.compile(r"^(\d+)([:-])(.*)$")


def unfold(text):
    more = []
    heading = None
    lines = text.split("\n")
    for i, line in enumerate(lines):
        for m in BRACES.finditer(line):
            more += [m[1] + name for name in m[2].split(",")]
        if m := RANGE.match(line):
            wide = len(m[2])
            more += [f"{m[1]}{n:0{wide}}{m[3]}" for n in range(int(m[2]), int(m[5]) + 1)]
        if m := PLACES.match(line):
            more += [f"{m[1]}:{place}" for place in re.findall(r"\d+:\d+", m[2])]
        # A heading stands alone at the start of the output or after a blank line.
        if not line:
            heading = None
        elif heading is None and (i == 0 or not lines[i - 1]) and not HEADED.match(line):
            heading = line
        elif heading:
            more.append(f"{heading}:{line}")
    return text + "\n" + "\n".join(more)


def flat(text):
    return " ".join(text.split())


def lost(facts, text, more=""):
    """The facts that `text`, or `more`, lacks. A fact that is a list stands for any one of its spellings. Blanks count
    as one, since a shorter form may drop the padding of a table."""
    whole = unfold(text) + "\n" + more
    blank = flat(whole)
    out = []
    for fact in facts:
        ways = fact if isinstance(fact, list) else [fact]
        if not any(w in whole or flat(w) in blank for w in ways):
            out.append(ways[0])
    return out
