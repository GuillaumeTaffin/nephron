#!/usr/bin/env python3
"""states.py <built lab> <family>/<case> <empty folder>: put up the state of one case, and print where and how to run its command.

One line of JSON: {"cwd": "<folder>", "env": {...}}. Works offline, and leaves the lab as it was. The work is done by the states.py of
the part that knows the family.
"""
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
FOLDERS = {"git", "search", "ls", "find", "fd", "tree", "cat", "wc", "curl"}


def main(lab, name, state):
    part = "folders" if name.split("/")[0] in FOLDERS else "builds"
    return subprocess.run([sys.executable, HERE / part / "states.py", pathlib.Path(lab, part), name, state]).returncode


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    raise SystemExit(main(*sys.argv[1:]))
