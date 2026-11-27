from fractions import Fraction
base = Fraction(-13, 10)
step = 100 * Fraction(4, 5) / 600
first = next(k for k in range(466) if base + k * step > 0)
print(f'first positive change at {first} extra rechecks')
print(f'stress change: {float(base + 16 * step):+.2f} pp')
