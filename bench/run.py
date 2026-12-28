#!/usr/bin/env python3
"""Offline command-output benchmark. See README.md for the assumptions."""
import argparse
import ctypes
import datetime
import getpass
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import statistics
import subprocess as sp
import sys
import tempfile
import time

sys.dont_write_bytecode = True
from shorthand import lost
from grades import grades

HERE = Path(__file__).resolve().parent
SCRATCH = Path(tempfile.gettempdir())  # not in this repository: tools would take its settings for theirs
TOOLS = ('nephron', 'rtk')
SIZES = {'one line': 1, '2 KB': 2_000, '30 KB': 30_000,
         '1 MB': 1_000_000, '10 MB': 10_000_000}


def offline():
    """Deny opening Internet sockets for this process tree on Linux x86-64."""
    if platform.system() != 'Linux' or platform.machine() != 'x86_64':
        raise SystemExit('This runner needs Linux x86-64 (offline guard and /proc).')
    class Instruction(ctypes.Structure):
        _fields_ = [('code', ctypes.c_ushort), ('jt', ctypes.c_ubyte),
                    ('jf', ctypes.c_ubyte), ('k', ctypes.c_uint)]
    # seccomp_data.nr == socket and args[0] != AF_UNIX => EACCES
    filt = (Instruction * 6)((32, 0, 0, 0), (21, 0, 3, 41), (32, 0, 0, 16),
                             (21, 1, 0, 1), (6, 0, 0, 0x5000d), (6, 0, 0, 0x7fff0000))
    class Program(ctypes.Structure):
        _fields_ = [('len', ctypes.c_ushort), ('filter', ctypes.POINTER(Instruction))]
    prctl = ctypes.CDLL(None).prctl
    if prctl(38, 1, 0, 0, 0) or prctl(22, 2, ctypes.byref(Program(len(filt), filt))):
        raise SystemExit('Could not apply offline guard')


def capacity():
    while int(re.search(r'MemAvailable:\s+(\d+)', Path('/proc/meminfo').read_text())[1]) < 1572864:
        print('Waiting for 1.5 GiB of available memory', file=sys.stderr)
        time.sleep(10)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def invoke(argv, cwd=None, env=None, data=None, split=False):
    capacity()
    return sp.run(argv, cwd=cwd or work, env=env or base, input=data,
                  stdin=sp.DEVNULL if data is None else None, stdout=sp.PIPE,
                  stderr=sp.PIPE if split else sp.STDOUT, timeout=60)


def event(line, mode='default'):
    return json.dumps(dict(session_id='benchmark', cwd=str(work), permission_mode=mode,
                           hook_event_name='PreToolUse', tool_name='Bash',
                           tool_input=dict(command=line, description='Inspect changes',
                                           timeout=120000, run_in_background=False))).encode()


def setup(args, tmp):
    global work, base, lab, bins, meta
    work, lab = Path(tmp), args.lab.resolve() if args.lab else None
    bins = work / 'bin'
    bins.mkdir()
    home = work / 'home'
    home.mkdir(mode=0o700)
    base = dict(PATH=f"{bins}:{os.environ['PATH']}", LANG='en_US.UTF-8', TERM='dumb',
                HOME=str(home), TMPDIR=str(work), CLAUDECODE='1', AI_AGENT='claude-code_agent',
                NEPHRON_HOME=str(home / 'nephron'), RTK_TELEMETRY_DISABLED='1',
                GIT_ALLOW_PROTOCOL='file', GIT_CONFIG_NOSYSTEM='1', GIT_EDITOR='true',
                GIT_CEILING_DIRECTORIES=str(work.parent), RAYON_NUM_THREADS='4')
    meta = dict(date=str(datetime.datetime.now(datetime.timezone.utc).date()),
                kernel=platform.release(), cpu=re.search('model name.*?: (.*)', Path('/proc/cpuinfo').read_text())[1],
                cores=len(os.sched_getaffinity(0)), load=os.getloadavg(), tools={}, warnings=[])
    for name, src in [('nephron', args.nephron), ('rtk', args.rtk), *([('full', args.full)] if args.full else [])]:
        try:
            dst = bins / name
            shutil.copyfile(src, dst)
            dst.chmod(0o755)
            version = invoke([name, '--version'], split=True)
            if version.returncode:
                raise ValueError('version check failed')
            meta['tools'][name] = dict(version=version.stdout.decode().strip(),
                                      sha256=digest(dst.read_bytes()))
        except (OSError, ValueError, sp.TimeoutExpired) as e:
            meta['warnings'].append(f'{name} unavailable ({e})')
    if 'rtk' in meta['tools']:
        config = invoke(['rtk', 'config', '--create'])
        if config.returncode:
            meta['warnings'].append('rtk config --create failed')
    if not shutil.which('rg', path=base['PATH']):
        meta['warnings'].append('No rg here: the sizes are measured with grep')


