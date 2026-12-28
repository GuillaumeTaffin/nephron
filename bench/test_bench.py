import json
from pathlib import Path
import unittest

from shorthand import lost
import run


class Facts(unittest.TestCase):
    def test_search_heading(self):
        self.assertEqual(lost(['src/a.ts:5:hi'], 'src/a.ts\n5:hi'), [])

    def test_braces(self):
        self.assertEqual(lost(['src/a.ts', 'src/b.ts'], 'src/{a.ts,b.ts}'), [])

    def test_path_list(self):
        self.assertEqual(lost(['a/b/x.ts', 'a/c.ts','a/hidden'], 'a/ (2 files)\nb/x.ts\nc.ts\nhidden'), ['a/hidden'])

    def test_find(self):
        self.assertEqual(lost(['dir/x', 'dir/y','dir/z'], '2F 1D:\n\ndir/ x y'), ['dir/z'])

    def test_rename(self):
        self.assertEqual(lost(['rename from src/x.ts', 'rename to src/y.ts'],
                              ' src/{x.ts => y.ts} | 0'), [])
        self.assertEqual(lost(['renamed'], 'R  old -> new'), [])

    def test_status_conflict(self):
        self.assertEqual(lost(['both modified','unmerged','both added'], 'UU a.ts'), ['both added'])

    def test_phrases(self):
        for phrase, fact in [('Not a git repository','not a git repository'),
                             ('ok (up-to-date)','Already up to date'), ('ok stashed','Saved'),
                             ('ok HEAD abcde12','detached HEAD'),
                             ('ok','Done in'), ('clean — nothing to commit','working tree clean'),
                             ('  remote-only (1):\n    feature/x','origin/feature/x'),
                             ('* main...origin/main [ahead 1, behind 2]','diverged')]:
            self.assertEqual(lost([fact],phrase), [])

    def test_merge(self):
        graph = '*   1234abc merge\n  |\\\n  | |\n| * 7654321 right\n* | 1234567 left'
        self.assertEqual(lost(['1234567 7654321'], graph), [])
        self.assertEqual(lost(['1234567 7654321'], graph.split('* |')[0]), ['1234567 7654321'])

    def test_ansi(self):
        self.assertEqual(lost(['x:2'], 'x:\x1b[32m2\x1b[0m'), [])

    def test_absent(self):
        self.assertEqual(lost(['full/path.ts','abc','def'], '.../path.ts\nabc...'), ['full/path.ts','def'])


class Runner(unittest.TestCase):
    def test_push(self):
        self.assertTrue(run.visible('cd x && timeout 2 git push'))
        self.assertFalse(run.visible('echo "git push"; rtk git push'))
        self.assertFalse(run.visible("cat <<'END'\ngit push\nEND"))

    def test_limits(self):
        self.assertEqual(len(run.visible_text('a'*30000,0)),30000)
        self.assertEqual(len(run.visible_text('a'*30001,0)),2048)
        self.assertTrue(run.visible_text('a'*10001+'z',1).endswith('z'))

    def test_guarded_replay(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir=run.SCRATCH) as tmp:
            wd=Path(tmp)
            (wd/'out').write_text('never print to wrong invocation')
            run.script(wd/'git', run.STUB)
            env=dict(EXPECTED=json.dumps(['git','status']),TRACE=str(wd/'trace'),
                     CODE='42',CASE=str(wd),STREAMS='[[1,"out"]]')
            wrong=run.invoke([wd/'git','status','-s'],wd,env)
            self.assertEqual((wrong.returncode,wrong.stdout),(119,b''))
            right=run.invoke([wd/'git','status'],wd,env)
            self.assertEqual((right.returncode,right.stdout),(42,(wd/'out').read_bytes()))
            self.assertEqual(len((wd/'trace').read_text().splitlines()),2)


class Context(unittest.TestCase):
    def test_word_counts(self):
        self.assertEqual(lost(['src/abc.ts'], '5 abc.ts', 'wc -l src/*.ts'), [])
        self.assertEqual(lost(['src/abc.ts'], '5 abc.ts', 'wc -l */*.ts'), ['src/abc.ts'])
        self.assertEqual(lost(['README.md'], '12L 60W 212B', 'wc README.md'), [])

    def test_git_counts(self):
        self.assertEqual(lost(['3 files changed'], 'ok 3 files +5 -1'), [])


class Consumers(unittest.TestCase):
    def test_probe(self):
        raw = [['grep', ['word'], 120, 'abc']]
        rewritten = [['grep',['-q',''],0,'empty'],['grep',['-e','word'],120,'abc']]
        self.assertEqual(run.consumer_data(raw),run.consumer_data(rewritten))
        rewritten[-1][-1]='changed'
        self.assertNotEqual(run.consumer_data(raw),run.consumer_data(rewritten))


class ReportConsistency(unittest.TestCase):
    """Check complete result sets when present, without printing any case details."""
    def test_saved_results(self):
        for folder in ('results','results-aside'):
            path = Path(__file__).resolve().parent / folder
            if not all((path/(key+'.json')).exists() for key in ('quality','time','memory','hook')):
                continue
            def read(key):
                return json.loads((path/(key+'.json')).read_text())
            quality = read('quality')
            for row in quality['rows']:
                for tool in ('raw','nephron','rtk'):
                    self.assertEqual(row[tool]['tokens'], row[tool]['bytes']/4)
                self.assertFalse(row['raw']['must'] or row['raw']['nice'])
                if row['method'] == 'replay':
                    for trace in row['trace'].values():
                        self.assertEqual(len(trace), 1)
                        self.assertTrue(trace == row['trace']['raw'])
                if not row['proposal']:
                    self.assertTrue(row['rtk'] == row['raw'])
            for trial in read('hook')['lines']:
                for key in ('nephron','bypass','rtk'):
                    if key in trial:
                        self.assertEqual(trial[key]['same'], run.same_result(trial[key],trial['raw']))
            for key in ('time','memory'):
                for series in read(key)['series'].values():
                    for batch in series['rounds']:
                        for val in batch['values'].values():
                            self.assertTrue(0 <= val['q1'] <= val['median'] <= val['q3'])
