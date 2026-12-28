"""All displayed results come from the machine-readable files in one output directory."""
import json
import statistics
from pathlib import Path

TOOLS = ('nephron','rtk')


def table(lines, headings, rows):
    lines.extend(['', '| ' + ' | '.join(headings) + ' |', '|' + '---|' * len(headings)])
    for values in rows:
        lines.append('| ' + ' | '.join(str(v).replace('|','\\|').replace('\n',' ') for v in values) + ' |')
    lines.append('')


KINDS = ('must', 'needed', 'unsaid')


def summary(rows, key):
    return [sum(len(r[key][kind]) for r in rows) for kind in KINDS]


def fmt(value):
    return f'{value:,.1f}'.removesuffix('.0')


def family(group, rows):
    def saving(key):
        return fmt(statistics.median(100*(1-r[key]['bytes']/r['raw']['bytes'])
                                     if r['raw']['bytes'] else 0 for r in rows)) + '%'
    def pair(key):
        return ' / '.join(map(str,summary(rows,key)))
    return [group, len(rows), sum(not r['proposal'] for r in rows),
            *(fmt(statistics.median(r[k]['bytes'] for r in rows)) for k in ('raw', *TOOLS)),
            *(saving(k) for k in TOOLS), *(pair(k) for k in TOOLS)]


def whole(lines, rows):
    """The outputs an agent is shown whole: the longer ones it gets as a preview, whatever a filter makes of them."""
    rows = [r for r in rows if r['raw']['visible_bytes'] == r['raw']['bytes']]
    lines.extend(['### Outputs an agent is shown whole', '',
                  f'{len(rows)} cases. Claude Code shows a preview of any longer output, so what is saved there counts for less.'])
    def line(name, group):
        size = {k: sum(r[k]['bytes'] for r in group) for k in ('raw', *TOOLS)}
        saved = [f"{100 * (1 - size[k] / size['raw']):.1f}%" if size['raw'] else '–' for k in TOOLS]
        facts = [f"{sum(len(r[k]['needed']) for r in group)} in {sum(bool(r[k]['needed']) for r in group)}" for k in TOOLS]
        return size['raw'], [name, len(group), f"{size['raw']:,}", *saved, *facts]
    families = [line(f, [r for r in rows if r['case'].split('/')[0] == f]) for f in {r['case'].split('/')[0] for r in rows}]
    table(lines, ['Family', 'Runs', 'Raw B', 'nephron saved', 'rtk saved', 'nephron lost', 'rtk lost'],
          [cells for _, cells in sorted(families, key=lambda f: (-f[0], f[1]))] + [line('All', rows)[1]])
    lines.extend(['Saved is by volume. Lost counts the needed facts that are gone, and in how many cases.', ''])


def differences(rows, a, b):
    def worse(row):
        reasons = []
        if row[a]['code'] != row['raw']['code'] == row[b]['code']:
            reasons.append('exit')
        for key, word in zip(KINDS, ('strict', 'needed', 'unsaid')):
            d = len(row[a][key])-len(row[b][key])
            if d > 0:
                reasons.append(f'{d} {word}')
        if row[a]['bytes'] > row[b]['bytes']:
            reasons.append(f"{row[a]['bytes']-row[b]['bytes']:,} B")
        return ', '.join(reasons)
    return [[r['case'], reason] for r in rows if (reason := worse(r))]


