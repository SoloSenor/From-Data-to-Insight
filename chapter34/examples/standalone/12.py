from effect_lab.core import paired_summary
r = paired_summary([1, 2, 3, 4, 5])
print(f"{r['effect']:.2f} [{r['ci_low']:.2f}, {r['ci_high']:.2f}]")
