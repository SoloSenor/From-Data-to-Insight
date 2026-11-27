observed = [7.0, 9.0]
lo, hi = 5, 11
unseen = 2
n = len(observed) + unseen
print((sum(observed) + unseen * lo) / n, (sum(observed) + unseen * hi) / n)
