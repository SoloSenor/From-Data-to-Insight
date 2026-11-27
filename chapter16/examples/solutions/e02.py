from collections import Counter

points = [(1, 8), (1, 8), (2, 4)]
print(len(points), len(set(points)), Counter(points)[(1, 8)])
