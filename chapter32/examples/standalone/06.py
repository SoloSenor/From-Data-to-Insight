from collections import Counter
from itertools import product
print(sorted(Counter(sum(p)/2 for p in product([2,6], repeat=2)).items()))
