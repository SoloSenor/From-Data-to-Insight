from hashlib import sha256
from pathlib import Path

source = Path('data/batches.csv')
original = source.read_bytes()
changed = original + b'\n'
print('digests differ:', sha256(original).digest() != sha256(changed).digest())
print('raw unchanged:', source.read_bytes() == original)
