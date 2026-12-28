"""Every case of git, search, ls, find, fd, tree, cat, wc and curl: its command, and the state it runs in.

git cases change their folder, so each gets a copy: `state` is bash, with the words of states.sh, run in an empty folder.
The other commands only read, and run in the built lab itself.
"""

CASES = {}
# git writes the time of a commit into its hash: with this one the hashes are the same on every machine.
DATES = {"GIT_AUTHOR_DATE": "1738100000 +0100", "GIT_COMMITTER_DATE": "1738100000 +0100"}
HISTORY = "the last commits, with made-up authors"


def git(name, cmd, state, folder="shop", note=None):
    if folder in ("t3code", "effect-smol"):
        about = f"{folder}: " + (f"{HISTORY}; {note}" if note else HISTORY)
    else:
        about = f"{folder}: see bench/lab/folders/cases.py for what was done to it before"
    CASES["git/" + name] = {"cmd": cmd, "state": state, "folder": folder, "about": about, "env": DATES}


def reads(family, name, cmd, folder, note="as it is"):
    source, _, below = folder.removeprefix("pub/").removeprefix("tpl/").partition("/")
    source = source.removesuffix("-prod").removesuffix("-sql")
    CASES[f"{family}/{name}"] = {"cmd": cmd, "state": None, "folder": folder, "about": f"{source}{'/' + below if below else ''}: {note}", "env": {}}


