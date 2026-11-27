from bootstrap_lab.core import resample, percentile
for seed in (32, 42):
    lo, hi = percentile(resample([5,7,8,9,11,16], 400, seed))
    print(f'{seed}: [{lo:.3f}, {hi:.3f}]')
