from random import Random
r = Random(36)
print(''.join('A' if r.random() < .5 else 'B' for _ in range(10)))
