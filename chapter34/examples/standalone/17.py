from effect_lab.core import load_pairs, paired_summary
r = paired_summary(load_pairs('data/paired-scenarios.csv')['wide_uncertain'])
print(r['effect'] > 1, r['reject_zero'], r['practical_status'])
