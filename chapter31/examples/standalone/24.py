from estimation_lab.core import t_interval
for level in (.90, .95):
    lo, hi = t_interval([8, 10, 12, 14, 11], level)
    print(f'{level:.0%}: {hi-lo:.3f}')
