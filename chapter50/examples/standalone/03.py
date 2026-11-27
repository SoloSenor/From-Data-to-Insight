from defense_lab.core import analyze
r = analyze('data/inspection.csv', 'data/plan.json')['primary']
print(f"raw: {r['crude_change_pp']:+.2f} pp")
print(f"fixed: {r['fixed_mix_change_pp']:+.2f} pp")
print(f"raw minus fixed: {r['composition_pp']:+.2f} pp")
