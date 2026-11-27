import hashlib, json, math, shutil, sys
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from release_lab.core import ARTIFACTS, OUTPUTS, fingerprint, freeze, read_manifest
from release_lab.core import snapshot, verify, verify_outputs
root = Path.cwd()
report = json.loads((root / OUTPUTS[0]).read_text(encoding='ascii'))

p = subprocess.run([sys.executable, "-m", "release_lab", "verify"],
                   capture_output=True, text=True)
print(p.returncode)
