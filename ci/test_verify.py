"""`just verify` against throwaway repositories, with a GitHub that is a folder of files."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, unittest

VERIFY = pathlib.Path(__file__).with_name("verify.py").resolve()

GH = """#!/bin/sh
echo "$*" >> "$HOME/gh.log"
case "$2" in
  */pulls\\?*) cat "$HOME/pulls.json" ;;
  */status) cat "$HOME/status.json" ;;
  *) echo '{}' ;;
esac
"""
MISE = """#!/bin/sh
shift 2; exec "$@"
"""
# The checks of these repositories: no file named bad, and whatever the test wants to happen meanwhile.
JUST = """#!/bin/sh
echo "$PWD" >> "$HOME/just.log"
if [ -x "$HOME/meanwhile" ]; then "$HOME/meanwhile"; rm "$HOME/meanwhile"; fi
[ ! -e bad ]
"""
LINT = """#!/bin/sh
if [ "$1" = --from ]; then git log --format=%s "$2..$4"; else cat; fi | { ! grep -vE '^(feat|fix|ci): '; }
"""


class Verify(unittest.TestCase):
    def setUp(self):
        self.home = pathlib.Path(tempfile.mkdtemp(prefix="nephron-ci-"))
        self.addCleanup(shutil.rmtree, self.home, True)
        bin = self.home / "bin"
        bin.mkdir()
        for name, text in {"gh": GH, "mise": MISE, "just": JUST}.items():
            self.script(bin / name, text)
        self.env = {"PATH": f"{bin}:{os.environ['PATH']}", "HOME": str(self.home), "TMPDIR": str(self.home),
                    "GIT_CONFIG_NOSYSTEM": "1", **{f"GIT_{who}_{what}": "you@example.com" for who in ("AUTHOR", "COMMITTER")
                                                    for what in ("NAME", "EMAIL")}}
        (self.home / "pulls.json").write_text("[]")
        (self.home / "status.json").write_text('{"statuses": []}')
        self.origin = self.home / "ann" / "tool"
        self.git("init", "--quiet", "--bare", "-b", "main", str(self.origin), at=self.home)
        self.repo = self.home / "clone"
        self.git("clone", "--quiet", str(self.origin), str(self.repo), at=self.home)
        self.git("switch", "--quiet", "-c", "main")
        lint = self.repo / "tools/commits/lint"
        lint.parent.mkdir(parents=True)
        self.script(lint, LINT)
        self.commit("a", "one\n", "feat: first")
        self.git("push", "--quiet", "origin", "main")
        self.git("switch", "--quiet", "-c", "topic")

    def script(self, path, text):
        path.write_text(text)
        path.chmod(0o755)

    def git(self, *arguments, at=None):
        done = subprocess.run(["git", *arguments], cwd=at or self.repo, env=self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def commit(self, name, text, message):
        (self.repo / name).write_text(text)
        self.git("add", "-A")
        self.git("commit", "--quiet", "-m", message)
        return self.git("rev-parse", "HEAD")

    def on_main(self, name, text):
        """Someone else's commit reaches main."""
        other = pathlib.Path(tempfile.mkdtemp(dir=self.home))
        self.git("clone", "--quiet", str(self.origin), str(other), at=self.home)
        (other / name).write_text(text)
        self.git("add", "-A", at=other)
        self.git("commit", "--quiet", "-m", "fix: other", at=other)
        self.git("push", "--quiet", "origin", "main", at=other)

    def verify(self):
        return subprocess.run([sys.executable, str(VERIFY)], cwd=self.repo, env=self.env, capture_output=True, text=True)

    def pushed(self):
        return self.git("ls-remote", str(self.origin), "refs/heads/topic").split("\t")[0]

    def marks(self):
        log = self.home / "gh.log"
        return [line.split()[1].rsplit("/", 1)[1] for line in log.read_text().splitlines() if "/statuses/" in line] if log.exists() else []

    def refused(self, *words):
        done = self.verify()
        self.assertEqual(done.returncode, 1, done.stdout)
        for word in words:
            self.assertIn(word, done.stderr)
        self.assertEqual((self.pushed(), self.marks()), ("", []))

    def test_what_passes_is_pushed_and_marked(self):
        commit = self.commit("b", "two\n", "feat: b")
        done = self.verify()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual((self.pushed(), self.marks()), (commit, [commit]))
        self.assertEqual(self.git("worktree", "list").count("\n"), 0)

    def test_the_mark_is_on_the_commit_made_by_the_rebase(self):
        before = self.commit("b", "two\n", "feat: b")
        self.on_main("c", "three\n")
        self.assertEqual(self.verify().returncode, 0)
        after = self.git("rev-parse", "HEAD")
        self.assertNotEqual(before, after)
        self.assertEqual((self.pushed(), self.marks()), (after, [after]))
        self.assertTrue((self.repo / "c").exists())

    def test_main_that_moves_during_the_checks_starts_them_again(self):
        self.commit("b", "two\n", "feat: b")
        other = self.home / "other"
        self.git("clone", "--quiet", str(self.origin), str(other), at=self.home)
        self.script(self.home / "meanwhile", f"#!/bin/sh\ncd {other} && echo 3 > c && git add c && git commit -qm 'fix: c' && git push -q origin main\n")
        done = self.verify()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(len((self.home / "just.log").read_text().splitlines()), 2)
        self.assertEqual(self.marks(), [self.git("rev-parse", "HEAD")])
        self.git("merge-base", "--is-ancestor", "origin/main", "HEAD")

    def test_a_failed_check_pushes_and_marks_nothing(self):
        self.commit("bad", "", "feat: bad")
        self.refused("just check does not pass")

    def test_a_file_that_was_ignored_does_not_help(self):
        self.commit(".gitignore", "local\n", "ci: ignore")
        (self.repo / "local").write_text("")
        self.assertEqual(self.verify().returncode, 0)
        checked = (self.home / "just.log").read_text().strip()
        self.assertNotEqual(checked, str(self.repo))

    def test_a_conflict_leaves_the_branch_as_it_was(self):
        commit = self.commit("a", "mine\n", "feat: a")
        self.on_main("a", "theirs\n")
        self.refused("main changed the same lines", "  a")
        self.assertEqual((self.git("rev-parse", "HEAD"), self.git("status", "--porcelain")), (commit, ""))

    def test_what_is_not_committed_is_refused(self):
        self.commit("b", "two\n", "feat: b")
        (self.repo / "b").write_text("three\n")
        self.refused("not committed")

    def test_messages_and_the_title_are_checked(self):
        self.commit("b", "two\n", "added b")
        self.refused("A commit message")
        self.git("commit", "--quiet", "--amend", "-m", "feat: b")
        (self.home / "pulls.json").write_text(json.dumps([{"title": "Adds b", "html_url": "x", "head": {"sha": ""}}]))
        self.refused("The title")

    def test_someone_elses_push_to_the_branch_is_not_lost(self):
        self.commit("b", "two\n", "feat: b")
        self.assertEqual(self.verify().returncode, 0)
        other = self.home / "other"
        self.git("clone", "--quiet", "-b", "topic", str(self.origin), str(other), at=self.home)
        self.git("commit", "--quiet", "--allow-empty", "-m", "fix: theirs", at=other)
        self.git("push", "--quiet", "origin", "topic", at=other)
        theirs = self.pushed()
        self.commit("b", "three\n", "fix: mine")
        done = self.verify()
        self.assertEqual((done.returncode, self.pushed(), len(self.marks())), (1, theirs, 1), done.stderr)

    def test_someone_elses_push_is_not_lost_when_it_was_only_fetched(self):
        self.commit("b", "two\n", "feat: b")
        self.assertEqual(self.verify().returncode, 0)
        other = self.home / "other"
        self.git("clone", "--quiet", "-b", "topic", str(self.origin), str(other), at=self.home)
        self.git("commit", "--quiet", "--allow-empty", "-m", "fix: theirs", at=other)
        self.git("push", "--quiet", "origin", "topic", at=other)
        theirs = self.pushed()
        self.git("fetch", "--quiet", "origin")
        self.commit("b", "three\n", "fix: mine")
        done = self.verify()
        self.assertEqual((done.returncode, self.pushed(), len(self.marks())), (1, theirs, 1), done.stderr)

    def test_a_rebase_that_stops_for_another_reason_says_which(self):
        self.commit("b", "two\n", "feat: b")
        self.on_main("c", "three\n")
        self.git("config", "commit.gpgSign", "true")
        self.git("config", "gpg.program", "/none/gpg")
        self.refused("/none/gpg")

    def test_the_checks_use_the_blood_of_the_pin(self):
        self.commit("b", "two\n", "feat: b")
        self.script(self.home / "meanwhile", '#!/bin/sh\n[ -z "$NEPHRON_BLOOD" ] || touch bad\n')
        self.env["NEPHRON_BLOOD"] = "/another/blood"
        self.assertEqual(self.verify().returncode, 0)

    def test_a_verified_commit_is_not_checked_twice(self):
        commit = self.commit("b", "two\n", "feat: b")
        (self.home / "pulls.json").write_text(json.dumps([{"title": "feat: b", "html_url": "x", "head": {"sha": commit}}]))
        (self.home / "status.json").write_text('{"statuses": [{"context": "verified", "state": "success"}]}')
        self.assertIn("already", self.verify().stdout)
        self.assertFalse((self.home / "just.log").exists())

    def test_main_itself_is_refused(self):
        self.git("switch", "--quiet", "main")
        self.refused("from the branch of a pull request")


if __name__ == "__main__":
    unittest.main()
