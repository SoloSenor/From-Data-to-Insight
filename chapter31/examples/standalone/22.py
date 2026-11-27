from estimation_lab.core import t_interval
lo, hi = t_interval([8, 10, 12, 14, 11])
print(f'[{lo:.3f}, {hi:.3f}]')
