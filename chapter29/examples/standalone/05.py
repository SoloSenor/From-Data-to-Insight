from itertools import product
x = list(product([0, 1], repeat=3))
a = sum(r[0] for r in x) / len(x)
b = sum(r[1] for r in x) / len(x)
joint = sum(r[0] and r[1] for r in x) / len(x)
print(joint, a*b, joint == a*b)
