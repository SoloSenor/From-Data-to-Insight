import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from release_lab.core import ARTIFACTS, OUTPUTS, freeze, verify, verify_outputs


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in (*ARTIFACTS, 'manifest.json'):
            dest = self.root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(name, dest)

    def test_original_inventory(self):
        self.assertEqual(verify(self.root), [])

    def test_missing_and_modified(self):
        (self.root / OUTPUTS[1]).unlink()
        with (self.root / 'data/inspection.csv').open('ab') as stream:
            stream.write(b'\n')
        self.assertEqual(verify(self.root), ['MISMATCH data/inspection.csv', 'MISSING outputs/preview.png'])

    def test_refreeze_is_blocked(self):
        p = self.root / 'manifest.json'
        before = p.read_bytes()
        with self.assertRaises(FileExistsError):
            freeze(self.root)
        self.assertEqual(p.read_bytes(), before)

    def test_freeze_same_inventory(self):
        p = self.root / 'manifest.json'
        before = p.read_bytes()
        p.unlink()
        freeze(self.root)
        self.assertEqual(p.read_bytes(), before)

    def test_manifest_rejects_bad_keys(self):
        p = self.root / 'manifest.json'
        data = json.loads(p.read_text())
        data['files']['../unlisted.txt'] = data['files'].pop(OUTPUTS[0])
        p.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'inventory'):
            verify(self.root)

    def test_duplicate_manifest_key(self):
        (self.root / 'manifest.json').write_text('{"schema":1,"schema":1}')
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            verify(self.root)

    def test_invalid_fingerprint(self):
        p = self.root / 'manifest.json'
        data = json.loads(p.read_text())
        data['files'][OUTPUTS[0]]['bytes'] = True
        p.write_text(json.dumps(data))
        with self.assertRaisesRegex(ValueError, 'fingerprint'):
            verify(self.root)

    def test_comparison_does_not_change_reference(self):
        out = self.root / 'regenerated'
        out.mkdir()
        for name in OUTPUTS:
            shutil.copy(self.root / name, out)
        self.assertEqual(verify_outputs(self.root, out), [])
        report = out / 'report.json'
        report.write_text(json.dumps(json.loads(report.read_text())))
        self.assertEqual(verify_outputs(self.root, out), ['MISMATCH outputs/report.json'])
        self.assertEqual(verify(self.root), [])

    def test_cli_exit_codes(self):
        args = [sys.executable, '-m', 'release_lab', 'verify', '--root', str(self.root)]
        self.assertEqual(subprocess.run(args, capture_output=True).returncode, 0)
        (self.root / OUTPUTS[1]).unlink()
        p = subprocess.run(args, capture_output=True, text=True)
        self.assertEqual(p.returncode, 1)
        self.assertIn('MISSING outputs/preview.png', p.stderr)
        (self.root / 'manifest.json').write_text('[]')
        self.assertEqual(subprocess.run(args, capture_output=True).returncode, 2)