def quality(lines, data):
    rows, skipped = data['rows'], data['excluded']
    if not rows:
        lines.append('No comparable cases.')
    else:
        n = len(rows)
        groups = sorted({r['case'].split('/')[0] for r in rows})
        lines.extend(['## Output and facts','',
            f"{n} comparable cases, {sum(r['method']=='live' for r in rows)} live, "
            f"{sum(r['method']=='replay' for r in rows)} replays and {len(skipped)} exclusions. "
            'The raw rtk column counts proposals left unchanged or absent. '
            'Byte counts and percentage savings are separate medians across commands. '
            'An empty baseline counts as 0% saving. Lost: strict count / needed facts / useful sometimes and gone without a word '
            '(see docs/grading.md).'])
        table(lines,['Family','Runs','Raw rtk','Raw B','nephron B','rtk B','nephron saved','rtk saved','nephron lost','rtk lost'],
              [family(g,[r for r in rows if r['case'].split('/')[0]==g]) for g in groups]+[family('All',rows)])
        total = [sum(r['facts'][k] for r in rows) for k in ('must','nice')]
        level = [sum(r['grades'][k] for r in rows) for k in ('needed', 'sometimes', 'noise')]
        lines.extend([f'{total[0]:,} facts in the strict count and {total[1]:,} optional ones. A repeated fact counts each time it was annotated. '
                      f'By their grade: {level[0]:,} needed, {level[1]:,} useful sometimes, {level[2]:,} noise.',
                      'The Claude estimate keeps a 2 KiB preview over 30,000 characters on success and about 10,000 characters of head and tail on failure. It excludes notices added by the agent and any later retrieval.'])
        def overall(k):
            return [k, f"{sum(r[k]['bytes'] for r in rows):,}",f"{sum(r[k]['tokens'] for r in rows):,.2f}" ,
                    sum(r[k]['code']!=r['raw']['code'] for r in rows),
                    sum(bool(r[k]['must']) for r in rows),sum(r[k]['announced'] for r in rows),
                    sum(r[k]['visible_bytes'] != r[k]['bytes'] for r in rows),
                    f"{sum(r[k]['visible_bytes'] for r in rows):,}",
                    sum(len(r[k]['visible_must']) for r in rows)]
        table(lines,['Tool','Total B','B / 4 tokens','Changed exits','Cases losing must','Cut signals',
                     'Claude clips','Visible B','Visible must lost'],[overall(k) for k in ('raw',*TOOLS)])
        for k in TOOLS:
            rec = [a for r in rows for a in (r[k]['recovery'] or [])]
            exact = sum(a['hint']['exact'] for a in rec)
            ok = sum(a['hint']['code']==0 for a in rec)
            more = ''
            if k == 'rtk':
                more = f" Of {sum('full' in a for a in rec)} recall hints tested with `--full`, {sum(a['full']['exact'] for a in rec if 'full' in a)} matched."
            lines.extend([f'Of {len(rec)} {k} recovery hints, {ok} returned success and {exact} reproduced the raw output byte for byte.{more}', ''])
        lines.extend(['The comparison below lists independent disadvantages. A command can appear on both sides when a smaller output loses more facts. A larger output alone does not imply worse fidelity.'])
        for a,b in (TOOLS, TOOLS[::-1]):
            lines.append(f'### Where {a} did worse than {b}')
            table(lines,['Case','Extra losses, changed exit or extra bytes'],differences(rows,a,b))
        lines.extend(['### Case methods and exit codes','',
                      'A dash in the rewrite column means rtk kept the raw output. The JSON has the proposal, argument trace, missing facts, and retrieval checks.'])
        table(lines,['Case','Method','Rewrite','Exit raw / nephron / rtk','Bytes raw / nephron / rtk'],
              [[r['case'],r['method'],'yes' if r['proposal'] else '–',
                *(' / '.join(str(r[k][f]) for k in ('raw',*TOOLS)) for f in ('code','bytes'))] for r in rows])
    if skipped:
        lines.append('### Exclusions')
        table(lines,['Case','Reason'],[[r['case'],r['reason']] for r in skipped])


def performance(lines, data, memory):
    if memory:
        lines.append('## Binary sizes and peak memory')
        table(lines,['Tool','Shipped B','Stripped B'], [[k,v['shipped'],v.get('stripped','unavailable')] for k,v in data['files'].items()])
        lines.append('Maximum observed VmHWM in KiB over seven runs per size. Each column tracks only the named process. Sampling can miss the final allocation.')
    else:
        lines.extend(['## Wall time','',
                      'Milliseconds, median [Q1, Q3]. The last number in each cell is the difference from the raw median. '
                      'All rounds are shown, including repeats under contention. Load is the one-minute average at the start and end.'])
    rows = []
    for label,series in data['series'].items():
        for i,run in enumerate(series['rounds']):
            cells = [label + (f' (again, {i + 1})' if i else ''),series['output_bytes'].get('raw','–'),run['n'],
                     f"{run['load'][0]:.1f} → {run['load_end'][0]:.1f}"]
            for k in ('raw','nephron','pipe','rtk','full'):
                v = run['values'].get(k)
                if not v:
                    cells.append('–')
                elif memory:
                    cells.append(f"{v['peak']:,}")
                else:
                    d = f" {v['added_ms']:+.2f}" if k != 'raw' and 'added_ms' in v else ''
                    cells.append(f"{v['median']:.2f} [{v['q1']:.2f}, {v['q3']:.2f}]{d}")
            rows.append(cells)
    table(lines,['Series','Raw B','Runs','Load','Raw','nephron','nephron pipe','rtk OSS','rtk full'],rows)


