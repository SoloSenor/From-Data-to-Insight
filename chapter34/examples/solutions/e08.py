from effect_lab.core import load_pairs, paired_summary
r = paired_summary(load_pairs('data/paired-scenarios.csv')['wide_uncertain'])
print([r['ci_low'] <= x <= r['ci_high'] for x in (0, 1)])
