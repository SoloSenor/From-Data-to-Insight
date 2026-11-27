from collections import Counter
from ab_lab.core import load_rows
rows = load_rows('data/outcomes.csv',14)
print(dict(sorted(Counter(r[0] for r in rows).items())))