def stats(values):
    q1, med, q3 = statistics.quantiles(values, n=4, method='inclusive')
    return dict(q1=round(q1, 4), median=round(med, 4), q3=round(q3, 4))


def jobs(label):
    available = meta['tools']
    if label in ('version', 'hook'):
        return {tool: ([tool, '--version'] if label == 'version' else [tool, 'hook', 'claude'])
                for tool in available if label == 'version' or tool != 'full'}
    data = work / 'data'
    data.mkdir(exist_ok=True)
    program = 'rg' if shutil.which('rg', path=base['PATH']) else 'grep'
    # One file, so no parallel traversal noise or ambiguous order.
    with (data / 'orders.ts').open('wb') as f:
        n = 0
        size = 0
        while size < SIZES[label]:
            n += 1
            line = f'export const order{n:06} = lookup("needle", customer, "invoice-{n:06}", warehouse);\n'.encode()
            f.write(line)
            size += len(line) + len(f'data/orders.ts:{n}:')
    raw = [program, '-n' if program == 'rg' else '-rn', 'needle', 'data']
    variants = {'raw': raw}
    variants.update({t: [t] + raw for t in available if t != 'full' or label == 'one line'})
    if 'nephron' in available:
        variants['pipe'] = [raw, ['nephron', 'pipe', program]]
    return variants


def sample(cmd, inp, memory=False):
    capacity()
    with (work / 'sink').open('wb') as sink:
        opts = dict(env=base, cwd=work, stderr=sp.STDOUT)
        start = time.perf_counter_ns()
        producer = None
        feed = sp.PIPE if inp else sp.DEVNULL
        if isinstance(cmd[0], list):
            producer = sp.Popen(cmd[0], stdin=sp.DEVNULL, stdout=sp.PIPE, **opts)
            feed = producer.stdout
            cmd = cmd[1]
        child = sp.Popen(cmd, stdin=feed, stdout=sink, **opts)
        if producer:
            feed.close()
        peak = 0
        if memory:
            status = Path(f'/proc/{child.pid}/status')
            while child.poll() is None:
                try:
                    match = re.search(rb'VmHWM:\s+(\d+)', status.read_bytes())
                except ProcessLookupError:
                    break
                if match:
                    peak = max(peak, int(match[1]))
                time.sleep(0.0001)
        child.communicate(inp)
        if producer:
            producer.wait()
        ms = (time.perf_counter_ns() - start) / 1e6
        if child.returncode or (producer and producer.returncode):
            raise ValueError(f'command failed: {cmd}')
        return (peak if memory else ms), sink.tell()


def performance(memory=False):
    result = dict(series={})
    if memory:
        result['files'] = {}
        for t in meta['tools']:
            p = bins / t
            size = dict(shipped=p.stat().st_size)
            if shutil.which('strip') and not invoke(['strip', '-o', work / 'stripped', p]).returncode:
                size['stripped'] = (work / 'stripped').stat().st_size
            result['files'][t] = size
    for label in (list(SIZES) if memory else ['version', 'hook', *SIZES]):
        variants = jobs(label)
        if memory:
            variants.pop('full', None)
        if not variants:
            continue
        print('memory' if memory else 'time', label, flush=True)
        inp = event('git status && git diff --stat') if label == 'hook' else None
        count = 7 if memory else {'10 MB': 11, '1 MB': 31}.get(label, 101)
        sizes = {t: sample(cmd, inp)[1] for t, cmd in variants.items()}
        series = result['series'][label] = dict(output_bytes=sizes, rounds=[])
        for attempt in range(3):
            run = dict(load=os.getloadavg(), n=count)
            observations = {t: [] for t in variants}
            order = list(variants)
            for i in range(count):
                order = order[1:] + order[:1]
                for t in order:
                    observations[t].append(sample(variants[t], inp, memory)[0])
            values = {t: stats(v) for t, v in observations.items()}
            for t, row in values.items():
                if memory:
                    row['peak'] = max(observations[t])
                elif 'raw' in values:
                    row['added_ms'] = round(row['median'] - values['raw']['median'], 4)
            run.update(values=values, load_end=os.getloadavg())
            series['rounds'].append(run)
            wide = any(v['q3'] - v['q1'] > v['median'] * 0.30 for v in values.values())
            if memory or not wide:
                break
            if attempt < 2:
                print('wide quartiles, repeating', label, flush=True)
    return result


