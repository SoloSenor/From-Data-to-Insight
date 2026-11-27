from effect_lab.core import paired_summary
r = paired_summary(range(5))
print(r['ci_low'] <= 0 <= r['ci_high'], r['reject_zero'])
