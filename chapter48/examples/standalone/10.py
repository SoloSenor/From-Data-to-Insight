import numpy as np
from report_lab.core import GROUPS, PERIODS, load, study, wilson
cells = load('data/inspection.csv')
r = study(cells)
n = np.array([[cells[p, g][0] for g in GROUPS] for p in PERIODS])
x = np.array([[cells[p, g][1] for g in GROUPS] for p in PERIODS])
rates = x/n
w = np.array(r['baseline_weights'])

a, b = r["crude_rates"]
print(round(100*(b/a-1), 1))
