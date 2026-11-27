from fractions import Fraction
from estimation_lab.core import exact_toy
x = exact_toy()
print(Fraction(x.count(4), len(x)))
