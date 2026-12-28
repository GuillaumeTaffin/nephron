#!/usr/bin/env python3
"""The built nephron against real processes: does a command behave the same through it?

usage: e2e.py path/to/nephron [name...]"""
import json, os, pty, re, select, shutil, signal, subprocess, sys, tempfile, time

NEPHRON = os.path.abspath(sys.argv[1])
ONLY = sys.argv[2:]
TESTS = []
ROOT = tempfile.mkdtemp(prefix="nephron-e2e-")
BIN = os.path.join(ROOT, "bin")
os.makedirs(BIN)


def test(f):
    TESTS.append(f)
    return f


def env(**more):
    e = {k: v for k, v in os.environ.items() if not k.startswith("NEPHRON_")}
    e.update(PATH=BIN + ":" + os.environ["PATH"], NEPHRON_HOME=os.path.join(ROOT, "home"))
    e.update({k: v for k, v in more.items() if v is not None})
    return e


def stub(name, body):
    """A program called `name` on the PATH: nephron knows commands by their name."""
    path = os.path.join(BIN, name)
    with open(path, "w") as f:
        f.write(body if body.startswith("#!") else "#!/bin/sh\n" + body)
    os.chmod(path, 0o755)


def run(argv, stdin=b"", merged=True, cwd=None, **more):
    """Exit code, stdout, stderr. `merged`: both to one file, as agents' shells do."""
    out = tempfile.TemporaryFile()
    err = out if merged else tempfile.TemporaryFile()
    p = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=out, stderr=err, env=env(**more), cwd=cwd or ROOT)
    p.communicate(stdin, timeout=60)
    out.seek(0)
    o = out.read()
    if merged:
        return p.returncode, o, b""
    err.seek(0)
    return p.returncode, o, err.read()


def same(argv, stdin=b"", merged=True):
    a, b = run(argv, stdin, merged), run([NEPHRON] + argv, stdin, merged)
    assert a == b, f"{argv}: {str(a)[:300]} became {str(b)[:300]}"


@test
def exit_codes():
    for code in (0, 1, 2, 3, 77, 126, 127, 128, 130, 200, 255):
        for body in (f"exit {code}", f"echo out; echo err >&2; exit {code}"):
            stub("vitest", body)
            same(["vitest", "run"])
            same(["vitest", "run"], merged=False)


@test
def unknown_command():
    stub("frobnicate", "echo hello; echo oops >&2; exit 4")
    same(["frobnicate"])
    code, out, _ = run([NEPHRON, "no-such-program-here"])
    assert code == 127 and b"not found" in out, out


@test
def arguments_are_bytes():
    stub("vitest", '#!/usr/bin/env python3\nimport os,sys\nprint([os.fsencode(a) for a in sys.argv[1:]])')
    same(["vitest", b"\xff\xfe", "", "a b", "'\"$x\n", "é"])


@test
def dies_from_the_same_signal():
    for sig in (signal.SIGTERM, signal.SIGKILL, signal.SIGINT, signal.SIGSEGV, signal.SIGABRT, signal.SIGPIPE):
        stub("vitest", f"#!/usr/bin/env python3\nimport os,signal,sys\nsignal.signal({int(sig)}, signal.SIG_DFL) if {int(sig)} != 9 else 0\nprint('before'); sys.stdout.flush(); os.kill(os.getpid(), {int(sig)})")
        code, out, _ = run([NEPHRON, "vitest"])
        assert code == -sig and out == b"before\n", (sig, code, out)


@test
def order_is_kept_when_both_go_to_one_place():
    stub("vitest", "#!/usr/bin/env python3\nimport os\nfor i in range(3000):\n os.write(1 + i % 2, b'%d\\n' % i)")
    code, out, _ = run([NEPHRON, "vitest"])
    assert out == b"".join(b"%d\n" % i for i in range(3000)), out[:200]


@test
def streams_stay_apart():
    stub("vitest", "echo to-out; echo to-err >&2")
    assert run([NEPHRON, "vitest"], merged=False) == (0, b"to-out\n", b"to-err\n")


@test
def stdin_reaches_the_command():
    stub("vitest", "cat")
    same(["vitest"], stdin=b"".join(b"%d x\n" % n for n in range(30000)))


@test
def signal_state_is_inherited():
    stub("vitest", "grep -E 'Sig(Blk|Ign)' /proc/self/status")
    same(["vitest"])
    ignoring = ["sh", "-c", "trap '' INT PIPE; exec \"$@\"", "-"]
    a, b = run(ignoring + ["vitest"]), run(ignoring + [NEPHRON, "vitest"])
    assert a == b, (a, b)


@test
def big_output():
    stub("vitest", "#!/usr/bin/env python3\nimport sys\nfor i in range(400000): sys.stdout.write('line number %d of a big output\\n' % i)\nsys.exit(3)")
    same(["vitest"])


