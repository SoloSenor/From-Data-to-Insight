from bootstrap_lab.core import resample, percentile
lo, hi = percentile(resample([5,7,8,9,11,16], statistic='median'))
print(f'[{lo:.3f}, {hi:.3f}]')