# Use only the private PATH for replay. A different request never gets the fixture.
STUB = r'''
import os, json, sys
name = os.path.basename(sys.argv[0])
args = [name] + sys.argv[1:]
with open(os.environ['TRACE'], 'a') as log:
    log.write(json.dumps(args)+'\n')
if args != json.loads(os.environ['EXPECTED']):
    sys.exit(119)
for fd, fn in json.loads(os.environ['STREAMS']):
    with open(os.environ['CASE']+'/'+fn,'rb') as f:
        with os.fdopen(fd, 'wb', closefd=False) as target:
            target.write(f.read())
sys.exit(int(os.environ['CODE']))
'''
PROGRAMS = set('git rg grep fd fdfind ls tree find wc cat sed blood just cargo pnpm npm node npx curl docker pytest python3 ps playwright tsc vp jest vitest rustc head tail'.split())


def script(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f'#!{sys.executable} -S\n' + body)
    path.chmod(0o755)


def plan(tool, line):
    """The line the hook of `tool` puts in the place of `line`."""
    p = invoke([tool, 'rewrite', line], split=True)
    if p.returncode not in (0, 1, 3):
        raise ValueError(f'{tool} rewrite failed ({p.returncode})')
    return p.stdout.decode().strip() or line


def streams(path):
    out, err, merged = [(path / name).read_bytes() for name in ('out', 'err', 'merged')]
    if not err or not out:
        return [(1 if not err else 2, 'merged')]
    if merged == err + out:
        return [(2, 'err'), (1, 'out')]
    return [(1, 'out'), (2, 'err')]


def replay(case, cmd, lines, code):
    trace = work / 'trace'
    args = shlex.split(cmd)
    if not args or args[0] not in PROGRAMS | {'node_modules/.bin/playwright'}:
        raise ValueError('unsupported program')
    expected = [Path(args[0]).name, *args[1:]]
    parts = streams(case)
    env = dict(base, PATH=f'{work}/stubs:{bins}', TRACE=str(trace), EXPECTED=json.dumps(expected),
               CASE=str(case), CODE=str(code), STREAMS=json.dumps(parts))
    outputs, logs = {}, {}
    for name, line in lines.items():
        if name != 'raw' and line == cmd:
            outputs[name] = outputs['raw']
            continue
        trace.write_text('')
        result = invoke(['/bin/bash', '-c', line], cwd=work / 'mock', env=env)
        logs[name] = [json.loads(row) for row in trace.read_text().splitlines()]
        outputs[name] = (result.stdout, result.returncode)
    return (outputs if all(log == [expected] for log in logs.values()) else None,
            logs, [fn for _, fn in parts])


def cases_in(folder):
    for path in sorted(folder.glob('*/*')):
        if path.is_dir():
            yield path, path.parent.name + '/' + path.name


def init_stubs():
    for name in PROGRAMS:
        script(work / 'stubs' / name, STUB)
    script(work / 'mock/node_modules/.bin/playwright', STUB)


