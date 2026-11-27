from collections import Counter

counts = Counter(['A', 'A', 'A', 'B', 'B', 'C'])
duplicates = [n for n in counts.values() if n > 1]
print('duplicate keys:', len(duplicates))
print('affected rows:', sum(duplicates))
print('excess rows:', sum(n - 1 for n in duplicates))
