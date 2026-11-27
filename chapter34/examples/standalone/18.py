from effect_lab.core import load_pairs, paired_summary
d = load_pairs('data/paired-scenarios.csv')['useful_gain']
print([paired_summary(d, margin=m)['practical_status'] for m in (1, 2)])
