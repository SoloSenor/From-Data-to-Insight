import hashlib, json, math, shutil, sys
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
from release_lab.core import ARTIFACTS, OUTPUTS, fingerprint, freeze, read_manifest
from release_lab.core import snapshot, verify, verify_outputs
root = Path.cwd()
report = json.loads((root / OUTPUTS[0]).read_text(encoding='ascii'))

print(fingerprint(OUTPUTS[0])["bytes"] ==
      read_manifest(root)[OUTPUTS[0]]["bytes"])