# status
git("status-clean", "git status", "shop")
git("status-many", "git status", "shop; many")
git("status-short-many", "git status --short", "shop; many")
git("status-sb-ahead-behind", "git status -sb", 'shop; origin; theirs; ci x 2>/dev/null || true; echo "export const x = 1;" > src/x.ts; ci "feat: x"; git fetch -q; echo 1 >> README.md')
git("status-ahead-behind", "git status", 'shop; origin; theirs; echo "export const x = 1;" > src/x.ts; ci "feat: x"; git fetch -q')
git("status-untracked-only", "git status", "shop; mkdir -p out tools; for i in $(seq 1 45); do echo $i > page-$i.html; done; echo a > tools/a.sh")
git("status-porcelain-clean", "git status --porcelain", "shop")
git("status-detached", "git status", "shop; git checkout -q HEAD~3; echo 1 >> README.md")
git("status-merge-conflict", "git status", "shop; tick; git merge feature/discount || true")
git("status-rebase-conflict", "git status", "shop; git switch -q feature/discount; git rebase main || true")
git("status-cherry-pick", "git status", "shop; tick; git cherry-pick feature/discount~1 || true; echo 1 > scratch.txt")
git("status-large", "git status", "project t3code; for f in $(git ls-files 'apps/web/src/*' | head -90); do echo '// x' >> $f; done; git rm -q -r .plans; git mv scripts tools; rm -r apps/marketing", "t3code", "a line added to 90 files, .plans removed and scripts renamed in the index, apps/marketing deleted")
git("status-not-a-repo", "git status", "mkdir plain", "plain")
# diff
git("diff-small", "git diff", "shop; sed -i 's/toFixed(2)/toFixed(3)/' src/price.ts")
git("diff-several", "git diff", "shop; many")
git("diff-cached", "git diff --cached", "shop; many")
git("diff-empty", "git diff", "shop")
git("diff-stat", "git diff --stat HEAD", "shop; many")
git("diff-whitespace", "git diff", "shop; sed -i 's/  return/\\treturn   /' src/stock.ts; printf 'no newline' >> README.md; sed -i 's/$/\\r/' src/version.ts")
git("diff-rename-mode-binary", "git diff --cached", "shop; head -c 3000 /dev/zero | tr '\\0' 'a' > logo.bin; printf '\\0\\1' >> logo.bin; git add logo.bin; ci 'chore: a logo'; printf '\\2\\0' >> logo.bin; git mv src/stock.ts src/inventory.ts; sed -i 's/inStock/countOf/' src/inventory.ts; chmod +x README.md; git add -A")
git("diff-conflict", "git diff", "shop; tick; git merge feature/discount || true")
git("diff-lockfile", "git diff", "project effect-smol; for f in pnpm-lock.yaml package.json packages/ai/openai/package.json packages/ai/anthropic/package.json; do git show HEAD~65:$f > $f; done", "effect-smol", "the lock file and three package.json of 65 commits before")
git("diff-large-range", "git diff HEAD~3 HEAD", "project t3code 83", "t3code", "83 commits before the last one")
git("diff-very-large", "git diff HEAD~12 HEAD -- apps", "project t3code 37", "t3code", "37 commits before the last one")
git("diff-stat-large", "git diff --stat HEAD~25", "project effect-smol", "effect-smol", "")
git("diff-name-status", "git diff --name-status HEAD~10", "project t3code", "t3code", "")
git("diff-bad-revision", "git diff mian..HEAD", "shop")
# log
git("log-default", "git log", "shop")
git("log-default-n5-long-bodies", "git log -5", "project t3code", "t3code", "")
git("log-default-long", "git log -60", "project t3code", "t3code", "")
git("log-oneline-20", "git log --oneline -20", "project t3code", "t3code", "")
git("log-oneline-all", "git log --oneline", "project t3code", "t3code", "")
git("log-stat", "git log --stat -4", "project t3code", "t3code", "")
git("log-p", "git log -p -2", "project t3code 21", "t3code", "21 commits before the last one")
git("log-graph-all", "git log --graph --oneline --all --decorate", "shop")
git("log-merges-graph", "git log --graph -4", "shop")
git("log-one-file", "git log --oneline -- packages/contracts/src/terminal.ts", "project t3code", "t3code", "")
git("log-empty-range", "git log origin/main..HEAD", "shop; origin")
git("log-format", 'git log -8 --format="%h %ad %an %s" --date=short', "project t3code", "t3code", "")
# show
git("show-commit", "git show HEAD~2", "shop")
git("show-merge", "git show HEAD", "shop")
git("show-stat", "git show --stat HEAD~4", "project t3code 30", "t3code", "30 commits before the last one")
git("show-large", "git show HEAD~2", "project t3code", "t3code", "")
git("show-file", "git show HEAD:src/cart.ts", "shop")
git("show-tag", "git show v1.1.0 --stat", "shop")
# commit / add
git("commit-ok", 'git commit -m "feat: prices with three decimals"', "shop; many")
git("commit-am-nothing", 'git commit -am "wip"', "shop")
git("commit-nothing-staged", 'git commit -m "wip"', "shop; echo 1 >> README.md; echo 2 > new.txt")
git("commit-hook-output", 'git commit -am "docs: more words"', 'shop; echo 1 >> README.md; hook pre-commit $\'#!/bin/sh\\necho "Checking format (3 files)"\\necho "  README.md 2ms"\\necho "warning: package.json has no license" >&2\\necho "All checks passed in 0.4s"\'')
git("commit-hook-fails", 'git commit -am "Docs more words"', 'shop; echo 1 >> README.md; hook pre-commit $\'#!/bin/sh\\necho "lint: 1 file"\\necho "src/price.ts:9:3 error  Unexpected console statement  no-console" >&2\\necho "pre-commit: 1 error, the commit is refused" >&2\\nexit 1\'')
git("commit-amend", 'git commit --amend -m "chore: name the version 1.1"', "shop; echo 1 >> README.md; git add .")
git("commit-many-files", 'git commit -am "refactor: a comment everywhere"', "project t3code; for f in $(git ls-files 'apps/*/src/*.ts' | head -120); do echo '// x' >> $f; done; git rm -q -r .plans; git mv scripts tools", "t3code", "a line added to 120 files, .plans removed and scripts renamed")
git("add-crlf-warning", "git add -A", "shop; git config core.autocrlf input; for f in a b c; do printf 'x\\r\\ny\\r\\n' > src/$f.ts; done")
git("add-ignored", "git add debug.log src/price.ts", "shop; echo x > debug.log")
git("add-pathspec-error", "git add src/prices.ts", "shop")
git("add-silent", "git add -A", "shop; many")
# remotes
git("fetch-news", "git fetch", "shop; origin; theirs feature/shipping")
git("fetch-nothing", "git fetch", "shop; origin")
git("pull-fast-forward", "git pull", "shop; origin; theirs")
git("pull-up-to-date", "git pull", "shop; origin")
git("pull-conflict", "git pull --no-rebase", 'shop; origin; theirs; sed -i \'s/"1.1.0"/"2.0.0"/\' src/version.ts; ci \'feat!: version two\'')
git("pull-divergent-refused", "git pull", "shop; origin; theirs; echo 1 > a.txt; ci 'chore: a'")
git("push-ok", "git push", "shop; origin; echo 1 > a.txt; ci 'chore: a'")
git("push-new-branch", "git push -u origin feature/discount", "shop; origin; git push -q origin --delete feature/discount; git fetch -q --prune")
git("push-rejected", "git push", "shop; origin; theirs; echo 1 > a.txt; ci 'chore: a'")
git("push-no-upstream", "git push", "shop; origin; git switch -q -c feature/new")
git("push-hook-refused", "git push origin main", 'shop; origin; hook pre-push $\'#!/bin/sh\\necho "Refused: nobody pushes to main here. Push a branch, and open a pull request." >&2\\nexit 1\'; echo 1 > a.txt; ci \'chore: a\'')
git("push-up-to-date", "git push", "shop; origin")
# rebase, cherry-pick, merge
git("rebase-ok", "git rebase main", "shop; git switch -q spike/old-idea; echo 'export const z = 1;' > src/z.ts; ci 'feat: z'; echo 2 >> src/z.ts; ci 'feat: more z'")
git("rebase-conflict", "git rebase main", "shop; git switch -q feature/discount")
git("rebase-dirty", "git rebase main", "shop; git switch -q feature/discount; echo 1 >> README.md")
git("cherry-pick-ok", "git cherry-pick feature/x", "shop; git switch -q -c feature/x spike/old-idea; echo 1 > src/x.ts; ci 'feat: an x'; git switch -q main")
git("cherry-pick-conflict", "git cherry-pick feature/discount~1", "shop")
git("merge-ff", "git merge feature/more", "shop; git switch -q -c feature/more; echo 1 > src/more.ts; sed -i '2,4d' src/tax.ts; ci 'feat: more'; git switch -q main")
git("merge-conflict", "git merge feature/discount", "shop")
git("merge-ok-commit", "git merge --no-edit feature/y", "shop; git switch -q -c feature/y spike/old-idea; echo 1 > src/y.ts; ci 'feat: a y'; git switch -q main")
git("merge-abort-untracked", "git merge feature/more", "shop; git switch -q -c feature/more; echo 1 > src/more.ts; ci 'feat: more'; git switch -q main; echo mine > src/more.ts")
# branches, stash, worktree
git("checkout-detached", "git checkout HEAD~3", "shop")
git("checkout-error", "git checkout feature/none", "shop")
git("checkout-blocked", "git checkout feature/discount", "shop; echo '// mine' >> src/price.ts")
git("switch-new", "git switch -c fix/rounding", "shop; echo 1 >> README.md")
git("switch-tracking", "git switch main", "shop; origin; theirs; git fetch -q; git switch -q -c other; echo 1 >> README.md")
git("branch-a", "git branch -a", "shop; origin; theirs feature/shipping; git fetch -q")
git("branch-vv", "git branch -vv", "shop; origin; theirs; git fetch -q; git branch -q -u origin/feature/readme feature/readme; git push -q origin --delete feature/readme")
git("branch-delete-refused", "git branch -d feature/discount", "shop")
git("stash-push", "git stash", "shop; many")
git("stash-list", "git stash list", 'shop; for i in 1 2 3; do echo $i >> README.md; git stash push -q -m "try $i"; done; echo 4 >> README.md; git stash -q')
git("stash-pop-conflict", "git stash pop", 'shop; sed -i \'s/"1.1.0"/"1.1.1"/\' src/version.ts; git stash -q; sed -i \'s/"1.1.0"/"1.3.0"/\' src/version.ts; ci \'chore: 1.3\'')
git("worktree-list", "git worktree list", "shop; git worktree add -q ../shop-discount feature/discount; git worktree add -q --detach ../shop-look HEAD~4; git worktree lock ../shop-look")
git("worktree-add", "git worktree add ../shop-fix -b fix/stock", "shop")
git("worktree-add-error", "git worktree add ../shop-two feature/discount", "shop; git worktree add -q ../shop-discount feature/discount")
git("reset-mixed", "git reset HEAD~1", "shop; echo 1 >> README.md")
git("reset-hard", "git reset --hard HEAD~2", "shop; many")
git("ls-files-large", "git ls-files", "project t3code", "t3code", "")
git("ls-files-others", "git ls-files --others --exclude-standard", "shop; many")
git("blame", "git blame src/price.ts", "shop")
git("tag-list", "git tag -n", "shop; git tag v1.0.0 HEAD~6; git tag v0.9.0 HEAD~9")
git("remote-v", "git remote -v", "shop; origin")
git("rev-parse", "git rev-parse HEAD", "shop")