@test
def very_big_output_goes_live():
    stub("vitest", "head -c 80000000 /dev/zero; exit 5")
    same(["vitest"])


@test
def not_text():
    blob = bytes(range(256)) * 400
    with open(os.path.join(ROOT, "blob"), "wb") as f:
        f.write(blob)
    stub("vitest", f"cat {ROOT}/blob")
    assert run([NEPHRON, "vitest"]) == (0, blob, b"")


def wait_for(path, text, seconds=5):
    end = time.time() + seconds
    while time.time() < end:
        if os.path.exists(path) and text in open(path, "rb").read():
            return True
        time.sleep(0.02)
    return False


def start(argv, out, **more):
    f = open(out, "wb")
    return subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=f, stderr=f, env=env(**more), cwd=ROOT, start_new_session=True)


@test
def a_signal_to_nephron_reaches_the_command_and_nothing_is_lost():
    log = os.path.join(ROOT, "got")
    for sig, name in ((signal.SIGTERM, "TERM"), (signal.SIGHUP, "HUP"), (signal.SIGINT, "INT")):
        for path in (log,):
            if os.path.exists(path): os.remove(path)
        stub("vitest", f"trap 'echo {name} >> {log}; echo cleaned up; exit 9' {name}\necho FAIL first\ntouch {ROOT}/ready\nwhile :; do sleep 0.05; done")
        ready = os.path.join(ROOT, "ready")
        if os.path.exists(ready): os.remove(ready)
        out = os.path.join(ROOT, "out")
        p = start([NEPHRON, "vitest"], out)
        assert wait_for(ready, b"")
        p.send_signal(sig)
        code = p.wait(10)
        text = open(out, "rb").read()
        assert code == 9 and text == b"FAIL first\ncleaned up\n", (name, code, text)
        assert open(log).read() == name + "\n", open(log).read()


@test
def killed_by_a_signal_from_outside():
    stub("vitest", f"echo FAIL first; touch {ROOT}/ready2; exec sleep 30")
    out = os.path.join(ROOT, "out")
    p = start([NEPHRON, "vitest"], out)
    assert wait_for(os.path.join(ROOT, "ready2"), b"")
    os.killpg(p.pid, signal.SIGTERM)
    code = p.wait(10)
    assert code == -signal.SIGTERM and open(out, "rb").read() == b"FAIL first\n", (code, open(out, "rb").read())


@test
def killed_outright_takes_the_command_with_it():
    if sys.platform != "linux": return
    stub("vitest", f"echo $$ > {ROOT}/pid; exec sleep 30")
    p = start([NEPHRON, "vitest"], os.path.join(ROOT, "out"))
    assert wait_for(os.path.join(ROOT, "pid"), b"\n")
    p.kill(); p.wait()
    pid = int(open(os.path.join(ROOT, "pid")).read())
    time.sleep(0.2)
    # In a container nobody may collect it: then it stays as a name without a process.
    try: state = open(f"/proc/{pid}/stat").read().rpartition(")")[2].split()[0]
    except (FileNotFoundError, ProcessLookupError): state = "gone"
    assert state in ("gone", "Z", "X"), "the command outlived nephron"


@test
def what_it_leaves_behind_does_not_hold_it_and_can_still_write():
    stub("vitest", "echo now; (sleep 1; echo later; echo later-err >&2) &")
    out = os.path.join(ROOT, "out")
    t = time.time()
    p = start([NEPHRON, "vitest"], out)
    code = p.wait(10)
    took = time.time() - t
    assert code == 0 and took < 0.8, (code, took)
    assert open(out, "rb").read() == b"now\n"
    assert wait_for(out, b"later-err"), open(out, "rb").read()


@test
def closing_its_outputs_does_not_end_it():
    stub("vitest", "echo a; exec >&- 2>&-; sleep 0.4; exit 6")
    code, out, _ = run([NEPHRON, "vitest"])
    assert (code, out) == (6, b"a\n"), (code, out)


@test
def a_reader_that_leaves():
    stub("vitest", "seq 1 200000")
    p = subprocess.run(["bash", "-c", f"'{NEPHRON}' vitest | head -2; echo ${{PIPESTATUS[0]}}"], capture_output=True, env=env(), timeout=20)
    assert p.stdout.startswith(b"1\n2\n"), p.stdout[:100]


@test
def waiting_costs_no_cpu():
    stub("vitest", "sleep 1")
    before = os.times().children_user + os.times().children_system
    run([NEPHRON, "vitest"])
    used = os.times().children_user + os.times().children_system - before
    assert used < 0.2, used



# The pipe form, as the hook writes it for Claude Code.

