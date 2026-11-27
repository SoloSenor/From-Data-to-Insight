from fractions import Fraction
from estimation_lab.core import exact_toy
x = exact_toy()
print(Fraction(sum(v >= 5 for v in x), len(x)))