HOOK_STUB = r'''
import sys, os, json, hashlib, subprocess
args = sys.argv[1:]
name = os.path.basename(sys.argv[0])
def record(value):
    with open(os.environ['TRACE'], 'a') as f:
        f.write(json.dumps(value)+'\n')
if name == 'mise':
    inner = args[args.index('--')+1:]
    os.execvp(inner[0],inner)
elif name in ('head', 'tail', 'grep', 'wc', 'jq', 'cat'):
    data = sys.stdin.buffer.read()
    record([name,args,len(data),hashlib.sha256(data).hexdigest()])
    sys.exit(subprocess.run(['/usr/bin/'+name, *args],input=data).returncode)
elif name == 'mark':
    record([name,args])
elif name == 'git':
    if 'push' in args:
        record(['push',args[args.index('push')+1:]])
    elif 'missing' in args:
        print('fatal: bad revision missing', file=sys.stderr)
        sys.exit(128)
    elif 'status' in args:
        if any(a.startswith('--porcelain') for a in args):
            print('## main\n M src/orders.ts\n?? todo.md')
        else:
            print('On branch main\nChanges not staged for commit:\n\tmodified:   src/orders.ts\nUntracked files:\n\ttodo.md')
    elif 'diff' in args:
        print('diff --git a/orders.ts b/orders.ts\n--- a/orders.ts\n+++ b/orders.ts\n@@ -1 +1 @@\n-old\n+new')
    elif 'log' in args:
        for n in range(35):
            print(f'{n:07x} fix: order number {n}')
    elif 'rev-parse' in args:
        print('a'*40)
elif name == 'rg':
    if 'absent' in args:
        sys.exit(1)
    for n in range(1,101):
        print(f'src/orders.ts:{n}: // TODO item {n}')
elif name == 'npm':
    print('{"dependencies":{"example":{"version":"1.0.0"}}}' if 'ls' in args else '12 tests passed')
'''


def visible(line):
    # Only the simple, literal push commands in lines.json are assessed.
    before = line.split('<<', 1)[0]
    lex = shlex.shlex(before.replace('\n', ';'), posix=True, punctuation_chars=';&|()')
    lex.whitespace_split = True
    part = []
    for word in [*lex, ';']:
        if re.fullmatch(r'[;&|()]+', word):
            if part[:1] == ['timeout']:
                part = part[2:]
            if part[:2] == ['git', 'push']:
                return True
            part = []
        else:
            part.append(word)
    return False


def shell(line):
    wd = work / 'shell'
    if wd.exists():
        shutil.rmtree(wd)
    (wd / 'x').mkdir(parents=True)
    trace = work / 'consumers'
    trace.write_text('')
    env = dict(base, PATH=f'{work}/commands:{bins}', TRACE=str(trace))
    p = invoke(['/bin/bash', '--noprofile', '--norc', '-c', line], wd, env)
    files = {str(f.relative_to(wd)): digest(f.read_bytes()) for f in wd.rglob('*') if f.is_file()}
    return dict(code=p.returncode, consumers=[json.loads(x) for x in trace.read_text().splitlines()],
                redirects=files, push_visible=visible(line))


def consumer_data(events):
    """Compare actual stdin, retaining internal probes in the full trace."""
    result = []
    for event in events:
        name, args, *payload = event
        # rtk probes grep for flag support on a separate empty stream.
        if name == 'grep' and args[-2:] == ['-q', ''] and payload[0] == 0:
            continue
        result.append([name, *payload] if payload else event)
    return result


def same_result(trial, baseline):
    return (trial['code'] == baseline['code'] and trial['redirects'] == baseline['redirects']
            and consumer_data(trial['consumers']) == consumer_data(baseline['consumers']))


def hooks():
    for name in 'git rg npm mise mark head tail wc grep jq cat'.split():
        script(work / 'commands' / name, HOOK_STUB)
    (work / 'commands/timeout').symlink_to('/usr/bin/timeout')
    results = []
    for line in json.loads((HERE / 'lines.json').read_text()):
        if ' jq ' in line and not Path('/usr/bin/jq').exists():
            meta['warnings'].append('Skipped jq line (jq missing)')
            continue
        baseline = shell(line)
        row = dict(line=line, raw=baseline)
        for tool, mode, key in [('nephron','default','nephron'), ('nephron','bypassPermissions','bypass'),
                                ('rtk','default','rtk')]:
            if tool not in meta['tools']:
                continue
            data = event(line, mode)
            p = invoke([tool, 'hook', 'claude'], data=data, split=True)
            reply = json.loads(p.stdout or '{}').get('hookSpecificOutput', {})
            update = reply.get('updatedInput', json.loads(data)['tool_input'])
            command = update.get('command', '')
            trial = shell(command)
            trial.update(command=command.replace(str(bins) + '/', ''), changed=command != line,
                         hook_code=p.returncode, decision=reply.get('permissionDecision'),
                         fields_preserved=all(update.get(k) == v for k, v in
                           json.loads(data)['tool_input'].items() if k != 'command'),
                         same=same_result(trial, baseline))
            row[key] = trial
        results.append(row)
    return dict(lines=results)


