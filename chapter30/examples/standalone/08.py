import random
from sampling_audit.core import sample
x = sample(list(range(10)), 6, random.Random(30))
print(len(x), len(set(x)))
