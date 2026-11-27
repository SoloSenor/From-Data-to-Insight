from effect_lab.core import load_pairs, paired_summary
r = paired_summary(load_pairs('data/paired-scenarios.csv')['clear_harm'])
print(r['effect'], r['practical_status'])
