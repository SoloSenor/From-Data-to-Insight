from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from eda_audit.core import build
with TemporaryDirectory() as folder:
    out = Path(folder) / 'eda-run'
    result = build('data', out)
    original = Path('data/pellets.csv').read_bytes()
    print(sha256(original).hexdigest() == result['input_sha256'])