# search
T3 = "pub/t3code"
SMOL = "pub/effect-smol"
for name, cmd in (
    ("rg-n-few-hits", "rg -n 'localeCompare' apps/web"),
    ("rg-n-hundreds", "rg -n 'Schema.Struct' packages apps"),
    ("rg-n-one-file", "rg -n 'export' packages/shared/src/git.ts"),
    ("rg-no-line-numbers", "rg 'Schema.Struct' packages/contracts/src/git.ts packages/contracts/src/provider.ts apps/server"),
    ("rg-l-files", "rg -l 'Schema.Literals'"),
    ("rg-c-counts", "rg -c 'className' apps/web"),
    ("rg-i-word", "rg -n -i -w 'timeout' apps"),
    ("rg-context-C3", "rg -n -C 3 'class .* extends' packages apps/server/src/persistence apps/server/src/git"),
    ("rg-context-A5-one-file", "rg -n -A 5 'export const' apps/server/src/provider/codexCliVersion.ts"),
    ("rg-context-B2", "rg -n -B 2 'throw new Error' packages apps"),
    ("rg-glob-tests", "rg -n -g '*.test.ts' 'describe\\(' packages apps/desktop apps/server/src/git"),
    ("rg-glob-exclude-md", "rg -n 'worktree' -g '!*.md' -g '!*.test.ts' packages/contracts apps/server/src/persistence"),
    ("rg-alternation-defs", "rg -n 'export (const|function|class|type|interface) ' packages/contracts/src/orchestration.ts"
     " packages/contracts/src/provider.ts packages/contracts/src/git.ts packages/shared"),
    ("rg-no-match", "rg -n 'definitelyNotHere42' packages"),
    ("rg-regex-error", "rg -n 'foo(bar' packages"),
    ("rg-missing-path", "rg -n 'resolveModelSlug' packages/shared packages/does-not-exist"),
    ("rg-o-only-matching", "rg -no 'VITE_[A-Z_]+' scripts"),
    ("rg-files-list", "rg --files apps/web/src"),
    ("rg-multiple-patterns-heading", "rg --heading -n -e 'Layer.succeed' -e 'Layer.effect' apps/server/src/persistence apps/server/src/provider apps/server/src/git"),
    ("rg-json-stats", "rg -n --stats 'Layer.provide' apps/server/integration apps/server/src/provider"),
):
    reads("search", name, cmd, T3)
