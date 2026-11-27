from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from mix_audit.core import build
with TemporaryDirectory() as folder:
    r = build('data', Path(folder) / 'report')
    h = sha256(Path('data/pellets.csv').read_bytes()).hexdigest()
    print(h == r['input_sha256'])
