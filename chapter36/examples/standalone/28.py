from ab_lab.core import decision, load_plan
p = load_plan('data/plan.json')
print(decision(True,.0001,.05,.005,p))
