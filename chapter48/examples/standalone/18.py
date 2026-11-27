import numpy as np
from report_lab.core import GROUPS, PERIODS, load, study, wilson
cells = load('data/inspection.csv')
r = study(cells)
n = np.array([[cells[p, g][0] for g in GROUPS] for p in PERIODS])
x = np.array([[cells[p, g][1] for g in GROUPS] for p in PERIODS])
rates = x/n
w = np.array(r['baseline_weights'])

for n0, x0 in ((100, 10), (300, 30)):
    lo, hi = wilson(n0, x0)
    print(round(100*(hi-lo), 1))
