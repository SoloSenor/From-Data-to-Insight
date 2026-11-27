from statistics import mean
x = [7, 8, 9, 18]
y = [v for v in x if v <= 10]
print(len(x), f'{mean(x):.2f}')
print(len(y), f'{mean(y):.2f}')
