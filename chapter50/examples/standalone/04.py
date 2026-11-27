from defense_lab.core import analyze
r = analyze('data/inspection.csv', 'data/plan.json')
s = r['sensitivity']['equal_mix_change_pp']
print(f'equal-mix change: {s:+.2f} pp')
