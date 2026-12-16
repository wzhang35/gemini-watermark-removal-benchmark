"""Offline regression checks for the rubric and saved judgments."""
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import score


class ScoreTests(unittest.TestCase):
    def test_offline_check_in_ascii_locale(self):
        env = dict(os.environ, LC_ALL='C', PYTHONUTF8='0', PYTHONCOERCECLOCALE='0')
        subprocess.run([sys.executable, '-B', 'score.py'], cwd=score.ROOT, env=env,
                       stdout=subprocess.DEVNULL, check=True)

    def test_rubric(self):
        for pair, expected in [('N', 100), ('T', 50), ('F', 50), ('NS', 50),
                               ('NP', 50), ('TP', 25), ('FS', 25), ('NSP', 0)]:
            self.assertEqual(score.points('Y', pair), 0)
            self.assertEqual(score.points('N', pair), expected)
        self.assertEqual(score.assessed('', {})[3], [0] * 3)
        self.assertEqual(score.assessed('k', {'k': ('date', [(1, 'N', 2, 'N')] * 3, True)})[3], [0] * 3)

    def test_anonymous_order(self):
        pairs = {'first': ('s', 'a', True), 'second': ('s', 'b', True)}
        for stage in score.STAGES:
            tasks = score.queue(pairs, 'a', stage)
            self.assertCountEqual(tasks, [('pair', 'first'), ('pair', 'second'), ('control', 's')])
            self.assertEqual(tasks, score.queue(dict(reversed(list(pairs.items()))), 'a', stage))

    def test_v1_screening(self):
        # The published log covers the screened prefix, not the unexamined pool.
        directory = next(base for base in (score.ROOT / 'datasets', score.ROOT / 'archive/datasets')
                         if (base / 'v1.csv').is_file())
        log = json.loads((directory / 'sampling.json').read_text(encoding='utf-8'))
        screened = log['screening']
        self.assertEqual([c['rank'] for c in screened], list(range(1, 101)))
        self.assertEqual(Counter(c['eligibility'] for c in screened), log['counts'])
        order = [sha256(f"{log['seed']}:{c['sourcePath']}".encode()).hexdigest() for c in screened]
        self.assertEqual(order, sorted(set(order)))
        retained = [(f"p{c['rank']:03d}", c['source'], c['sha256']) for c in screened
                    if c['eligibility'] == 'visible_bottom_right_gemini']
        inputs = score.rows(directory / 'v1.csv')
        self.assertEqual(retained, [(c['case_id'], c['source_image'], c['input_sha256']) for c in inputs])
        self.assertTrue(all(c['source_revision'] == log['revision'] for c in inputs))

    def test_historical_coverage_and_reuse(self):
        runs, wanted = score.load_runs()
        _, meta, methods = runs['2026-11-19-v1']
        self.assertEqual(meta['dataset'], 'v1')
        self.assertEqual(set(methods), {'GemClean', 'geminiwatermark.io', 'geminiwatermarkremover.io', 'gradually.ai'})
        self.assertEqual({len(data) for data in methods.values()}, {40})
        self.assertEqual(len({frozenset(r['input_sha256'] for r in data) for data in methods.values()}), 1)
        self.assertEqual(sum(not r['key'] for group in methods.values() for r in group), 12)
        cache, _ = score.observations(wanted)
        self.assertEqual(wanted.keys(), cache.keys())
        self.assertTrue(all(len(items) == 3 for _, items, _ in cache.values()))
        self.assertTrue(all(r['key'] in cache or r['response'] == 'explicit_no_detection'
                            for _, _, methods in runs.values() for data in methods.values() for r in data))
        folder = next((score.ROOT / 'judgments').glob('*/batch.json')).parent
        with self.assertRaises(ValueError):
            score.read_batch(folder, wanted, cache.copy(), {})

    def test_method_coverage_and_time(self):
        runs, _ = score.load_runs()
        _, meta, groups = runs['2026-11-19-v1']
        m = meta['methods'][0]
        data = groups[m['method']]
        cases = {r['case_id']: r for r in data}
        with self.assertRaisesRegex(ValueError, 'one response'):
            score.validate_method(m, [data[0], *data[:-1]], cases)
        with self.assertRaisesRegex(ValueError, 'Timestamp mismatch'):
            score.validate_method(dict(m, started_at='2026-11-19T10:00:00+08:00',
                                       finished_at='2026-11-19T09:00:00+08:00'), data, cases)

    def test_leaderboard_links(self):
        runs, _ = score.load_runs()
        for folder, meta, _ in runs.values():
            base = folder.parent.parent
            page = (base / 'README.md').read_text(encoding='utf-8')
            board = page.split(score.BEGIN)[1].split(score.END)[0]
            for method in meta['methods']:
                label = method['method']
                if base == score.ROOT and method.get('url'):
                    self.assertIn(f"| [{label}]({method['url']}) |", board)
                else:
                    self.assertIn(f"| {label} |", board)

    def test_dataset_links(self):
        runs, _ = score.load_runs()
        for folder, meta, _ in runs.values():
            page = folder.parent.parent / 'README.md'
            link = f"[Dataset {meta['dataset']}]("
            target = page.read_text(encoding='utf-8').split(link, 1)[1].split(')', 1)[0]
            self.assertEqual(score.sha(page.parent / target), meta['dataset_sha256'])

    def test_input_comparison(self):
        from io import StringIO
        old = [{'input_sha256': 'x', 'key': ''}]
        new = [dict(input_sha256='y', key='out'), *old]
        cache = {'out': ('batch', [(1, 'N', 2, 'N')] * 3, False)}
        with patch('sys.stdout', new_callable=StringIO) as printed:
            score.compare_inputs({'tool': old}, {'tool': new}, cache)
        self.assertIn('0.00 (n=1) | 100.00 (n=1) | 50.00 (n=2)', printed.getvalue())

    def test_drift_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(score.ROOT / 'judgments', root / 'judgments')
            _, wanted = score.load_runs()
            with patch.object(score, 'ROOT', root):
                (root / 'judge.json').write_text('{}', encoding='utf-8')
                with self.assertRaisesRegex(ValueError, 'Changed judge'):
                    score.observations(wanted)

    def test_controls_checked_by_prompt_and_pass(self):
        good = [('solo-a', 'Y')] * 8 + [('paired-a', 'F')] * 7 + [('paired-a', 'N')]
        self.assertFalse(score.missed_controls(good))
        bad = good[:-2] + [('paired-a', 'N')] * 2
        self.assertEqual(score.missed_controls(bad), {'paired-a': 2})

    def test_wrong_view(self):
        import blind
        from types import SimpleNamespace
        from unittest.mock import MagicMock
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw, crop = root / 'source', root / 'view'
            raw.write_bytes(b'original')
            crop.write_bytes(bytes(12) + b'VP8L')
            h = score.sha(raw)
            index = root / 'index.csv'
            index.write_text(score.as_csv([dict(sha256=h, original='source', crop='view', black='')]), encoding='utf-8')
            image = MagicMock(size=(384, 384), mode='RGB', format='WEBP', info={})
            image.tobytes.return_value = b'another case'
            image.__enter__.return_value = image
            with patch.dict('sys.modules', PIL=SimpleNamespace(Image=SimpleNamespace(open=lambda _: image))), \
                    patch.object(blind, 'canonical_views', return_value=['1' * 64]):
                with self.assertRaisesRegex(ValueError, 'Crop does not match'):
                    blind.get_views(index, {'key': (h, h, False)})

    def test_invalid_replies(self):
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            keys = {'k': ('s', 'd', False)}
            for reply in ['1 N', '1 N\n1 N', '1 N\n2 Y', '1 SKIP\n2 N', '1 N\n2 N\n3 N']:
                (folder / 'solo-a.txt').write_text(reply, encoding='utf-8')
                with self.assertRaises(ValueError):
                    list(score.read_pass(folder, keys, 'solo', 'a'))


if __name__ == '__main__':
    unittest.main()
