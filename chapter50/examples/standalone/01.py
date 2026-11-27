from report_lab.core import load
cells = load('data/inspection.csv')
for period in ('before', 'after'):
    pairs = [cells[period, g] for g in ('A', 'B')]
    n = sum(pair[0] for pair in pairs)
    x = sum(pair[1] for pair in pairs)
    print(f'{period}: {x}/{n} = {x/n:.1%}')
