from math import comb
n, k, p = 10, 2, 0.2
print(f'{comb(n,k)*p**k*(1-p)**(n-k):.6f}')