NOTICE = re.compile(r'\[nephron: cut |\[rtk\] capped|\[full diff:|\d+ lines omitted|\(.*?truncated\)|\brtk recall [0-9a-f]+|\b\d+ (?:more (?:lines|files|matches|in)|hidden|omitted|truncated)|\[.*?truncated.*?\]', re.I)


def decoded(data):
    return data.decode('utf-8', 'replace')


def visible_text(text, code):
    if code:
        return text if len(text) <= 10000 else text[:5000] + '\n…\n' + text[-5000:]
    return text if len(text) <= 30000 else decoded(text.encode()[:2048])


def normalize(data):
    """As the captures were: the folder of the work and the name of the user say nothing."""
    for path in filter(None, (lab, work / 'state', work)):
        data = data.replace(str(path).encode(), b'/work')
    return re.sub(rb'(?<![a-zA-Z0-9])' + getpass.getuser().encode() + rb'(?![a-zA-Z0-9])', b'adaex', data)


def recovery(tool, text, raw, cwd):
    pattern = r'\bnephron show ([a-zA-Z0-9_-]+)' if tool == 'nephron' else r'\brtk recall ([0-9a-f]+)'
    ids = list(dict.fromkeys(re.findall(pattern, text)))
    requests = [[tool, 'show' if tool == 'nephron' else 'recall', ident] for ident in ids]
    if tool == 'rtk' and '[full diff: rtk git diff --no-compact]' in text:
        requests.append(['rtk','git','diff','--no-compact'])
    if not requests:
        return None
    def compare(command):
        got = invoke(command, cwd=cwd, split=True)
        got.stdout = normalize(got.stdout)
        return dict(code=got.returncode, bytes=len(got.stdout), exact=got.stdout == raw and got.returncode == 0,
                    same_lines=sorted(got.stdout.splitlines()) == sorted(raw.splitlines()) and got.returncode == 0)
    checks = []
    for argv in requests:
        row = dict(command=' '.join(argv if argv[1]=='git' else argv[:2] + ['ID']), hint=compare(argv))
        if argv[1] == 'recall':
            row['full'] = compare(argv + ['--full'])
        checks.append(row)
    return checks


def tokenizer():
    """A real one if there is one here: tiktoken, with its o200k_base already in TIKTOKEN_CACHE_DIR. Else only bytes / 4."""
    try:
        import tiktoken
        return tiktoken.get_encoding('o200k_base')
    except Exception as e:
        meta['warnings'].append(f'No tokenizer here ({type(e).__name__}): tokens are bytes / 4 only')


def score(name, pair, facts, raw, cwd, cmd, grade, encoding):
    data, code = pair
    text = decoded(data)
    view = visible_text(text, code)
    answer = dict(bytes=len(data), tokens=len(data)/4, code=code, visible_bytes=len(view.encode()),
                  announced=False, recovery=None)
    if encoding:
        answer['counted_tokens'] = len(encoding.encode_ordinary(text))
    for key in ['must', 'nice']:
        answer[key] = lost(facts.get(key, []), text, cmd)
        answer['visible_' + key] = lost(facts.get(key, []), view, cmd) if view != text else answer[key]
    if name != 'raw' and data != raw:
        answer['announced'] = bool(NOTICE.search(text))
        answer['recovery'] = recovery(name, text, raw, cwd)
    gone = [f[0] if isinstance(f, list) else f for key in ('must', 'nice') for f in answer[key]]
    for level in ('needed', 'sometimes'):
        answer[level] = [f for f in gone if grade[f] == level]
    answer['unsaid'] = [] if answer['announced'] else answer['sometimes']
    return answer


