from effect_lab.core import load_pairs, paired_summary
for k,d in load_pairs('data/paired-scenarios.csv').items():
    r = paired_summary(d)
    a,b,p = r['ci_low'], r['ci_high'], r['p']
    print(f"{k}: {r['effect']:.2f} [{a:.2f}, {b:.2f}], p={p:.3g}")
