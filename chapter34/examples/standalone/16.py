from effect_lab.core import load_pairs, paired_summary
r = paired_summary(load_pairs('data/paired-scenarios.csv')['small_precise'])
print(r['reject_zero'], r['practical_status'])
