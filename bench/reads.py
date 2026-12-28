#!/usr/bin/env python3
"""Does a small model read the short form as well as the original?

    python3 bench/reads.py dist/nephron [--runs 3] [--model haiku] [case...]

It asks `claude`, signed in as you are, questions about captured outputs, once with the original and once with what nephron
makes of it, and compares the answers with the truth. So this one, unlike the rest of the benchmark, uses the network:
it sends the captured outputs of tests/cases below, and nothing else. No tool is allowed to the model.
"""
import argparse, collections, concurrent.futures, json, pathlib, re, shlex, subprocess

HERE = pathlib.Path(__file__).resolve().parent
CASES = HERE.parent / "tests/cases"

# case: [(name of the answer, question, what a right answer matches)]
ASKED = {
    "ls/la-root": [
        ("link", "where the link CLAUDE.md goes", r"^AGENTS\.md$"),
        ("size", "the size of bun.lock, as the output gives it", r"^(250,?408|24[45](\.\d)?\s?K)"),
        ("folder", "whether `assets` is a file or a folder", r"^(folder|directory)"),
        ("largest", "the name of the largest file", r"^bun\.lock$"),
        ("hidden", "the names of the folders that start with a dot, joined by one space, in the order of the alphabet", r"^\.docs/? \.git/? \.github/? \.plans/? \.vscode/?$"),
    ],
    "search/rg-context-B2": [
        ("resume", "file and line, as path:line, of the match that says 'Cannot write to codex app-server stdin.'", r"^apps/server/src/codexAppServerManager\.ts:1302$"),
        ("turn", "file and line, as path:line, of the match that says 'numTurns must be an integer >= 1.'", r"^apps/server/src/codexAppServerManager\.ts:885$"),
        ("context", "whether line 1301 of apps/server/src/codexAppServerManager.ts is a match or context", r"^context"),
        ("near", "file and line, as path:line, of the first match in apps/server/src/workspaceEntries.ts", r"^apps/server/src/workspaceEntries\.ts:303$"),
    ],
    "search/rg-l-files": [
        ("outside", "the full paths of the files that are not in packages, joined by one space, in the order of the alphabet",
         r"^apps/server/src/orchestration/Errors\.ts apps/server/src/persistence/Services/ProjectionTurns\.ts scripts/build-desktop-artifact\.ts$"),
        ("editor", "the full path of editor.ts", r"^packages/contracts/src/editor\.ts$"),
        ("git", "whether packages/contracts/src/git.ts is among the files: yes or no", r"^yes"),
        ("index", "whether packages/contracts/src/index.ts is among the files: yes or no", r"^no"),
    ],
    "tsc/check-several-files": [
        ("member", "the name that is missing in ./clock.ts", r"^shown$"),
        ("desk", "file and line, as path:line, of the finding in packages/desk", r"^packages/desk/src/tide\.tsx:21"),
        ("total", "how many errors in all", r"^19$"),
        ("log", "the lines with a finding in packages/port/src/log.ts, each line once, joined by one space, in rising order", r"^1 53$"),
    ],
    "git/diff-rename-mode-binary": [
        ("old", "the old path of src/inventory.ts", r"^src/stock\.ts$"),
        ("mode", "the new mode of README.md", r"755$"),
        ("name", "the new name of the function inStock", r"^countOf"),
        ("binary", "the one binary file that changed", r"^logo\.bin$"),
    ],
    "git/diff-several": [
        ("deleted", "the path of the file that was deleted", r"^src/tax\.ts$"),
        ("digits", "how many digits toFixed gives after the change", r"^3"),
        ("file", "the path of the file where toFixed changed", r"^src/price\.ts$"),
        ("added", "the comment added at the end of src/cart.ts", r"later"),
    ],
    "git/log-default": [
        ("author", "the author's name of the commit 'chore: name the version'", r"^Ada Example"),
        ("hash", "the first 7 letters of the hash of 'docs: how to run the tests'", r"^d74dddb"),
        ("when", "the day of 'feat: keep a stock for each article', as YYYY-MM-DD", r"^2025-01-02$"),
        ("ref", "the ticket that 'feat: order what is in the cart' refers to", r"^SHOP-12$"),
    ],
    "git/status-large": [
        ("moved", "the old path of tools/lib/brand-assets.ts", r"^scripts/lib/brand-assets\.ts$"),
        ("page", "what happened to apps/marketing/src/pages/index.astro, in one word", r"^deleted"),
        ("env", "what happened to apps/web/src/env.ts, in one word", r"^modified"),
        ("staged", "whether the change of apps/web/src/env.ts is staged for commit: yes or no", r"^no"),
        ("plans", "whether .plans/11-effect.md is staged for commit as deleted: yes or no", r"^yes"),
    ],
    "vptest/one-failure": [
        ("test", "the name of the failing test", r"cuts a long headline between two words"),
        ("where", "file and line, as path:line, of the failed expectation", r"packages/port/src/notice\.test\.ts:21"),
        ("passed", "how many tests passed", r"^279$"),
        ("received", "the last word that was received, before the …", r"^of"),
    ],
    "playwright/all-fail-navigation": [
        ("why", "the net:: error code that made 'adds a mug' fail", r"ERR_UNSAFE_PORT"),
        ("where", "the line of shop.e2e.ts where the second failure happened", r"^7$"),
        ("failed", "how many tests failed", r"^3$"),
        ("third", "the full name of the third failing test, without the file and the numbers", r"shows the mugs"),
    ],
    "git/diff-very-large": [
        ("whole", "whether the output shows every changed line: yes or no", {"raw": r"^yes", "nephron": r"^no"}),
        ("first", "the path of the first changed file", r"^apps/server/src/orchestration/Layers/ProviderCommandReactor\.ts$"),
        ("import", "the type that this first file no longer imports", r"^ProviderServiceTier$"),
    ],
}