reads("search", "rg-long-lines-lockfile", "rg -n '@types/node' --no-ignore -g 'pnpm-lock.yaml' -g 'package.json' .", SMOL)
for name, cmd, folder in (
    ("grep-rn-few", "grep -rn 'etag' lib/", "express"),
    ("grep-rn-hundreds", "grep -rn 'app.use(' test", "express"),
    ("grep-rn-include", "grep -rn --include='*.py' 'def test_' tests", "flask"),
    ("grep-rn-context", "grep -rn -A 3 -B 1 'raise RuntimeError' src/flask", "flask"),
    ("grep-n-one-file", "grep -n 'def ' src/flask/app.py", "flask"),
    ("grep-no-match", "grep -rn 'asyncio.TaskGroup' src", "flask"),
    ("grep-missing-file", "grep -n 'router' lib/router.js lib/application.js", "express"),
    ("grep-rl", "grep -rl 'res.json' .  --include=*.js", "express"),
    ("grep-binary-match", "grep -rn 'flask' docs/_static .git/index README.md", "flask"),
    ("grep-rc-zero-counts", "grep -rc 'unwrap()' src", "hyperfine"),
    ("grep-ril-E", "grep -rniE 'deprecat(ed|ion)' lib docs", "commander.js"),
):
    reads("search", name, cmd, "pub/" + folder)

# ls
reads("ls", "small", "ls", T3 + "/packages/shared")
reads("ls", "la-small", "ls -la", T3 + "/packages/shared")
for name, cmd in (
    ("root", "ls"),
    ("la-root", "ls -la"),
    ("l-medium", "ls -l apps/web/src"),
    ("R-src", "ls -R packages apps/desktop apps/marketing -I node_modules"),
    ("several-folders", "ls packages/shared packages/contracts packages/shared/src docs scripts"),
    ("la-several", "ls -la scripts packages/contracts/src apps/desktop/src"),
    ("missing-path", "ls packages/nope"),
    ("missing-and-found", "ls packages/shared/src packages/nope apps/desktop"),
):
    reads("ls", name, cmd, T3)
