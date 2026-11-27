from effect_lab.core import paired_summary
r = paired_summary([0, 1, 2, 3, 4])
print(f"t={r['t']:.3f}, df={r['df']}")