def short(tool, case):
    given = CASES / case
    command = shlex.split((given / "cmd").read_text().split("|")[0])
    done = subprocess.run([tool, "filter", (given / "code").read_text().strip(), *command],
                          input=(given / "merged").read_bytes(), capture_output=True, check=True)
    return done.stdout.decode("utf-8", "replace")


def ask(model, case, text):
    asked = "\n".join(f'- "{name}": {what}' for name, what, _ in ASKED[case])
    command = (CASES / case / "cmd").read_text().strip()
    prompt = (f"You ran `{command}`. This is exactly what the tool gave you:\n\n<output>\n{text}\n</output>\n\n"
              f'Answer from it with one JSON object of strings and nothing else. Write "unknown" for what it does not tell.\n{asked}')
    done = subprocess.run(["claude", "-p", "--model", model, "--strict-mcp-config", "--tools", "", "--no-session-persistence"],
                          input=prompt, capture_output=True, text=True, timeout=300, cwd="/tmp")
    found = re.search(r"\{.*\}", done.stdout, re.S)
    try:
        return json.loads(found[0])
    except (TypeError, ValueError):
        return {}


def main():
    options = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    options.add_argument("nephron")
    options.add_argument("cases", nargs="*", default=list(ASKED))
    options.add_argument("--runs", type=int, default=3)
    options.add_argument("--model", default="haiku")
    given = options.parse_args()
    right, wrong, size = collections.Counter(), collections.Counter(), {}
    jobs = []
    for case in given.cases or list(ASKED):
        texts = {"raw": (CASES / case / "merged").read_text(errors="replace"), "nephron": short(given.nephron, case)}
        size[case] = [len(t.encode()) for t in texts.values()]
        jobs += [(case, form, text) for form, text in texts.items() for _ in range(given.runs)]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        answers = list(pool.map(lambda job: ask(given.model, job[0], job[2]), jobs))
    for (case, form, _), answer in zip(jobs, answers):
        for name, _, truth in ASKED[case]:
            said = str(answer.get(name, "(nothing)")).strip().strip("`")
            if re.search(truth[form] if isinstance(truth, dict) else truth, said, re.I):
                right[case, form] += 1
            else:
                wrong[case, form, name, said[:80]] += 1
    print(f"{'case':34} {'bytes':>7} {'nephron':>7}   right of {given.runs} runs: original, nephron")
    for case in size:
        of = len(ASKED[case]) * given.runs
        print(f"{case:34} {size[case][0]:7} {size[case][1]:7}   {right[case, 'raw']:3}/{of} {right[case, 'nephron']:3}/{of}")
    of = sum(len(ASKED[case]) for case in size) * given.runs
    print(f"{'all':50}   {sum(n for (_, f), n in right.items() if f == 'raw'):3}/{of} {sum(n for (_, f), n in right.items() if f == 'nephron'):3}/{of}")
    for (case, form, name, said), n in sorted(wrong.items()):
        print(f"  {form} {case} {name}: {said!r}{f' {n} times' if n > 1 else ''}")


if __name__ == "__main__":
    main()
