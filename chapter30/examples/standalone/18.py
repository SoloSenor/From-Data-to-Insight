from math import isclose
a, b, c = 24/120, 16/100, 12/96
print(f'{100*(c-b):+.1f}', f'{100*(c-a):+.1f}', isclose((c-b)+(b-a), c-a))
