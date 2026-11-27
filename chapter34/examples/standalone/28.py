from effect_lab.core import load_pairs, paired_summary
rs = [paired_summary(d) for d in load_pairs('data/paired-scenarios.csv').values()]
print(all(r['reject_zero'] == (not r['ci_low'] <= 0 <= r['ci_high']) for r in rs))
