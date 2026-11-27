from hashlib import sha256

a, b = b'batch,passed\nB001,9\n', b'batch,passed\nB001,8\n'
print('same bytes:', a == b)
print('same hash:', sha256(a).digest() == sha256(b).digest())
