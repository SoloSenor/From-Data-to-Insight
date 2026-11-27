from statistics import median
x = [6, 7, 8, 9, 19]
c = median(x)
mad = median(abs(v - c) for v in x)
print(f'{0.67449 * (x[-1] - c) / mad:.2f}' if mad else 'undefined')
