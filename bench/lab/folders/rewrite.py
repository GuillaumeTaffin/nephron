#!/usr/bin/env python3
"""Give the last commits of a public repository made-up authors.

    rewrite.py <repository> <tip commit> <number of commits> <branch>

Walks back from the tip along first parents, and writes the same trees again as new commits on <branch>. The oldest one has no
parent. Author and committer become one of three made-up people (the same real person is always the same one), the time zone
becomes UTC, and what names people in a message goes: trailers such as Co-authored-by, @names, and the few names that a sentence is
about. Rude words go too. The content of files stays.
"""
import hashlib
import os
import re
import subprocess
import sys

PEOPLE = ["Ada Example", "Ben Example", "Cleo Example"]
TRAILER = re.compile(r"(?i)^\s*[-*]?\s*(co-authored-by|signed-off-by|reviewed-by|acked-by|tested-by|reported-by|assisted-by|co-author)\b.*$")
MAIL = re.compile(r"\s*<?[\w.+\[\]-]+@[\w-]+(\.[\w-]+)+>?")
NAME = re.compile(r"(?i)(\s*\b(?:by|from|to|thanks|cc|with)\s+)?(?<![\w/`.])@[a-z\d][a-z\d-]*(\[bot\])?(?![\w/-])")

WORDS = [(re.compile(pattern), plain) for pattern, plain in (
    (r"\bAdd \w+ to vouched\b", "Add somebody to vouched"),
    (r"\beverything \w+ reported\b", "everything that was reported"),
    (r"(?i)\bf\w{3} you intel\b", "NOT INTEL"),
    (r"(?i) and s.it\b", " and more"),
)]


def git(repo, *args, env=None, text=None):
    done = subprocess.run(["git", "-C", repo, *args], input=text, capture_output=True, text=True, check=True, env={**os.environ, **(env or {})})
    return done.stdout


def clean(message):
    message = re.sub(r"(?:\\n)+(?=Co-authored-by)", "\n", message)  # one message was written with the two characters
    lines = [line.rstrip() for line in message.split("\n") if not TRAILER.match(line)]
    text = NAME.sub("", MAIL.sub("", "\n".join(lines)))
    for word, plain in WORDS:
        text = word.sub(plain, text)
    return (re.sub(r"\n{3,}", "\n\n", text).strip() or "no message") + "\n"


def person(mail):
    name = PEOPLE[hashlib.sha256(mail.lower().encode()).digest()[0] % len(PEOPLE)]
    return name, name.split()[0].lower() + "@example.com"


def main(repo, tip, count, branch):
    parent = None
    for commit in git(repo, "rev-list", "--first-parent", "-n", count, "--reverse", tip).split():
        tree, author, written, put, message = git(repo, "show", "-s", "--format=%T%n%ae%n%at%n%ct%n%B", commit).split("\n", 4)
        name, mail = person(author)
        env = {"GIT_AUTHOR_NAME": name, "GIT_AUTHOR_EMAIL": mail, "GIT_AUTHOR_DATE": written + " +0000",
               "GIT_COMMITTER_NAME": name, "GIT_COMMITTER_EMAIL": mail, "GIT_COMMITTER_DATE": put + " +0000"}
        above = ["-p", parent] if parent else []
        parent = git(repo, "commit-tree", tree, *above, env=env, text=clean(message)).strip()
    git(repo, "update-ref", "refs/heads/" + branch, parent)
    print(parent)


if __name__ == "__main__":
    main(*sys.argv[1:])
