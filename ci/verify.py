#!/usr/bin/env python3
"""`just verify`: puts this branch on the newest main, runs `just check` on it in a clean checkout, pushes it, and marks that
exact commit as verified on GitHub. main takes only pull requests whose last commit carries that mark, on top of main.

Nothing is pushed or marked unless everything passed. A conflict leaves the branch as it was."""
import json, os, pathlib, re, shutil, subprocess, sys, tempfile, time

CONTEXT = "verified"
TURNS = 3
LINT = "tools/commits/lint"


class Refusal(Exception):
    pass


def run(*command, **options):
    return subprocess.run(command, capture_output=True, text=True, **options)


def out(*command):
    done = run(*command)
    if done.returncode:
        raise Refusal(f"{' '.join(command)}\n{done.stderr or done.stdout}".rstrip())
    return done.stdout.strip()


def git(*arguments):
    return out("git", *arguments)


def repository():
    """owner/name, from the address of origin."""
    found = re.search(r"[/:]([^/:]+/[^/]+?)(?:\.git)?/?$", git("remote", "get-url", "origin"))
    if not found:
        raise Refusal("origin is not a repository of GitHub.")
    return found[1]


def newest_main():
    git("fetch", "--quiet", "origin", "+refs/heads/main:refs/remotes/origin/main")
    return git("rev-parse", "origin/main")


def rebase(main):
    if run("git", "merge-base", "--is-ancestor", main, "HEAD").returncode == 0:
        return
    print(f"Rebasing on main, {main[:7]}.", flush=True)
    done = run("git", "rebase", "--quiet", main)
    if done.returncode:
        files = run("git", "diff", "--name-only", "--diff-filter=U").stdout.splitlines()
        run("git", "rebase", "--abort")
        if not files:
            raise Refusal(f"The rebase on main stopped, and the branch is as it was:\n{done.stderr.strip()}")
        raise Refusal("main changed the same lines, and the branch is as it was. Run git rebase origin/main, resolve, and "
                      "verify again:\n" + "\n".join(f"  {name}" for name in files))


def lint(what, *arguments, message=None):
    done = run(LINT, *arguments, input=message)
    if done.returncode:
        raise Refusal(f"{what} does not follow Conventional Commits:\n{(done.stdout + done.stderr).strip()}")


def pull_request(name, branch):
    """The open pull request of the branch, or None."""
    found = json.loads(out("gh", "api", f"repos/{name}/pulls?state=open&head={name.split('/')[0]}:{branch}"))
    return found[0] if found else None


def check(commit):
    """`just check` on what the commit holds and nothing else: a file that was never committed does not help here."""
    folder = pathlib.Path(tempfile.mkdtemp(prefix="nephron-verify-")) / "nephron"
    git("worktree", "add", "--quiet", "--detach", str(folder), commit)
    try:
        # mise reads the versions of tools and the place of the C compiler from the folder it runs in.
        env = {**os.environ, "MISE_TRUSTED_CONFIG_PATHS": str(folder), "BLOOD_CC": str(folder / "tools/cc")}
        env.pop("GIT_DIR", None)
        # The mark speaks of the Blood of the pin, not of another one somebody tries.
        env.pop("NEPHRON_BLOOD", None)
        mise = ["mise", "exec", "--"] if shutil.which("mise") else []
        if subprocess.run([*mise, "just", "check"], cwd=folder, env=env).returncode:
            raise Refusal("just check does not pass. Nothing was pushed.")
    finally:
        run("git", "worktree", "remove", "--force", str(folder))
        shutil.rmtree(folder.parent, ignore_errors=True)


def marked(name, commit):
    statuses = json.loads(out("gh", "api", f"repos/{name}/commits/{commit}/status"))["statuses"]
    return any(one["context"] == CONTEXT and one["state"] == "success" for one in statuses)


def push(branch, commit, name):
    """Over what this branch was built on, never over what someone else put there since, not even when it was fetched meanwhile."""
    done = run("git", "push", "--quiet", "--force-with-lease", "--force-if-includes", "origin", f"{commit}:refs/heads/{branch}")
    if done.returncode:
        raise Refusal(f"The push of {branch} to {name} was refused:\n{done.stderr.strip()}")


def verify():
    os.chdir(git("rev-parse", "--show-toplevel"))
    if not shutil.which("gh"):
        raise Refusal("gh is not here: https://cli.github.com. It writes the mark on GitHub.")
    branch = run("git", "symbolic-ref", "--quiet", "--short", "HEAD").stdout.strip()
    if branch in ("", "main"):
        raise Refusal("Verify from the branch of a pull request: git switch -c fix/something.")
    if git("status", "--porcelain"):
        raise Refusal("There is something that is not committed. Commit it, or put it away.")

    name = repository()
    start = time.monotonic()
    for _ in range(TURNS):
        main = newest_main()
        rebase(main)
        commit = git("rev-parse", "HEAD")
        if commit == main:
            raise Refusal("Nothing to verify: main has every commit of this branch.")
        lint("A commit message", "--from", main, "--to", commit)
        request = pull_request(name, branch)
        if request:
            # A squash merge takes it as the message.
            lint("The title of the pull request", message=request["title"])
        if request and request["head"]["sha"] == commit and marked(name, commit):
            print(f"{commit[:7]} is verified already.")
            return
        check(commit)
        if git("rev-parse", "HEAD") != commit:
            raise Refusal("The branch changed during the checks. Verify again.")
        if newest_main() == main:
            break
        print("main moved: again on top of it.", flush=True)
    else:
        raise Refusal(f"main moved {TURNS} times during the checks. Verify again later.")

    push(branch, commit, name)
    out("gh", "api", f"repos/{name}/statuses/{commit}", "-f", "state=success", "-f", f"context={CONTEXT}",
        "-f", f"description=just check passed on main {main[:7]}")
    where = request["html_url"] if request else 'no pull request yet: gh pr create'
    print(f"Verified {commit[:7]} in {time.monotonic() - start:.0f} s: {where}")


if __name__ == "__main__":
    try:
        verify()
    except Refusal as refusal:
        print(f"\nNot verified. {refusal}", file=sys.stderr)
        sys.exit(1)
