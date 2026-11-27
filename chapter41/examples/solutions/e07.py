from feature_lab.core import load, split, features, target
a, b, c = split(load("data/batches.csv"))
from feature_lab.core import make_model, selected_names
n = "engineered_k3"
m = make_model(n).fit(features(a), target(a))
mask = m.named_steps["select"].get_support()
print(int((~mask).sum()))