reads("ls", "la-medium-src", "ls -la packages/effect/test", SMOL)
reads("ls", "medium", "ls packages/effect/test", SMOL)
reads("ls", "glob-files", "ls -1 packages/{sql,tools}/*/package.json", SMOL)
reads("ls", "lt-head", "ls -lath packages | head -8", SMOL)
reads("ls", "large-pnpm-store", "ls node_modules/.pnpm", SMOL + "-prod", "after pnpm install --prod")
reads("ls", "la-large-logs", "ls -la logs", "own", "900 daily log files")
reads("ls", "very-large-lines", "ls events", "own", "1400 json files")
reads("ls", "spaces", "ls photos", "own", "names with spaces")
reads("ls", "la-spaces-links", "ls -la photos", "own", "names with spaces, a broken link")
reads("ls", "R-permission-denied", "ls -lR vault", "own", "one sub-folder cannot be read")
reads("ls", "empty", "ls photos/raw", "own", "an empty folder")

# find, fd, tree
reads("find", "name-ts", "find apps/server/src/orchestration packages -name '*.test.ts' -not -path '*/node_modules/*'", T3)
reads("find", "large", "find apps packages -type f -not -path '*/node_modules/*'", T3)
reads("find", "missing-path", "find packages/nope -name x", T3)
reads("find", "none", "find packages/shared -name '*.py'", T3)
reads("find", "ls-size", "find scripts -type f -size +4k -ls", T3)
reads("find", "with-node-modules", "find . -name package.json -path '*node_modules*' -maxdepth 6", SMOL + "-sql", "after pnpm install --prod of packages/sql/*")
reads("find", "permission", "find vault -type f", "own", "one sub-folder cannot be read")
reads("fd", "ext-ts", "fd -e ts . packages/shared apps/web/src/hooks", T3)
reads("fd", "many", "fd . apps/web/src", T3)
reads("fd", "none", "fd definitelynothere", T3)
reads("fd", "error", "fd '(' packages", T3)
reads("tree", "package", "tree packages/shared apps/marketing -I node_modules", T3)
reads("tree", "L2", "tree -L 2 -I node_modules", SMOL)
reads("tree", "large", "tree apps packages -I node_modules --dirsfirst", T3)
reads("tree", "missing", "tree packages/nope", T3)

# cat, wc
reads("cat", "source", "cat apps/server/src/orchestration/commandInvariants.ts", T3)
reads("cat", "source-large", "cat apps/server/src/codexAppServerManager.ts", T3)
reads("cat", "json", "cat apps/web/package.json", T3)
reads("cat", "markdown", "cat .plans/16c-pr89-remediation-checklist.md", T3)
reads("cat", "missing", "cat packages/shared/src/models.ts", T3)
reads("cat", "two-files", "cat tstyche.config.json pnpm-workspace.yaml", SMOL)
reads("cat", "sed-range", "sed -n '1,60p' apps/server/src/open.ts", T3)
reads("cat", "minified-js", "cat node_modules/.pnpm/uuid@8.3.2/node_modules/uuid/dist/umd/uuidv5.min.js", SMOL + "-prod", "after pnpm install --prod; the file is of the package uuid")
reads("cat", "json-lock", "cat package-lock.json", "tpl/kiosk", "a small npm package")
reads("cat", "log-repeats", "cat app.log", "own", "a server log")
reads("wc", "l-many", "wc -l apps/web/src/*.ts", T3)
reads("wc", "one", "wc README.md", T3)
reads("wc", "missing", "wc -l README.md NOPE.md", T3)

# curl needs no folder, but one of them writes a file: they get the empty one. All but `refused` need the network when they run.
for name, cmd in (
    ("small-page", "curl -s https://example.com"),
    ("head", "curl -sI https://example.com"),
    ("progress", "curl https://example.com -o page.html"),
    ("refused", "curl http://127.0.0.1:9/"),
    ("json-404", "curl -sS https://registry.npmjs.org/nobody-here-not-a-package-42"),
    ("json-api", "curl -s https://registry.npmjs.org/-/package/typescript/dist-tags"),
):
    reads("curl", name, cmd, "")
    CASES["curl/" + name]["about"] = "empty: an empty folder"
