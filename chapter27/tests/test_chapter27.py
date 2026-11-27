"""Check report semantics and the public artifacts on synthetic inputs."""
from html.parser import HTMLParser
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from eda_report.analysis import read_monthly
from eda_report.core import build, fmt_delta, report_status, scenario_figure, scenario_rows, timeline_figure

ROOT = Path(__file__).resolve().parents[1]


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, name, attrs):
        self.tags.append((name, dict(attrs)))


class ReportTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame = read_monthly(ROOT / 'data/monthly.csv')
        cls.rows = scenario_rows(cls.frame)
        cls.timeline = timeline_figure(cls.frame)
        cls.bars = scenario_figure(cls.rows)
        cls.path = ROOT / 'outputs'
        cls.summary = json.loads((cls.path / 'report-summary.json').read_text(encoding='ascii'))
        cls.html = (cls.path / 'report.html').read_text(encoding='utf-8')
        cls.tags = Tags()
        cls.tags.feed(cls.html)

    def test_coverage(self):
        self.assertEqual([self.summary[k] for k in ('expected_months', 'recorded_months',
                                                   'measured_months')], [24, 23, 22])

    def test_missing_categories(self):
        self.assertEqual(self.summary['absent_months'], ['2024-02'])
        self.assertEqual(self.summary['blank_months'], ['2024-04'])
        self.assertIn('Absent records: 2024-02. Recorded but blank: 2024-04.', self.html)

    def test_scenario_values(self):
        self.assertEqual([r['delta_n'] for r in self.rows], [27.5, -3.0, -5.0, 27.0, -4.0])
        self.assertEqual(self.summary['scenarios'], self.rows)

    def test_scenario_counts(self):
        self.assertEqual([(r['used_2023'], r['used_2024']) for r in self.rows],
                         [(6, 4), (6, 4), (6, 3), (4, 4), (3, 3)])

    def test_year_comparability(self):
        self.assertTrue(all(row['same_single_method'] for row in self.rows))
        self.assertFalse(self.summary['full_year_same_method'])

    def test_method_trace_breaks(self):
        a, b, mean, flag = self.timeline.data
        for m in ('2024-02-01', '2024-04-01', '2024-07-01'):
            self.assertIsNone(a.y[list(a.x).index(m)])
        self.assertIsNone(b.y[list(b.x).index('2024-06-01')])
        self.assertFalse(a.connectgaps)
        self.assertFalse(b.connectgaps)
        self.assertFalse(mean.connectgaps)
        self.assertEqual(len(flag.y), 1)
        self.assertEqual(self.timeline.layout.shapes[0].x0, '2024-07-01')

    def test_bar_baseline_and_counts(self):
        self.assertEqual(self.bars.layout.shapes[0].y0, 0)
        self.assertEqual(tuple(self.bars.data[0].customdata[-1]), (3, 3, 'A', 'A'))

    def test_status_branches(self):
        self.assertEqual(report_status(self.rows), 'sensitive')
        self.assertEqual(report_status([]), 'insufficient_data')
        self.assertEqual(report_status([{'direction': 'flat'}]), 'stable_within_scope')
        self.assertEqual(report_status([{'direction': 'unavailable'}]), 'insufficient_data')
        self.assertEqual(fmt_delta(None), 'NA')
        self.assertEqual(fmt_delta(0), '+0.0')

    def test_html_assets(self):
        self.assertEqual([a['id'] for t, a in self.tags.tags if t == 'div' and 'id' in a],
                         ['monthly-chart', 'scenario-chart'])
        self.assertFalse(any(t == 'script' and 'src' in a for t, a in self.tags.tags))
        self.assertEqual(self.html.count('plotly.js v'), 1)

    def test_html_readable_content(self):
        self.assertEqual(sum(t == 'tr' for t, _ in self.tags.tags), 6)
        for heading in ('Observation', 'Interpretation', 'Hypothesis to investigate', 'Next check'):
            self.assertIn(f'<h2>{heading}</h2>', self.html)
        self.assertIn('Not for industrial assessment, causal claims, or product release.', self.html)

    def test_rebuild(self):
        with TemporaryDirectory() as d:
            self.assertEqual(build(ROOT / 'data', d), self.summary)
            for file in self.path.iterdir():
                self.assertEqual(file.read_bytes(), (Path(d) / file.name).read_bytes(), file.name)

    def test_invalid_input_does_not_publish(self):
        with TemporaryDirectory() as d:
            base = Path(d)
            (base / 'monthly.csv').write_text('month,method,strength_n\n2024-07,A,301\n', encoding='ascii')
            with self.assertRaisesRegex(ValueError, 'Unexpected method'):
                build(base, base / 'out')
            self.assertFalse((base / 'out').exists())
