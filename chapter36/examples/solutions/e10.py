from ab_lab.core import decision,load_plan
p = load_plan('data/plan.json')
print(decision(False,.8,.03,.004,p))