HITS = "".join(f"src/one.ts:{n}:const value = {n};\n" for n in range(1, 40))
SHORT = "src/one.ts\n" + "".join(f"{n}:const value = {n};\n" for n in range(1, 40))
LONG = "src/app.min.js:1:" + "x" * 9000 + "\n"


def shell(line, **more):
    return run(["bash", "-c", line], **more)


@test
def piped_output_is_shorter_and_the_exit_is_the_commands():
    stub("rg", f"cat <<'EOF'\n{HITS}EOF\nexit ${{CODE:-0}}")
    code, out, _ = shell(f"set -o pipefail; rg x 2>&1 | {NEPHRON} pipe rg")
    assert (code, out.decode()) == (0, SHORT), out
    code, out, _ = shell(f"set -o pipefail; rg x 2>&1 | {NEPHRON} pipe rg && echo next", CODE="3")
    assert (code, out.decode()) == (3, SHORT), (code, out)
    code, out, _ = shell(f"set -o pipefail; kill -9 $BASHPID 2>&1 | {NEPHRON} pipe rg")
    assert code == 137, code


@test
def piped_stderr_keeps_its_place():
    stub("rg", "echo one; echo two >&2; echo three; echo four >&2; exit 2")
    code, out, _ = shell(f"set -o pipefail; rg x 2>&1 | {NEPHRON} pipe rg")
    assert (code, out) == (2, b"one\ntwo\nthree\nfour\n"), out


@test
def a_pipe_held_by_something_left_behind_does_not_hold_nephron():
    stub("rg", f"cat <<'EOF'\n{HITS}EOF\n(sleep 3; echo late) &\nexit 4")
    start = time.time()
    path = os.path.join(ROOT, "left.txt")
    with open(path, "wb") as f:
        code = subprocess.call(["bash", "-c", f"set -o pipefail; rg x 2>&1 | {NEPHRON} pipe rg"], stdout=f, stderr=f, env=env())
    assert code == 4 and time.time() - start < 2, (code, time.time() - start)
    assert open(path).read() == SHORT, open(path).read()
    wait_for(path, b"late")


