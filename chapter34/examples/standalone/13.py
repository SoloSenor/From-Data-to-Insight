from effect_lab.core import paired_summary
for a in (.10, .05):
    r = paired_summary([1, 2, 3, 4, 5], alpha=a)
    print(f"{r['ci_high']-r['ci_low']:.3f}")
