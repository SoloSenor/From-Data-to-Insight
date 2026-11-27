from ab_lab.core import decision,load_plan
p = load_plan('data/plan.json')
print(decision(True,.8,.03,p['max_harm'],p))
