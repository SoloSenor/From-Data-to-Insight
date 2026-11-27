import numpy as np
from report_lab.core import GROUPS, PERIODS, load, study, wilson
cells = load('data/inspection.csv')
r = study(cells)
n = np.array([[cells[p, g][0] for g in GROUPS] for p in PERIODS])
x = np.array([[cells[p, g][1] for g in GROUPS] for p in PERIODS])
rates = x/n
w = np.array(r['baseline_weights'])

print(f"Crude: {r['crude_change_pp']:+.1f} pp")
print(f"Fixed mix: {r['fixed_mix_change_pp']:+.1f} pp")
