for name, y in [('A', [55, 60, 44, 42, 40]), ('B', [57, 30])]:
    count = sum(v >= 50 for v in y)
    print(f'{name}: {count} / {len(y)} = {count / len(y):.0%}')
