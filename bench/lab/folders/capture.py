#!/usr/bin/env python3
"""capture.py <built lab> <folder for the cases> [<family> or <family>/<case> ...]: state, run, state, run; and write what came out.

The first run gives out and err, the second gives merged (both on one pipe). Two things are replaced by names of made-up places and
people: the folder of the state by /work/g/w and the one of the lab by /work, and the name of the user by `adaex`.
Facts are not written here: a person writes them.
"""
import getpass
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from cases import CASES  # noqa: E402
from states import put_up  # noqa: E402

USER = getpass.getuser().encode()
NOBODY = b"adaex"


def neutral(data, lab, state):
    data = data.replace(str(state).encode(), b"/work/g/w").replace(str(lab).encode(), b"/work")
    data = re.sub(rb"(?i)(cf-ray: )[0-9a-f]+-[A-Z]{3}", rb"\g<1>0123456789abcdef-AAA", data)
    return re.sub(rb"(?<![A-Za-z0-9])" + re.escape(USER) + rb"(?![A-Za-z0-9])", NOBODY, data)


def run(lab, name, merged):
    room = pathlib.Path(tempfile.mkdtemp(prefix="state-")).resolve()
    try:
        state = room / "s"
        where = put_up(lab, name, state)
        done = subprocess.run(["bash", "-c", CASES[name]["cmd"]], cwd=where["cwd"], env={**os.environ, **where["env"]}, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT if merged else subprocess.PIPE, timeout=120)
        return done.returncode, *(neutral(part or b"", lab, state) for part in (done.stdout, done.stderr))
    finally:
        shutil.rmtree(room, ignore_errors=True)


def main(lab, target, *wanted):
    lab = pathlib.Path(lab).resolve()
    for name, case in CASES.items():
        if wanted and name not in wanted and name.split("/")[0] not in wanted:
            continue
        first, out, err = run(lab, name, False)
        code, merged, _ = run(lab, name, True)
        folder = pathlib.Path(target, name)
        folder.mkdir(parents=True, exist_ok=True)
        for file, data in {"out": out, "err": err, "merged": merged, "code": f"{code}\n".encode(), "cmd": case["cmd"].encode() + b"\n",
                           "cwd": case["about"].encode() + b"\n"}.items():
            (folder / file).write_bytes(data)
        print(name, f"exit {code}", len(merged), "" if first == code and len(out) + len(err) == len(merged) else "the two runs differ")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
