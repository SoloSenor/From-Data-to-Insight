from math import isclose
from probability_lab.core import bayes
print(isclose(bayes(0.02, 0.9, 0.1), 18/116))
