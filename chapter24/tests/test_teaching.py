from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]


class TeachingTests(TestCase):
    def test_e02_prints_shift_label(self):
        path = ROOT / 'examples/solutions/e02.py'
        out = StringIO()
        with redirect_stdout(out):
            exec(compile(path.read_text(encoding='ascii'), str(path), 'exec'),
                 {'__name__': '__main__'})
        self.assertEqual(out.getvalue(), '011 night 275 N\n')


def run_item(item):
    def test(self):
        path = ROOT / item['file']
        code = path.read_text(encoding='ascii')
        out, err = StringIO(), StringIO()
        kind = None
        with redirect_stdout(out), redirect_stderr(err):
            try:
                exec(compile(code, str(path), 'exec'), {'__name__': '__main__'})
            except Exception as exc:
                kind = type(exc).__name__
        self.assertEqual(kind, item['exception'])
        self.assertEqual(out.getvalue(), item['stdout'])
        self.assertEqual(err.getvalue(), '')
        self.assertTrue(out.getvalue().isascii())
        if 'correct_stdout' in item:
            self.assertNotEqual(out.getvalue(), item['correct_stdout'])
    return test


catalog = json.loads((ROOT / 'examples/catalog.json').read_text(encoding='ascii'))
for category, items in catalog.items():
    for item in items:
        setattr(TeachingTests, 'test_' + category + '_' + item['id'], run_item(item))
