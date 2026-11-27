"""Check teaching files and independently verify the sampling report."""
from contextlib import redirect_stdout
from io import StringIO
import csv
import json
import random
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from sampling_audit.core import Unit, load, partition, rate, run, sample, weighted

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/population.csv'
CATALOG = json.loads((ROOT / 'examples/catalog.json').read_text())


def execute(code):
    out = StringIO()
    kind = None
    try:
        with redirect_stdout(out):
            exec(compile(code, '<teaching>', 'exec'), {'__name__': '__main__'})
    except Exception as exc:
        kind = type(exc).__name__
    return out.getvalue(), kind


def teaching_case(row):
    def check(self):
        code = (ROOT / row['file']).read_text()
        self.assertTrue(code.isascii())
        self.assertTrue(row['stdout'].isascii())
        self.assertEqual(execute(code), (row['stdout'], row['exception']))
        if 'corrected_source' in row:
            self.assertTrue(row['corrected_source'].isascii())
            self.assertEqual(execute(row['corrected_source']), (row['correct_stdout'], None))
    return check


class Teaching(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old_cwd = Path.cwd()
        os.chdir(ROOT)
        cls.addClassCleanup(os.chdir, cls.old_cwd)


for group, rows in CATALOG.items():
    for row in rows:
        setattr(Teaching, f"test_{group}_{row['id']}", teaching_case(row))


class Project(unittest.TestCase):
    def result(self):
        return json.loads((ROOT/'outputs/report.json').read_text())

    def test_benchmark_counts(self):
        rows = load(DATA)
        for subset, expected in ((rows, (120, 24)), ([r for r in rows if r.covered], (100, 16)),
                                 ([r for r in rows if r.responded], (96, 12))):
            self.assertEqual((len(subset), sum(r.event for r in subset)), expected)
        self.assertEqual(len({r.unit_id for r in rows}), len(rows))

    def test_gaps_and_denominators(self):
        report = self.result()
        for k, value in zip(report['stages'], (24/120, 16/100, 12/96)):
            self.assertEqual(report['stages'][k]['rate'], value)
        g = report['gaps']
        for key, expected in zip(g, (-.04, -.035, -.075)):
            self.assertAlmostEqual(g[key], expected)
        self.assertAlmostEqual(g['frame_minus_target']+g['respondents_minus_frame'], g['respondents_minus_target'])

    def test_by_stratum(self):
        s = self.result()['by_stratum']
        self.assertEqual([s[k]['day']['n'] for k in s], [80]*3)
        self.assertEqual([s[k]['night']['n'] for k in s], [40, 20, 16])
        self.assertEqual([s[k]['night']['rate'] for k in s], [.4, .4, .25])

    def test_sample_without_replacement(self):
        rows = list(range(20))
        x = sample(rows, 15, random.Random(30))
        self.assertEqual(len(x), len(set(x)))
        self.assertTrue(set(x) <= set(rows))
        self.assertEqual(x, sample(rows, 15, random.Random(30)))

    def test_sample_rejects_bad_sizes(self):
        for n in (True, 1.0, 4, 0, -1):
            with self.subTest(n=n), self.assertRaises(ValueError):
                sample([0, 1, 2], n, random.Random(30))

    def test_weighting_manual(self):
        rows = [Unit('1', 'day', 'A', 0, 1, 1), Unit('2', 'night', 'B', 1, 1, 1)]
        self.assertEqual(rate(rows), .5)
        self.assertEqual(weighted(rows, {'day': 80, 'night': 20}), .2)

    def test_weighting_invalid(self):
        rows = load(DATA)[:4]
        for counts in ({}, {'day': 80, 'night': 20}, {'day': 3}, {'day': True}):
            with self.subTest(counts=counts), self.assertRaises(ValueError):
                weighted(rows, counts)

    def test_csv_validation(self):
        header, row, *_ = DATA.read_text().splitlines()
        bad = ('', header, 'bad\n'+row, f'{header}\n{row}\n{row}',
               f'{header}\nU1,day,C1,1,0,1', f'{header}\nU1,day,C1,2,1,1',
               f'{header}\nU1,day,C1,0,1,1\nU2,night,C1,0,1,1', f'{header}\n{row},extra')
        with TemporaryDirectory() as directory:
            source = Path(directory)/'bad.csv'
            for text in bad:
                with self.subTest(text=text), self.assertRaises(ValueError):
                    source.write_text(text+'\n')
                    load(source)

    def test_cluster_draw_contains_full_groups(self):
        report = self.result()['draws']
        clusters = report['selected_clusters']
        frame = partition([r for r in load(DATA) if r.covered], lambda r: r.cluster)
        self.assertEqual(len(set(clusters)), 3)
        x = [r for k in clusters for r in frame[k]]
        self.assertEqual((report['cluster']['n'], report['cluster']['events']), (len(x), sum(r.event for r in x)))

    def test_draws_reference(self):
        report = self.result()['draws']
        self.assertEqual((report['srs']['n'], report['srs']['events']), (12, 1))
        self.assertEqual((report['stratified']['n'], report['stratified']['events']), (12, 3))
        self.assertEqual(report['stratified_frame_weighted'], .1)

    def test_output_csv_matches_json(self):
        with (ROOT/'outputs/stage-comparison.csv').open(newline='') as f:
            values = list(csv.DictReader(f))
        for row, (k, v) in zip(values, self.result()['stages'].items(), strict=True):
            self.assertEqual((row['stage'], int(row['units']), int(row['events']), float(row['rate'])),
                             (k, v['n'], v['events'], v['rate']))

    def test_reproduce_with_reordered_rows(self):
        with TemporaryDirectory() as directory:
            p = Path(directory)
            header, *rows = DATA.read_text().splitlines()
            (p/'reordered.csv').write_text('\n'.join([header, *reversed(rows)])+'\n')
            run(p/'reordered.csv', p/'out')
            for name in ('report.json', 'stage-comparison.csv', 'preview.png'):
                self.assertEqual((p/'out'/name).read_bytes(), (ROOT/'outputs'/name).read_bytes())


