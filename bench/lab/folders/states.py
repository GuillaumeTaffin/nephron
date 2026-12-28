#!/usr/bin/env python3
"""states.py <built lab> <family>/<case> <empty folder>: put up the state of one case, and print where and how to run its command.

One line of JSON: {"cwd": "<folder>", "env": {...}}. git cases get a copy in <empty folder>; commands that only read run in the lab.
Works offline, and leaves the lab as it was.
"""
import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from cases import CASES  # noqa: E402


def git_env(state):
    return {"GIT_CONFIG_GLOBAL": str(HERE / "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1", "GIT_EDITOR": "true", "GIT_TERMINAL_PROMPT": "0",
            "GIT_CEILING_DIRECTORIES": str(state), "LANG": "C.UTF-8"}


def put_up(lab, name, state):
    case = CASES[name]
    lab, state = pathlib.Path(lab).resolve(), pathlib.Path(state).resolve()
    state.mkdir(parents=True, exist_ok=True)
    if any(state.iterdir()):
        raise SystemExit(f"states.py: {state} is not empty")
    if case["state"] is None:  # it only reads
        return {"cwd": str(state if case["folder"] == "" else lab / case["folder"]), "env": case["env"]}
    env = git_env(state)
    script = f'. "$HERE/states.sh"; cd "$STATE"; {case["state"]}'
    done = subprocess.run(["bash", "-ec", script], cwd=state, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          env={**os.environ, **env, "HERE": str(HERE), "LAB": str(lab), "STATE": str(state)})
    if done.returncode:
        raise SystemExit(f"states.py: {name}: {done.stderr[-600:]}{done.stdout[-200:]}")
    return {"cwd": str(state / case["folder"]), "env": {**env, **case["env"]}}


if __name__ == "__main__":
    if len(sys.argv) != 4 or sys.argv[2] not in CASES:
        raise SystemExit(__doc__)
    print(json.dumps(put_up(*sys.argv[1:])))