@test
def a_writer_that_is_no_shell_is_waited_for():
    p = subprocess.Popen([NEPHRON, "pipe", "rg"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, env=env())
    time.sleep(0.4)
    out, _ = p.communicate(b"late\n")
    assert out == b"late\n", out


@test
def an_output_nobody_takes_is_told():
    stub("vitest", "echo hello")
    with open("/dev/full", "wb") as full:
        p = subprocess.run([NEPHRON, "vitest"], stdout=full, stderr=subprocess.PIPE, env=env())
    assert p.returncode == 1 and b"not all of the output" in p.stderr, p


@test
def a_group_signal_is_delivered_once():
    log = os.path.join(ROOT, "signals.txt")
    stub("vitest", f"trap 'echo got >> {log}' TERM; echo up >> {log}; for i in 1 2 3 4 5 6; do sleep 0.1; done")
    if os.path.exists(log):
        os.remove(log)
    p = subprocess.Popen([NEPHRON, "vitest"], stdout=subprocess.PIPE, env=env(), start_new_session=True)
    assert wait_for(log, b"up")
    os.killpg(p.pid, signal.SIGTERM)
    p.wait()
    assert open(log).read() == "up\ngot\n", open(log).read()


@test
def a_pipe_shows_what_it_has_at_its_time_limit():
    stub("rg", "echo first; sleep 2.5; echo last")
    path = os.path.join(ROOT, "limit.txt")
    with open(path, "wb") as f:
        p = subprocess.Popen(["bash", "-c", f"rg x 2>&1 | {NEPHRON} pipe rg:{int(time.time() * 1000) + 700}"], stdout=f, stderr=f, env=env())
        time.sleep(0.4)
        assert open(path).read() == ""
        time.sleep(0.9)
        assert open(path).read() == "first\n"
        p.wait()
    assert open(path).read() == "first\nlast\n"


@test
def a_signal_to_the_group_shows_what_the_pipe_holds():
    stub("rg", "#!/usr/bin/env python3\nimport signal,time,sys\nsignal.signal(15, lambda *a: (print('cleaning', flush=True), sys.exit(9)))\nprint('begun', flush=True)\ntime.sleep(20)")
    path = os.path.join(ROOT, "group.txt")
    with open(path, "wb") as f:
        p = subprocess.Popen(["bash", "-c", f"set -o pipefail; rg x 2>&1 | {NEPHRON} pipe rg"], stdout=f, stderr=f, env=env(), start_new_session=True)
        time.sleep(0.7)
        os.killpg(p.pid, signal.SIGTERM)
        p.wait(timeout=5)
    wait_for(path, b"cleaning")
    assert open(path).read() == "begun\ncleaning\n", open(path).read()


# What is cut, and how to get it back.

@test
def what_is_cut_can_be_shown():
    stub("rg", "cat " + os.path.join(ROOT, "long.txt"))
    open(os.path.join(ROOT, "long.txt"), "w").write(LONG)
    code, out, _ = run([NEPHRON, "rg", "x"])
    found = re.search(rb"\[nephron: cut .*\. All: (\S+) show (\w+)\]\n$", out)
    assert found, out[-200:]
    code, full, _ = run([NEPHRON, "show", found[2].decode()])
    assert (code, full.decode()) == (0, LONG)
    home = os.path.join(ROOT, "home")
    for folder, _, files in os.walk(home):
        assert os.stat(folder).st_mode & 0o777 == 0o700, folder
        for name in files:
            assert os.stat(os.path.join(folder, name)).st_mode & 0o777 == 0o600, name


@test
def the_part_of_a_file_has_the_lines_around_its_matches():
    a, b = ("--\n".join(f"{name}-calm {n}\n{name}:WARN {n} {'x' * 60}\n{name}-16:48:{n % 60:02} calm\n" for n in range(300)) for name in ("q/a.log", "q/a.log-1-old"))
    # `head` may cut off the last block, and then it is less sure of which file it is.
    b += "--\n"
    end = "q/c.log:WARN\n"
    out = run([NEPHRON, "pipe", "rg+blocks"], f"{a}--\n{b}{end}".encode())[1].decode()
    said = re.search(r"show (\w+)", out.splitlines()[-1])[1]
    for name, want in (("q/a.log", a), ("a.log-1-old", b[:-3]), (".", f"{a}--\n{b}{end}")):
        assert run([NEPHRON, "show", said, name])[1].decode() == want, name


def kept(key, data, *names):
    """What `nephron show` has of each name, after `data` went through a pipe."""
    out = run([NEPHRON, "pipe", key], data.encode())[1].decode()
    said = re.search(r"show (\w+)\]$", out.rstrip())[1]
    return [run([NEPHRON, "show", said, name], merged=False) for name in names]


@test
def the_part_of_a_file_is_of_that_file():
    many = "".join(f"{{0}}:{n}:HIT {'x' * 60}\n" for n in range(1, 600))
    context = "a.log-1-ctx:3:foreign\na.log:2:HIT\n"
    own = many.format("a.log-1-ctx")
    first, second = kept("rg+n+blocks", f"{context}--\n{own}", "a.log", "a.log-1-ctx")
    assert first == (0, context.encode(), b"") and second == (0, own.encode(), b""), (first, second[1][:80])
    first, second = kept("rg+n", "a.log:1:HIT\n" + many.format("a.log:backup"), "a.log", "a.log:backup")
    assert first[1] == b"a.log:1:HIT\n" and second[1].decode() == many.format("a.log:backup"), first
    code, out, err = kept("rg+n", "a.log:1:HIT b.log\n" + many.format("a.log"), "b.log")[0]
    assert (code, out) == (2, b"") and b"nothing in that output is named so" in err, (code, out, err)
    a, b = ("".join(f"{name}/{n}-{'x' * 90}\n" for n in range(200)) for name in ("pkg", "pkg@2"))
    for key in ("find", "fd", "git-ls-files"):
        assert kept(key, a + b, "pkg", "pkg@2", ".") == [(0, x.encode(), b"") for x in (a, b, a + b)], key
    # Cut off in the middle, as an output can be.
    torn = many.format("a.log")[:-7]
    assert kept("rg+n", torn, ".")[0] == (0, torn.encode(), b"")
    # And in the middle of a number.
    torn = many.format("a.log")[:-67]
    assert re.search(r":\d+$", torn) and kept("rg+n", torn, "a.log")[0] == (0, torn.encode(), b"")
    # Behind `head` and `tail` the match may be gone, and the lines around it are there.
    block = "--\n".join(f"a.log-{n}-calm\na.log:{n + 1}:HIT {'x' * 60}\na.log-{n + 2}-calm\n" for n in range(1, 9000, 9))
    ends = block[block.index("a.log-3"):] + "--\na.log-9100-gap\n"
    assert kept("rg+n+blocks", ends, "a.log")[0] == (0, ends.encode(), b"")
    assert kept("rg+n+blocks", block + "--\nb.log-1-calm\n", "a.log", "b.log") == [(0, x.encode(), b"") for x in (block, "b.log-1-calm\n")]
    # A folder has all that is in it, whatever the names, and git writes some of them in quotes.
    odd = ['"d/m\\303\\251thode.c"', "d/a b:backup", "d/notes\t1", f"d/{'long name ' * 25}.md"]
    lines = "".join(f"{name}:{n}:HIT\n" for n, name in enumerate(odd, 1))
    for key in ("git-grep", "rg+n"):
        assert kept(key, lines + many.format("b.log"), "d", "d/m\u00e9thode.c") == [(0, x.encode(), b"") for x in (lines, lines.splitlines(True)[0])], key
    # What is said of it, too.
    said = "a.log:1:HIT\ngrep: a.log: binary file matches\n"
    assert kept("grep+n", said + many.format("b.log"), "a.log")[0] == (0, said.encode(), b"")
    # Of one file, what looks like a name is text.
    code, out, err = kept("rg-text", "b.log:HIT here and there\n" * 3000, "b.log")[0]
    assert code == 0 and b"3000 of these lines could also be" in err, (code, err)
    # Not twice, when two names mean the same line.
    said = re.search(r"show (\w+)", run([NEPHRON, "pipe", "rg-text"], b"d/b.log:HIT\n" * 6000)[1].decode())[1]
    assert run([NEPHRON, "show", said, "d", "b.log"], merged=False)[2].startswith(b"nephron: 6000 of these lines could")
    # An option in a variable may have taken the numbers away.
    lines = "a.log:HIT\n" * 9 + "b.log:HIT\n" * 6000
    code, out, err = kept("rg+n+lines", lines, "a.log")[0]
    assert (code, out) == (0, b"a.log:HIT\n" * 9) and b"9 of these lines could" in err, (code, out, err)
    # Behind the name in quotes there may be a time.
    late = '"d/m\\303\\251thode.c"-2-2026-12-28 10:11:12 done\n'
    assert kept("git-grep+blocks", late + "--\n" + many.format("b.log"), "d", "d/m\u00e9thode.c") == [(0, late.encode(), b"")] * 2
    # It takes no longer when there is much of it.
    long = "a.log:1:HIT\n" + "".join(f"a.log-{n}-key:2:val\n" for n in range(2, 60000))
    began = time.time()
    assert kept("grep+n+lines", long, "a.log")[0][1] == long.encode() and time.time() - began < 3
    # Only a line that can be of two files is said to be.
    ugrep = "a.log:2:HIT\na.log-3-old:1:HIT\n"
    code, out, err = kept("grep+n+lines", ugrep + many.format("b.log"), "a.log")[0]
    assert (code, out) == (0, ugrep.encode()) and err.startswith(b"nephron: 1 of these lines could also be of another file."), (code, out, err)


@test
def the_part_of_a_file_has_what_the_program_says_of_it():
    long = "".join(f"src/a.log:{n}:HIT {'x' * 60}\n" for n in range(1, 600))
    stub("rg", f"printf '%s' '{long}'; echo 'rg: src/none.log: No such file or directory (os error 2)' >&2; exit 2")
    code, out, err = run([NEPHRON, "rg", "-n", "HIT", "src/a.log", "src/none.log"], merged=False)
    said = re.search(rb"show (\w+)", out)[1].decode()
    assert code == 2 and b"none.log" in err
    assert run([NEPHRON, "show", said, "src/none.log"])[1] == err
    assert run([NEPHRON, "show", said, "src"])[1] == long.encode() + err
    assert run([NEPHRON, "show", "abc\u00e9"])[0] == 2 and run([NEPHRON, "show", "abc\u00e9f"])[0] == 2


@test
def the_file_with_options_for_ripgrep_counts():
    plain = "a.log:1:HIT\na.log:2:HIT\na.log-3-old:1:HIT other\na.log-3-old:2:HIT more\n" + "".join(f"logs/of/the/server.log:{n}:HIT\n" for n in range(1, 40))
    stub("rg", f"printf '%s' '{plain}'")
    config = os.path.join(ROOT, "ripgreprc")
    for options, shorter in (("# mine\n--smart-case\n--glob=!dist\n", True), ("--no-context-separator\n", False), ("--context-separator=##\n", False), ("-A2\n", False), ("-N\n", False)):
        open(config, "w").write(options)
        out = run([NEPHRON, "rg", "-n", "HIT", "."], RIPGREP_CONFIG_PATH=config)[1].decode()
        assert (out != plain) == shorter, (options, out)
        piped = run([NEPHRON, "pipe", "rg+n"], plain.encode(), RIPGREP_CONFIG_PATH=config)[1].decode()
        assert piped == out, (options, piped)
    # What cannot be read again without waiting may say anything.
    os.mkfifo(config + ".fifo")
    assert run([NEPHRON, "rg", "-n", "HIT", "."], RIPGREP_CONFIG_PATH=config + ".fifo")[1].decode() == plain
    assert run([NEPHRON, "rg", "-n", "HIT", "."], RIPGREP_CONFIG_PATH=config + ".none")[1].decode() != plain


@test
def what_was_just_cut_is_kept_whatever_the_clock_says():
    home = os.path.join(ROOT, "later")
    os.makedirs(home + "/out", mode=0o700)
    os.chmod(home, 0o700)
    for i in range(400):
        path = f"{home}/out/old{i}"
        open(path, "w").write("nephron1 0 0\n")
        os.utime(path, (time.time() + 60,) * 2)
    out = shell(f"cat {ROOT}/long.txt | {NEPHRON} pipe rg", NEPHRON_HOME=home)[1]
    name = re.search(rb" show (\w+)\]\n$", out)[1].decode()
    assert run([NEPHRON, "show", name], NEPHRON_HOME=home)[:2] == (0, LONG.encode())
    assert len(os.listdir(home + "/out")) == 400


@test
def the_way_back_is_a_program_the_shell_can_run():
    other = os.path.join(ROOT, "other")
    os.makedirs(other)
    link = os.path.join(other, "nephron")
    def told():
        out = shell(f"cat {ROOT}/long.txt | {NEPHRON} pipe rg", PATH=other + ":" + os.environ["PATH"])[1]
        return re.search(rb"All: (.*) show \w+\]\n$", out)[1].decode()
    open(link, "w").close()
    assert told() == NEPHRON
    os.chmod(link, 0o755)
    assert told() == NEPHRON
    os.remove(link)
    os.symlink(NEPHRON, link)
    assert told() == "nephron"


@test
def nothing_is_cut_when_it_cannot_be_kept():
    stub("rg", "cat " + os.path.join(ROOT, "long.txt"))
    open(os.path.join(ROOT, "long.txt"), "w").write(LONG)
    # A place that refuses root too.
    closed = "/dev/null"
    code, out, _ = run([NEPHRON, "rg", "a b"], NEPHRON_HOME=closed + "/x")
    assert code == 0 and out == LONG.encode(), out[-200:]
    code, out, _ = shell(f"rg x | {NEPHRON} pipe rg", NEPHRON_HOME=closed + "/x")
    assert out == LONG.encode(), out[-200:]


@test
def a_folder_open_to_others_is_closed_to_them():
    home = os.path.join(ROOT, "open-home")
    os.makedirs(home)
    os.chmod(home, 0o775)
    out = shell(f"cat {ROOT}/long.txt | {NEPHRON} pipe rg", NEPHRON_HOME=home)[1]
    assert b"All: " in out and os.stat(home).st_mode & 0o777 == 0o700, out[-200:]
    code, _, err = run([NEPHRON, "gain"], merged=False, NEPHRON_HOME="/proc/none")
    assert code == 0 and b"nothing can be kept here" in err, err


@test
def a_name_that_is_not_one_shows_nothing():
    secret = os.path.join(ROOT, "secret")
    open(secret, "w").write("secret")
    for name in ("../../secret", secret, "", "-x", "a\nb", "../ledger.tsv", "zzzzz"):
        code, out, _ = run([NEPHRON, "show", name])
        assert code == 2 and b"secret\n" not in out and b"no output" in out, (name, out)


@test
def never_longer_than_the_command_wrote():
    for body in ("src/a.ts:1:x\nsrc/a.ts:2:y\n", "a\n" * 90, "src/a.ts:1:" + "y" * 180 + "\n", "\n" * 300, "--\n" * 200):
        open(os.path.join(ROOT, "body.txt"), "w").write(body)
        for name in ("rg", "ls"):
            stub(name, "cat " + os.path.join(ROOT, "body.txt"))
            out = run([NEPHRON, name, "x"])[1]
            assert len(out) <= len(body), (name, body[:40], out[:200])


@test
def nephron_can_be_turned_off():
    stub("rg", f"cat <<'EOF'\n{HITS}EOF")
    assert run([NEPHRON, "rg", "x"], NEPHRON="off")[1].decode() == HITS


# The hook.

def hook(agent, line, mode="default", **tool):
    given = {"tool_name": "Bash", "permission_mode": mode, "cwd": ROOT, "tool_input": {"command": line, **tool}}
    code, out, _ = run([NEPHRON, "hook", agent], json.dumps(given).encode())
    assert code == 0, (code, out)
    return json.loads(out)["hookSpecificOutput"] if out else None


@test
def a_command_past_the_time_limit_is_shown_as_it_goes():
    """Claude Code then moves it to the background, and the agent reads the file it writes to."""
    stub("just", "i=0; while [ $i -lt 8 ]; do i=$((i+1)); echo line $i; sleep 0.5; done; exit 3")
    line = hook("claude", "just check", timeout=3000)["updatedInput"]["command"]
    out = os.path.join(ROOT, "limit")
    p = subprocess.Popen(["bash", "-c", line], stdin=subprocess.DEVNULL, stdout=open(out, "wb"), stderr=subprocess.STDOUT, env=env(), start_new_session=True)
    time.sleep(1); assert open(out).read() == "", "held at first"
    time.sleep(1.5); early = open(out).read().count("\n")
    time.sleep(1); later = open(out).read().count("\n")
    assert 3 <= early < later < 8, (early, later)
    assert p.wait(10) == 3 and open(out).read() == "".join(f"line {i}\n" for i in range(1, 9)), open(out).read()
    # The limits the user has set for Claude Code count, and so do its own.
    def ends(tool, **set):
        given = {"tool_name": "Bash", "tool_input": {"command": "just check", **tool}}
        said = json.loads(run([NEPHRON, "hook", "claude"], json.dumps(given).encode(), **set)[1])
        return int(said["hookSpecificOutput"]["updatedInput"]["command"].rpartition(":")[2]) / 1000 - time.time()
    assert 112 < ends({}) < 117 and 24 < ends({}, BASH_DEFAULT_TIMEOUT_MS="30000") < 27
    assert 590 < ends({"timeout": 99999999}) < 597 and 40 < ends({"timeout": 99999999}, BASH_DEFAULT_TIMEOUT_MS="30000", BASH_MAX_TIMEOUT_MS="50000") < 47


@test
def the_hook_changes_the_line_and_nothing_else():
    got = hook("claude", "cd a && git diff -- 'é \"b\"'", timeout=90000, description="look")
    assert "permissionDecision" not in got, got
    assert got["updatedInput"] == {"command": f"set -o pipefail; cd a && git diff -- 'é \"b\"' 2>&1 | {NEPHRON} pipe git-diff", "timeout": 90000, "description": "look"}, got
    assert hook("claude", "git diff", run_in_background=True) is None
    assert hook("claude", "NEPHRON=off git diff") is None
    assert hook("claude", "git push && git diff | wc -l") is None
    got = hook("claude", "git diff; cat x | head", mode="bypassPermissions")
    assert got["updatedInput"]["command"].startswith("(set -o pipefail; git diff"), got
    got = hook("claude", "git diff; cat x | head")
    assert got["updatedInput"]["command"] == f"set -o pipefail; git diff 2>&1 | {NEPHRON} pipe git-diff; set +o pipefail; cat x | head", got
    for agent in ("claude", "codex"):
        got = hook(agent, "git diff | head")
        assert got["updatedInput"]["command"] == f"git diff | head | {NEPHRON} pipe git-diff{':codex' if agent == 'codex' else ''}", got
    got = hook("codex", "cd a && git diff")
    assert got == {"hookEventName": "PreToolUse", "permissionDecision": "allow", "updatedInput": {"command": f"cd a && {NEPHRON} git diff"}}, got


@test
def a_star_that_finds_nothing_ends_the_line_where_the_profile_says_so():
    stub("ls", 'echo "$@"')
    home = tempfile.mkdtemp(dir=ROOT)
    def lines(line):
        given = json.dumps({"tool_name": "Bash", "permission_mode": "bypassPermissions", "tool_input": {"command": line}}).encode()
        out = run([NEPHRON, "hook", "claude"], given, HOME=home)[1]
        return json.loads(out)["hookSpecificOutput"]["updatedInput"]["command"] if out else line
    assert "pipe ls" in lines("ls *.none; echo SURVIVED")
    open(f"{home}/.bashrc", "w").write("HISTSIZE=9\nshopt -s failglob\n")
    for line in ("ls *.none; echo SURVIVED", "ls *.none || echo SURVIVED", "ls a; ls *.none && echo a; echo SURVIVED",
                 "V='*.none'; ls $V; echo SURVIVED", "if ls *.none; then echo a; else echo SURVIVED; fi", "ls *.none\necho next",
                 "for f in a b; do ls $f*.none; echo SURVIVED; done; ls a", "ls *.none", "! ls *.none", "ls a* | head -1; echo next"):
        before, after = (run(["bash", "-O", "failglob", "-c", x], cwd=home)[:2] for x in (line, lines(line)))
        assert before == after, (line, lines(line), before, after)
        assert b"SURVIVED" not in after[1], after
    os.remove(os.path.join(BIN, "ls"))


@test
def the_file_bash_env_names_counts_and_no_file_is_waited_for():
    home = tempfile.mkdtemp(dir=ROOT)
    given = json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls *.none; echo SURVIVED"}}).encode()
    changed = lambda **more: run([NEPHRON, "hook", "claude"], given, HOME=home, **more)[1] != b""
    open(f"{home}/rc", "w").write("shopt -s failglob\n")
    open(f"{home}/calm", "w").write("HISTSIZE=9\n")
    os.mkdir(f"{home}/\u00b5")
    open(f"{home}/\u00b5/rc", "w").write("shopt -s fail\"glob\"\n")
    for name in (f"{home}/rc", "$HOME/rc", "${HOME}/rc", "$(echo rc)", "`echo rc`", "~/rc", "~root/rc", "$0.rc", "${1}", "$HOME/\u00b5/rc", f"{home}/\u00b5/rc"):
        assert not changed(BASH_ENV=name), name
    assert changed(BASH_ENV="$HOME/calm") and changed(BASH_ENV="") and changed(BASH_ENV="~/calm") and changed(BASH_ENV="$HOME/\u00b5/none")
    os.mkfifo(f"{home}/.bashrc")
    os.symlink(".bashrc", f"{home}/.profile")
    began = time.time()
    assert not changed() and time.time() - began < 2
    os.remove(f"{home}/.profile")
    os.remove(f"{home}/.bashrc")
    assert changed()
    open(f"{home}/.bash_aliases", "w").write("#" * 1000001)
    assert not changed()


@test
def the_hook_never_blocks():
    for junk in (b"", b"{", b"[]", b'{"tool_name":"Bash"}', b'{"tool_name":"Bash","tool_input":{"command":7}}', b'{"tool_name":"Read","tool_input":{}}', b"\xff\xfe"):
        for agent in ("claude", "codex"):
            code, out, _ = run([NEPHRON, "hook", agent], junk)
            assert (code, out) == (0, b""), (junk, code, out)


@test
def init_adds_what_undo_takes_out():
    file = os.path.join(ROOT, "settings.json")
    for text in ('{"permissions": {"allow": []}, "hooks": {"PreToolUse": []}}', '{\n\t"model": "opus" }', "{}"):
        open(file, "w").write(text)
        for agent in ("claude", "codex"):
            before = run([NEPHRON, "init", agent, "--dry-run", "--file", file])
            assert before[0] == 0 and open(file).read() == text, "a dry run writes nothing"
            assert run([NEPHRON, "init", agent, "--file", file])[0] == 0
            hooks = json.load(open(file))["hooks"]["PreToolUse"]
            assert hooks[-1]["hooks"][0]["command"] == f"{NEPHRON} hook {agent}", hooks
            assert b"has nephron already" in run([NEPHRON, "init", agent, "--file", file])[1]
            assert run([NEPHRON, "init", agent, "--undo", "--file", file])[0] == 0
            assert open(file).read() == text, "the file as it was, to the byte"
    # What somebody changed since then stays.
    assert run([NEPHRON, "init", "claude", "--file", file])[0] == 0
    changed = json.load(open(file))
    changed["model"] = "haiku"
    json.dump(changed, open(file, "w"))
    assert run([NEPHRON, "init", "claude", "--undo", "--file", file])[0] == 0
    assert json.load(open(file)) == {"model": "haiku"}


@test
def codex_rules_are_not_bypassed():
    home = os.path.join(ROOT, "codex")
    os.makedirs(home + "/rules", exist_ok=True)

    def asked(rules, line):
        open(home + "/rules/default.rules", "w").write(rules)
        given = json.dumps({"tool_name": "Bash", "cwd": ROOT, "tool_input": {"command": line}}).encode()
        out = run([NEPHRON, "hook", "codex"], given, CODEX_HOME=home)[1]
        return json.loads(out)["hookSpecificOutput"]["updatedInput"]["command"] if out else None

    for rules in ('prefix_rule(pattern=["git", "log"], decision="forbidden")',
                  "prefix_rule(pattern=['git','log'], decision='prompt')",
                  'prefix_rule(pattern=["git", ["log", "push"]], decision="allow")'):
        assert asked(rules, "git log -3") is None
        assert asked(rules, "ls -la && git log -3") is None
        assert asked(rules, "git log -3 | head") is None
        assert asked(rules, "git diff && ls -la") == f"{NEPHRON} git diff && {NEPHRON} ls -la"
    assert asked('G = "g" + "it"\nprefix_rule(pattern=[G, "log"], decision="forbidden")', "ls -la") is None
    assert asked('prefix_rule(pattern=["timeout"], decision="forbidden")', "timeout 3 git diff") is None
    # What cannot be read may be a rule about anything, and nobody waits for it.
    os.mkfifo(home + "/rules/more.rules")
    began = time.time()
    assert asked("", "ls -la") is None and time.time() - began < 2
    os.remove(home + "/rules/more.rules")
    assert asked("", "ls -la") is not None and asked("#" * 1000001, "ls -la") is None


if __name__ == "__main__":
    failed = 0
    for t in TESTS:
        if ONLY and t.__name__ not in ONLY: continue
        try:
            t()
            print("ok  ", t.__name__)
        except Exception as e:
            failed += 1
            print("FAIL", t.__name__, "-", type(e).__name__, str(e)[:600])
    shutil.rmtree(ROOT, ignore_errors=True)
    print(f"{failed} failed" if failed else "all passed")
    sys.exit(1 if failed else 0)
