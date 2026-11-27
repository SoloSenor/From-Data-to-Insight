from bootstrap_lab.core import resample, percentile
x = resample([5,7,8,9,11,16])
for level in (.90, .95):
    lo, hi = percentile(x, level)
    print(f'{level:.0%}: {hi-lo:.3f}')
