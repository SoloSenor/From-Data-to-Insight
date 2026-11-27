pairs = [('A','A'), ('B','B'), ('B','A')]
print(sum(a != seen for a, seen in pairs))
