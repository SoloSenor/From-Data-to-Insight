from estimation_lab.core import t_interval
lo, hi = t_interval([8,10,12,14,11])
print(f'{(hi+lo)/2:.3f}', f'{(hi-lo)/2:.3f}')
