"""Check chapter examples, package contracts and exact report totals."""
import csv
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import random
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from array_report.errors import DataContractError
from array_report.reporting import (
    MAX_INT64, format_report, run_report, summarize_orders,
)
from array_report.validation import FIELDS

ROOT = Path(__file__).resolve().parents[1]
CAT = json.loads((ROOT / 'examples/catalog.json').read_text())
DATA = ROOT / 'data/orders.csv'
EXPECTED = {
    'overall': (12, 5020000, 1430000, 3590000),
    'groups': {'Books': (4, 1040000, 350000, 690000),
               'Digital': (4, 3500000, 1050000, 2450000),
               'Stationery': (4, 480000, 30000, 450000)},
}


def row(number=1, quantity=2, price=3, returns=1, category='Books'):
    return dict(zip(FIELDS, (f'O{number:03}', '2026-10-01', category,
                             quantity, price, returns)))


class Examples(unittest.TestCase):
    pass


def check_example(item):
    def test(self):
        path = ROOT / item['file']
        out, err = StringIO(), StringIO()
        code = compile(path.read_text(), str(path), 'exec')
        kind = None
        with redirect_stdout(out), redirect_stderr(err):
            try:
                exec(code, {'__name__': '__main__'})
            except Exception as exc:
                kind = type(exc).__name__
        self.assertEqual(kind, item['exception'])
        self.assertEqual(out.getvalue(), item['stdout'])
        self.assertEqual(err.getvalue(), '')
        if 'correct_stdout' in item:
            self.assertNotEqual(out.getvalue(), item['correct_stdout'])
    return test


for records in CAT.values():
    for entry in records:
        setattr(Examples, 'test_' + entry['id'], check_example(entry))


class Project(unittest.TestCase):
    def test_known_reference(self):
        self.assertEqual(run_report(DATA), EXPECTED)

    def test_independent_reference(self):
        rng = random.Random(12)
        for n in (0, 1, 2, 9, 30, 101):
            with self.subTest(n=n):
                rows = []
                expected = [0, 0, 0, 0]
                groups = {}
                for i in range(n):
                    quantity = rng.randint(1, 20)
                    returns = rng.randint(0, quantity)
                    price = rng.randint(0, 50000)
                    category = rng.choice(('A', 'B', 'C'))
                    rows.append(row(i, quantity, price, returns, category))
                    gross = quantity * price
                    returned = returns * price
                    remaining = (quantity - returns) * price
                    for target in (expected, groups.setdefault(category, [0] * 4)):
                        for j, value in enumerate((1, gross, returned, remaining)):
                            target[j] += value
                actual = summarize_orders(iter(rows))
                self.assertEqual(actual['overall'], tuple(expected))
                self.assertEqual(actual['groups'], {k: tuple(v) for k, v in groups.items()})

    def test_empty(self):
        self.assertEqual(summarize_orders(iter(())), {'overall': (0, 0, 0, 0), 'groups': {}})

    def test_exact_ceiling(self):
        report = summarize_orders([row(quantity=1, price=MAX_INT64, returns=0)])
        self.assertEqual(report['overall'], (1, MAX_INT64, 0, MAX_INT64))

    def test_zero_price(self):
        self.assertEqual(summarize_orders([row(price=0)])['overall'], (1, 0, 0, 0))

    def test_full_return(self):
        self.assertEqual(summarize_orders([row(returns=2)])['overall'], (1, 6, 6, 0))

    def test_too_large_quantity_even_when_price_zero(self):
        with self.assertRaisesRegex(DataContractError, 'int64_line_limit'):
            summarize_orders([row(quantity=MAX_INT64 + 1, price=0)])

    def test_too_large_price(self):
        with self.assertRaisesRegex(DataContractError, 'int64_line_limit'):
            summarize_orders([row(quantity=1, price=MAX_INT64 + 1)])

    def test_product_overflow(self):
        with self.assertRaisesRegex(DataContractError, 'int64_line_limit'):
            summarize_orders([row(price=MAX_INT64)])

    def test_true_sum_overflow(self):
        with self.assertRaisesRegex(DataContractError, 'int64_sum_bound'):
            summarize_orders([row(1, 1, MAX_INT64, 0), row(2, 1, 1, 0)])

    def test_conservative_rejection(self):
        with self.assertRaisesRegex(DataContractError, 'int64_sum_bound'):
            summarize_orders([row(1, 1, MAX_INT64, 0), row(2, 1, 0, 0)])

    def test_duplicate_id(self):
        with self.assertRaisesRegex(DataContractError, 'duplicate_order_id'):
            summarize_orders([row(), row()])

    def test_invalid_values(self):
        for name, value in [('quantity', 0), ('quantity', True),
                            ('unit_price_toman', -1), ('returned_quantity', 3),
                            ('order_date', '2026-02-30'), ('category', ' ')]:
            sample = row()
            sample[name] = value
            with self.subTest(field=name, value=value):
                with self.assertRaises(DataContractError):
                    summarize_orders([sample])

    def test_same_results_on_reorder(self):
        rows = [row(1, category='C'), row(2, price=4, category='A')]
        self.assertEqual(summarize_orders(rows), summarize_orders(reversed(rows)))

    def test_csv_parseable_with_unusual_category(self):
        report = summarize_orders([row(category='A,\u00e9')])
        text = format_report(report)
        self.assertTrue(text.isascii())
        records = list(csv.reader(text.splitlines()[1:]))
        self.assertEqual(records[-1], ["category='A,\\xe9'", '1', '6', '3', '3'])

    def test_header_only_csv(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'empty.csv'
            path.write_text(','.join(FIELDS) + '\n')
            self.assertEqual(run_report(path)['overall'], (0, 0, 0, 0))

    def test_cli_success(self):
        result = subprocess.run([sys.executable, '-m', 'array_report'],
                                cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, (ROOT / 'outputs/report.txt').read_text())
        self.assertEqual(result.stderr, '')

    def test_cli_invalid_csv_outputs_no_report(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.csv'
            path.write_text(','.join(FIELDS) + '\nO001,2026-10-01,A,2.9,7,0\n')
            result = subprocess.run([sys.executable, '-m', 'array_report', str(path)],
                                    cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertEqual(result.stdout, '')
        self.assertIn('invalid_integer', result.stderr)
        self.assertNotIn('2.9', result.stderr)

    def test_cli_missing_path(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / 'missing.csv'
            result = subprocess.run([sys.executable, '-m', 'array_report', str(path)],
                                    cwd=ROOT, capture_output=True, text=True, timeout=30)
        self.assertEqual((result.returncode, result.stdout), (2, ''))
        self.assertIn('Input file unavailable.', result.stderr)

    def test_educational_ascii_and_excerpt_syntax(self):
        for path in ROOT.rglob('*.py'):
            self.assertTrue(path.read_text().isascii(), path)
        prose = (ROOT / 'chapter-12-full-fa.md').read_text()
        self.assertEqual(prose, (ROOT / 'chapter-12-full-fa.txt').read_text())
        fences = re.findall(r'^```(\w+)\n(.*?)^```$', prose, re.M | re.S)
        self.assertEqual(len(fences), 101)
        for language, block in fences:
            self.assertTrue(block.isascii())
            if language == 'python':
                compile(block, '<chapter>', 'exec')


if __name__ == '__main__':
    unittest.main()
