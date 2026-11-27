from math import log10

amount = [1, 10, 100]
for a, b in zip(amount, amount[1:]):
    print('absolute:', b - a, 'log gap:', log10(b) - log10(a))