def quality(folder):
    init_stubs()
    encoding = tokenizer()
    rows, excluded = [], []
    if not folder.is_dir() or not list(cases_in(folder)):
        meta['warnings'].append('No cases found')
    if not all(t in meta['tools'] for t in TOOLS):
        meta['warnings'].append('Quality comparison requires both tools')
        return dict(rows=[], excluded=[])
    for path, name in cases_in(folder):
        capacity()
        row = dict(case=name)
        try:
            cmd = row['cmd'] = (path / 'cmd').read_text().strip()
            code = int((path / 'code').read_text())
            facts = json.loads((path / 'facts.json').read_text())
            merged = (path / 'merged').read_bytes()
            row.update(captured_bytes=len(merged), captured_code=code,
                       facts={k:len(facts.get(k, [])) for k in ('must','nice')})
            grade = grades(path)
            row['grades'] = {k: sum(v == k for v in grade.values()) for k in ('needed', 'sometimes', 'noise')}
            if ';' in cmd or '$!' in cmd:
                raise ValueError('process-specific shell state')
            lines = dict(raw=cmd, **{tool: plan(tool, cmd) for tool in TOOLS})
            row['proposal'] = lines['rtk'] if lines['rtk'] != cmd else None
            cwd, outputs = work / 'mock', None
            if ' | ' not in cmd:
                outputs, row['trace'], row['streams'] = replay(path, cmd, lines, code)
            if outputs is None:
                row['method'] = 'live'
                outputs, cwd = live(name, lines)
            else:
                row['method'] = 'replay'
            raw = outputs['raw'][0]
            row['matches_capture'] = raw == merged
            if outputs['raw'][1] != code:
                raise ValueError('live exit differs from capture')
            for tool in ('raw', *TOOLS):
                row[tool] = score(tool, outputs[tool], facts, raw, cwd, cmd, grade, encoding)
            if row['raw']['must'] or row['raw']['nice']:
                raise ValueError('raw baseline lacks annotated facts')
            rows.append(row)
        except (OSError, ValueError, KeyError, sp.TimeoutExpired) as e:
            row['reason'] = str(e).replace(str(work),'$TMP')
            excluded.append(row)
    return dict(rows=rows, excluded=excluded)


def live(name, lines):
    """Runs a case again, in the state it was captured in, once for each tool."""
    if not lab:
        raise ValueError('needs the folders of the captures (--lab)')
    outputs = {}
    for tool, line in lines.items():
        if tool != 'raw' and line == lines['raw']:
            outputs[tool] = outputs['raw']
            continue
        state = work / 'state'
        if state.exists():
            sp.run(['chmod', '-R', 'u+rwX', state], check=True)
            shutil.rmtree(state)
        state.mkdir()
        made = invoke([sys.executable, HERE / 'lab/states.py', lab, name, state], split=True)
        if made.returncode:
            raise ValueError('no state: ' + decoded(made.stderr).strip()[-200:])
        made = json.loads(made.stdout)
        wd = Path(made['cwd'])
        p = invoke(['/bin/bash', '-c', line], wd, dict(base, **made.get('env', {})))
        outputs[tool] = (normalize(p.stdout), p.returncode)
    return outputs, wd


def main():
    import report
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('nephron','rtk','cases','out'):
        parser.add_argument('--'+key, required=True, type=Path)
    parser.add_argument('--full', type=Path, help='optional default-edition rtk')
    parser.add_argument('--lab', type=Path, help='the folder that bench/lab/build.sh made, for the cases that run live')
    parser.add_argument('--only', choices=['time','memory','hook','quality'])
    args = parser.parse_args()
    offline()
    capacity()
    args.out.mkdir(exist_ok=True, parents=True)
    original = os.sched_getaffinity(0)
    with tempfile.TemporaryDirectory(dir=SCRATCH) as tmp:
        setup(args, tmp)
        if not args.cases.is_dir():
            meta['warnings'].append('Cases folder unavailable')
        initial_warnings = meta['warnings'].copy()
        for k, fn in [('quality',lambda:quality(args.cases.resolve())), ('time',performance),
                      ('memory',lambda:performance(True)), ('hook',hooks)]:
            if args.only and k != args.only:
                continue
            meta['warnings'] = initial_warnings.copy()
            print('Starting', k, flush=True)
            meta['load'] = os.getloadavg()
            os.sched_setaffinity(0, sorted(original)[:4] if k in ('hook','quality') else original)
            try:
                data = fn()
            except (OSError, ValueError, sp.TimeoutExpired) as e:
                meta['warnings'].append(f'{k} failed: {e}')
                data = dict(rows=[], excluded=[], series={}, files={}, lines=[])
            finally:
                os.sched_setaffinity(0, original)
            dest = args.out/(k+'.json')
            dest.write_text(json.dumps(dict(meta=meta,**data),indent=2,ensure_ascii=False)+'\n')
            report.write(args.out)
            for warning in meta['warnings']:
                print(warning, file=sys.stderr)


if __name__ == '__main__':
    main()
