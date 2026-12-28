#!/usr/bin/env python3
"""Damaged outputs: a filter may give up on them, but it must not crash, hang, or make them longer.

usage: fuzz.py path/to/nephron <captures> [rounds]

nephron survives a crash of a filter, since the filter runs in a process of its own and the raw output is printed then.
Nobody would notice, so `nephron filter` says it with exit code 3."""
import concurrent.futures, os, pathlib, random, subprocess, sys, tempfile

from shellwords import words

NEPHRON, ROOT = os.path.abspath(sys.argv[1]), pathlib.Path(sys.argv[2])
ROUNDS = int(sys.argv[3]) if len(sys.argv) > 3 else 6
CASES = [(p.parent, words(p.read_text().strip()), (p.parent / "merged").read_bytes()) for p in sorted(ROOT.rglob("cmd"))]
CASES = [c for c in CASES if len(c[2]) < 300000]
ALL = [c[2] for c in CASES if c[2]]


def damaged(rng, raw):
    yield raw[: rng.randrange(len(raw) + 1)]
    yield raw[rng.randrange(len(raw) + 1) :]
    lines = raw.split(b"\n")
    rng.shuffle(lines)
    yield b"\n".join(lines)
    b = bytearray(raw)
    for _ in range(1 + len(b) // 200):
        if b:
            b[rng.randrange(len(b))] = rng.randrange(256)
    yield bytes(b)
    other = rng.choice(ALL)
    at = rng.randrange(len(raw) + 1)
    yield raw[:at] + other[rng.randrange(len(other)) :][:5000] + raw[at:]
    yield raw.replace(b"\n", b"\r\n")
    yield raw.replace(b" ", b"")
    yield raw.replace(b"\n", b"")
    yield b"".join(line[: rng.randrange(1, 9)] + b"\n" for line in raw.split(b"\n"))
    yield raw * 3
    yield rng.choice([b"\n", b" ", b"\t", b"\xff", b"\xe2\x94", b":", b"/", b"-", b"|", b"\x1b["]) * rng.randrange(1, 3000)
    yield bytes(rng.randrange(1, 256) for _ in range(rng.randrange(3000)))


def one(job):
    case, cmd, data = job
    with tempfile.TemporaryDirectory() as home:
        done = subprocess.run([NEPHRON, "filter", str(random.choice([0, 1])), *cmd], input=data, capture_output=True,
                              env=dict(os.environ, NEPHRON_HOME=home), timeout=30)
    if done.returncode or done.stderr or len(done.stdout) > len(data):
        return case, cmd, data, done.returncode, done.stderr[:300]


def main():
    seed = random.randrange(1 << 30)
    rng = random.Random(seed)
    jobs = [(c, cmd, data) for _ in range(ROUNDS) for c, cmd, raw in CASES for data in damaged(rng, raw)]
    bad = 0
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for found in pool.map(one, jobs, chunksize=1):
            if found:
                bad += 1
                case, cmd, data, code, err = found
                path = f"{tempfile.gettempdir()}/nephron-fuzz-{bad}"
                open(path, "wb").write(data)
                print(f"exit {code} for {cmd} on a damaged {case}: {path} {err}")
    print(f"{len(jobs)} damaged outputs, {bad} bad (seed {seed})")
    sys.exit(1 if bad else 0)


main()