def hooks(lines,data):
    cases = data['lines']
    lines.extend(['## Claude hooks','',
                  'Bash trials compare exit status, consumer inputs, branch markers and redirected files. '
                  'Visibility estimates whether the literal git push command still matches a deny rule after rewriting. No live agent ran.'])
    rows = []
    for key in ('nephron','bypass','rtk'):
        pairs = [(c['raw'], c[key]) for c in cases if key in c]
        if not pairs:
            continue
        pushes = [v for raw,v in pairs if raw['push_visible']]
        rows.append([key,len(pairs),sum(v['changed'] for _,v in pairs),
                     sum(not v['same'] for _,v in pairs),sum(not v['fields_preserved'] for _,v in pairs),
                     f"{sum(v['push_visible'] for v in pushes)}/{len(pushes)}"])
    table(lines,['Mode','Lines','Changed','Different result','Lost fields','Push visible'],rows)
    for k in ('nephron','bypass','rtk'):
        bad = [c['line'] for c in cases if k in c and not c[k]['same']]
        if bad:
            lines.extend([f'{k} changed the observed result of ' + ', '.join(f'`{line}`' for line in bad) + '.', ''])


def write(out):
    parts = {k:json.loads((out/f'{k}.json').read_text()) for k in ('quality','time','memory','hook')
             if (out/f'{k}.json').exists()}
    lines = ['# nephron and rtk OSS','']
    seen = set()
    for key, data in parts.items():
        m = data['meta']
        desc = ', '.join(f"{t} {v['version'].split()[-1]} (`{v['sha256'][:12]}`)" for t,v in m['tools'].items())
        host = f"{m['date']} UTC · Linux x64, {m['cores']} logical CPUs · {desc}"
        if host not in seen:
            lines.extend([host, ''])
            seen.add(host)
        lines.extend([f"{key.capitalize()} started at load " + ' / '.join(f'{x:.2f}' for x in m['load']) + '.', ''])
        lines.extend([w+'\n' for w in m['warnings']])
    if len(seen) > 1:
        lines.extend(['**Check the per-file metadata. Sections were produced on different dates, machines, or builds.**',''])
    lines.extend(['rtk is the Apache edition. Full edition measurements cover size and startup only. See README.md for fixture and scoring limits.', ''])
    if 'quality' in parts and parts['quality']['rows']:
        rows = parts['quality']['rows']
        lines.extend(['## At a glance', ''])
        def totals(k):
            return sum(r[k]['bytes'] for r in rows)
        def outcome(k):
            size = totals(k)
            saved = 100*(1-size/totals('raw')) if totals('raw') else 0
            counted = f"{sum(r[k]['counted_tokens'] for r in rows):,}" if 'counted_tokens' in rows[0][k] else '–'
            return [k, f'{size:,}', f'{size // 4:,}', counted, f'{saved:.1f}%', *summary(rows,k),
                    sum(r[k]['code']!=r['raw']['code'] for r in rows),
                    sum(r[k]['visible_bytes']>r['raw']['visible_bytes'] for r in rows)]
        table(lines,['Tool','Total bytes','Bytes / 4','Tokens (o200k)','Saved by volume','Lost, strict count','Needed, lost','Sometimes, gone unsaid','Changed exits',
                     'Longer Claude view'],[outcome(k) for k in ('raw', *TOOLS)])
        lines.extend(['Large outputs dominate byte totals. The output section below gives per-family medians and the full list of trade-offs.', ''])
        whole(lines, rows)
        worse = [r for r in rows if r['nephron']['must'] or r['nephron']['needed'] or r['nephron']['code']!=r['raw']['code']]
        if worse:
            lines.append('### Facts missing from nephron or exit changes')
            table(lines,['Case','nephron lost (strict / needed / unsaid)','rtk lost','nephron cut signaled','Exit raw / nephron / rtk','Original command'],
                  [[r['case'],*(' / '.join(map(str, summary([r], k))) for k in TOOLS), 'yes' if r['nephron']['announced'] else 'no',
                    ' / '.join(str(r[k]['code']) for k in ('raw',*TOOLS)), chr(96)+r['cmd']+chr(96)] for r in worse])
    if 'time' in parts:
        performance(lines, parts['time'], False)
    if 'memory' in parts:
        performance(lines, parts['memory'], True)
    if 'hook' in parts:
        hooks(lines,parts['hook'])
    if 'quality' in parts:
        quality(lines,parts['quality'])
    (out/'RESULTS.md').write_text('\n'.join(lines)+'\n')
