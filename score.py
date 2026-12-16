"""Verify saved observations and reproduce per-image scores and comparison tables."""
import argparse
import csv
from collections import Counter
from datetime import date, datetime, timedelta
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import re
from statistics import mean

ROOT = Path(__file__).resolve().parent
PASSES = ('a', 'b', 'c')
STAGES = ('solo', 'paired')
FILES = ['pairs.csv'] + [f'{stage}-{p}.txt' for stage in STAGES for p in PASSES]
BEGIN, END = '<!-- scores -->', '<!-- /scores -->'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def digest(values):
    return sha256(json.dumps(values, separators=(',', ':')).encode()).hexdigest()


def valid(value):
    return re.fullmatch('[0-9a-f]{64}', value or '')


def rows(path):
    with path.open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream)
        records = list(reader)
        check(records and all(None not in r and None not in r.values() for r in records)
              and len(set(reader.fieldnames)) == len(reader.fieldnames), f'Invalid CSV: {path}')
        return records


def as_csv(records):
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(records[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    return buf.getvalue()


def load_runs():
    spec = json.loads((ROOT / 'judge.json').read_text(encoding='utf-8'))
    check(spec['id'] == 'crop-3' and spec['passes'] == list(PASSES), 'Unsupported judge')
    runs, wanted, datasets = {}, {}, {}
    for base in [ROOT, ROOT / 'archive']:
        for path in (base / 'datasets').glob('*.csv'):
            data = rows(path)
            cases = {c['case_id']: c for c in data}
            check(path.stem not in datasets and len(cases) == len(data) and '' not in cases
                  and len({c['input_sha256'] for c in data}) == len(cases), f'Duplicate cases or dataset: {path}')
            for c in data:
                check(valid(c['input_sha256']) and c['star_location'] == 'bottom_right'
                      and c['background'] in ('opaque', 'transparent'), f'Invalid input: {c["case_id"]}')
            datasets[path.stem] = (sha(path), cases)
    for base in [ROOT, ROOT / 'archive']:
        for folder in sorted((base / 'runs').glob('*')):
            check(not folder.is_symlink(), f'Unexpected symlink: {folder}')
            if not folder.is_dir():
                continue
            meta = json.loads((folder / 'run.json').read_text(encoding='utf-8'))
            version, start = meta['dataset'], meta['tested_on']
            check(folder.name == meta['run_id'] == f'{start}-{version}' and folder.name not in runs,
                  f'Run identity: {folder}')
            pin, cases = datasets[version]
            path = folder / 'results.csv'
            check(sha(path) == meta['results_sha256'] and pin == meta['dataset_sha256'], f'Changed inputs: {folder}')
            methods = meta['methods']
            names = [m['method'] for m in methods]
            check(names and len(set(n.lower() for n in names)) == len(names)
                  and all(re.fullmatch(r'[a-zA-Z0-9.-]+', n) for n in names), f'Invalid method list: {folder}')
            grouped = {name: [] for name in names}
            for r in rows(path):
                check(r['method'] in grouped and r['case_id'] in cases, f'Unexpected response: {folder}')
                grouped[r['method']].append(r)
                case = cases[r['case_id']]
                src, dst = case['input_sha256'], r['output_sha256']
                check((r['response'] == 'output' and valid(dst)) or
                      (r['response'] == 'explicit_no_detection' and dst == ''),
                      f'Incomplete or inconsistent response: {folder.name}/{r["method"]}/{r["case_id"]}')
                r['input_sha256'] = src
                r['key'] = digest([src, dst]) if dst else ''
                if dst:
                    item = (src, dst, case['background'] == 'transparent')
                    check(wanted.setdefault(r['key'], item) == item, 'Inconsistent backgrounds')
            for m in methods:
                validate_method(m, grouped[m['method']], cases)
            check(start == min(m['tested_on'] for m in methods)
                  and meta['last_test_date'] == max(m['last_test_date'] for m in methods),
                  f'Date mismatch: {folder}')
            runs[folder.name] = (folder, meta, grouped)
    check(sum(f.parent.parent == ROOT for f, _, _ in runs.values()) == 1, 'Expected one active run')
    return runs, wanted


def validate_method(method, data, cases):
    name = method['method']
    if 'web' in method['interface'].lower():
        check(method.get('url', '').startswith('https://'), f'Missing URL: {name}')
    check(len(data) == len(cases) and {r['case_id'] for r in data} == cases.keys(),
          f'Expected one response per input for {name}')
    dates = [date.fromisoformat(r['tested_on']).isoformat() for r in data]
    bounds = method['tested_on'], method['last_test_date']
    check((min(dates), max(dates)) == bounds, f'Date mismatch: {name}')
    if 'started_at' in method or 'finished_at' in method:
        times = [datetime.fromisoformat(method[k]) for k in ('started_at', 'finished_at')]
        check(all(t.utcoffset() == timedelta(hours=8) for t in times) and times[0] <= times[1]
              and tuple(t.date().isoformat() for t in times) == bounds, f'Timestamp mismatch: {name}')


def queue(keys, label, stage):
    controls = sorted({v[0] for v in keys.values()}, key=lambda src: digest(['control', src]))[:8]
    tasks = [('pair', k) for k in keys] + [('control', src) for src in controls]
    prefix = ['solo'] if stage == 'solo' else []
    return sorted(tasks, key=lambda task: digest([*prefix, label, *task]))


def points(solo, paired):
    removal = 0 if solo == 'Y' else 1 + int(paired[0] == 'N')
    preservation = 2 - int('S' in paired) - int('P' in paired)
    return 25 * removal * preservation


def read_pass(folder, keys, stage, label):
    path = folder / f'{stage}-{label}.txt'
    lines = path.read_text(encoding='utf-8').splitlines()
    tasks = queue(keys, label, stage)
    check(len(lines) == len(tasks), f'Incomplete pass {path}')
    codes = '[NY]' if stage == 'solo' else '[NTF]S?P?'
    for n, ((role, k), line) in enumerate(zip(tasks, lines), 1):
        parts = line.split(maxsplit=2)
        check(len(parts) >= 2 and parts[0] == str(n) and re.fullmatch(codes, parts[1])
              and (parts[1] == 'N') == (len(parts) == 2), f'Invalid {path} line {n}')
        yield role, k, n, parts[1]


def read_batch(folder, wanted, seen, views_by_hash):
    meta = json.loads((folder / 'batch.json').read_text(encoding='utf-8'))
    check(meta['judge_sha256'] == sha(ROOT / 'judge.json')
          and meta['files'] == {f: sha(folder / f) for f in FILES}, f'Changed judge or evidence: {folder}')
    date.fromisoformat(meta['judged_on'])
    keys, unchanged = {}, set()
    for row in rows(folder / 'pairs.csv'):
        src, dst = row['input_sha256'], row['output_sha256']
        k = digest([src, dst])
        check(k in wanted and k not in seen and k not in keys, f'Unknown or duplicate judgment: {k}')
        keys[k] = wanted[k]
        views = []
        for field, raw in [('before', src), ('after', dst)]:
            hashes = row[field].split()
            check(len(hashes) == 1 + keys[k][2] and all(map(valid, hashes))
                  and views_by_hash.setdefault(raw, hashes) == hashes, f'Inconsistent crop hashes: {k}')
            views.append(hashes)
        if views[0] == views[1]:
            unchanged.add(k)
    controls = read_votes(folder, keys, unchanged, seen)
    check(not missed_controls(controls), f'Check missed watermarks before accepting {folder}')
    return controls


def missed_controls(controls):
    # Allow one miss in a full set of eight, report every miss in the totals.
    groups = Counter(tag for tag, _ in controls)
    misses = Counter(tag for tag, code in controls if code[0] == 'N')
    return {tag: count for tag, count in misses.items() if count * 8 > groups[tag]}


def read_votes(folder, keys, unchanged, seen):
    readings = {k: [] for k in keys}
    controls = []
    for label in PASSES:
        pair = {}
        for stage in STAGES:
            for role, k, n, code in read_pass(folder, keys, stage, label):
                if role == 'control':
                    controls.append((f'{stage}-{label}', code))
                elif stage == 'solo':
                    pair[k] = (n, code)
                else:
                    readings[k].append((*pair[k], n, code))
    for k, items in readings.items():
        seen[k] = (folder.name, items, k in unchanged)
    return controls


def observations(wanted, views_by_hash=None):
    seen, controls = {}, []
    if views_by_hash is None:
        views_by_hash = {}
    for path in sorted((ROOT / 'judgments').glob('*')):
        if path.is_dir():
            controls.extend(read_batch(path, wanted, seen, views_by_hash))
    return seen, controls


def assessed(key, cache):
    if not key:
        return '', [], 'no_detection', [0] * len(PASSES)
    batch, items, same = cache[key]
    values = [0 if same else points(s, p) for _, s, _, p in items]
    return batch, items, 'identical_views' if same else 'judged', values


def render(path, content, write):
    check(not path.is_symlink(), f'Unexpected symlink: {path}')
    if write and (not path.exists() or path.read_bytes() != content.encode()):
        path.write_bytes(content.encode())
    check(path.read_bytes() == content.encode(), f'Stale {path}. Rebuild with --write.')


def date_span(record):
    first, last = record['tested_on'], record['last_test_date']
    return first if first == last else f'{first} – {last}'


def report(runs, cache, write, selected=None):
    boards = {ROOT: [], ROOT / 'archive': []}
    for name, (folder, meta, groups) in sorted(runs.items(), reverse=True):
        if selected and name != selected:
            continue
        results, lines = [], []
        print(name)
        for method in meta['methods']:
            label = method['method']
            matrix = []
            data = groups[label]
            for row in data:
                batch, items, rule, values = assessed(row['key'], cache)
                matrix.append(values)
                refs = {p: f'{i} {s} / {j} {code}' for p, (i, s, j, code) in zip(PASSES, items)}
                results.append(dict(method=label, case_id=row['case_id'], rule=rule,
                                    score=f'{mean(values):.2f}', batch=batch,
                                    **{p: refs.get(p, '') for p in PASSES}))
            averages = list(map(mean, zip(*matrix)))
            score = mean(averages)
            missing = sum(not r['key'] for r in data)
            zeros = sum(not any(values) for values in matrix)
            title = label
            if folder.parent.parent == ROOT and method.get('url'):
                title = f"[{label}]({method['url']})"
            lines.append((-score, f'| {title} | {score:.1f} | {zeros} | {missing} |'))
            print(' ', label, f'{score:.2f}', 'passes', *(f'{m:.2f}' for m in averages),
                  'zero scores', zeros, 'no detection', missing)
        render(folder / 'scores.csv', as_csv(results), write)
        link = f'runs/{name}'
        manifest = next(base / 'datasets' / f"{meta['dataset']}.csv"
                        for base in (ROOT, ROOT / 'archive')
                        if (base / 'datasets' / f"{meta['dataset']}.csv").is_file())
        dataset_link = Path(os.path.relpath(manifest, folder.parent.parent)).as_posix()
        table = []
        if folder.parent.parent != ROOT:
            table.extend([f"### {meta['dataset']} · {date_span(meta)}", ''])
        table.extend(['| Method | Score / 100 ↑ | Zero-score images ↓ | No detection ↓ |',
                      '| --- | ---: | ---: | ---: |', *[line for _, line in sorted(lines)], '',
                      f"[Dataset {meta['dataset']}]({dataset_link}) · "
                      f'[Run details]({link}/run.json) · [Per-image scores]({link}/scores.csv) · '
                      f'[Tool responses]({link}/results.csv)'])
        boards[folder.parent.parent].append('\n'.join(table))
    if selected:
        return
    for base, board in boards.items():
        if not board:
            continue
        page = base / 'README.md'
        body = page.read_text(encoding='utf-8')
        check(body.count(BEGIN) == body.count(END) == 1 and body.index(BEGIN) < body.index(END), str(page))
        table = '\n\n'.join(board)
        render(page, body.split(BEGIN)[0] + BEGIN + '\n\n' + table + '\n\n' + END + body.split(END)[1], write)


def compare_inputs(first, second, cache):
    """Break down method means by exact input hash, without changing either leaderboard."""
    print('Method | earlier | shared earlier | shared later | added later | later')
    def group(items):
        return {r['input_sha256']: mean(assessed(r['key'], cache)[3]) for r in items}

    def summary(values, keys):
        return f'{mean(values[k] for k in keys):.2f} (n={len(keys)})' if keys else '-'

    check(first.keys() & second.keys(), 'No common methods')
    for name in sorted(first.keys() & second.keys()):
        old, new = group(first[name]), group(second[name])
        common = old.keys() & new.keys()
        print(name, summary(old, old), summary(old, common), summary(new, common),
              summary(new, new.keys() - common), summary(new, new), sep=' | ')


def compare_repeat(runs, cache, wanted, name):
    # Diagnostic only. Never replace the recorded score or average in a repeat.
    keys = {k: wanted[k] for k, (batch, _, _) in cache.items() if batch == name}
    check(keys, 'Unknown batch')
    folder = ROOT / 'judgments' / name / 'repeat'
    meta = json.loads((folder / 'repeat.json').read_text(encoding='utf-8'))
    check(meta['parent_sha256'] == sha(folder.parent / 'batch.json')
          and meta['files'] == {f: sha(folder / f) for f in FILES if f.endswith('.txt')},
          'Changed repeat or parent batch')
    repeated = {}
    controls = read_votes(folder, keys, {k for k in keys if cache[k][2]}, repeated)
    if missed_controls(controls):
        print('Repeat control warning, missed marked items:', missed_controls(controls))

    def value(k, source):
        return mean(assessed(k, source)[3])
    same = sum(value(k, cache) == value(k, repeated) for k in keys)
    within, total = 0, 0
    print(f'Repeat: {same}/{len(keys)} identical pair means, '
          f"{sum(c[0] != 'N' for _, c in controls)}/{len(controls)} controls flagged.")
    for run, (_, _, groups) in runs.items():
        for method, data in groups.items():
            used = [r['key'] for r in data]
            if any(used) and all(not k or k in repeated for k in used):
                original, repeat = [mean(value(k, src) for k in used) for src in (cache, repeated)]
                total += 1
                within += abs(repeat - original) <= 3 + 1e-10
                print(run, method, f'{original:.3f} -> {repeat:.3f} ({repeat-original:+.3f})')
    print(f'{within}/{total} method means within 3 points.')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_mutually_exclusive_group()
    modes.add_argument('--run', metavar='ID', help='Check all methods and passes in one run')
    modes.add_argument('--write', action='store_true', help='Rebuild scores.csv files and marked tables')
    modes.add_argument('--repeat', metavar='BATCH', help='Compare the separate stability check for a batch')
    modes.add_argument('--compare', nargs=2, metavar=('EARLIER', 'LATER'), help='Separate shared and added inputs')
    args = cli.parse_args()
    runs, wanted = load_runs()
    cache, controls = observations(wanted)
    if args.run is not None:
        check(args.run in runs, f'Unknown run: {args.run}')
        keys = {r['key'] for data in runs[args.run][2].values() for r in data if r['key']}
        check(keys <= cache.keys(), 'Missing judgments in selected run')
        report(runs, cache, False, args.run)
        return
    check(cache.keys() == wanted.keys(), f'{len(wanted) - len(cache)} missing judgments')
    if args.compare:
        a, b = args.compare
        check(a in runs and b in runs and a < b, 'Supply two known runs in chronological order')
        compare_inputs(runs[a][2], runs[b][2], cache)
        return
    report(runs, cache, args.write)
    data = [row for _, _, groups in runs.values() for group in groups.values() for row in group]
    count = len(data)
    outputs = sum(bool(r['key']) for r in data)
    print(f"{len(runs)} {'run' if len(runs) == 1 else 'runs'}, {count} responses, {outputs} outputs, {len(cache)} unique pairs, "
          f"{outputs-len(cache)} reused. Controls flagged: {sum(c[0] != 'N' for _, c in controls)}/{len(controls)}.")
    if args.repeat:
        compare_repeat(runs, cache, wanted, args.repeat)


if __name__ == '__main__':
    main()
