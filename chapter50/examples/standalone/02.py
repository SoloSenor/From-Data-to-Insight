from report_lab.core import load
cells = load('data/inspection.csv')
for p in ('before', 'after'):
    na, xa = cells[p, 'A']
    nb, xb = cells[p, 'B']
    rate = 0.2 * (xa / na) + 0.8 * (xb / nb)
    print(f'{p}: {rate:.1%}')
