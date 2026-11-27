from feature_lab.core import load, split, features, target
a, b, c = split(load("data/batches.csv"))
from feature_lab.core import make_model, selected_names
n = "engineered_k3"
m = make_model(n).fit(features(a), target(a))
s = m.named_steps["scale"]
print(abs(s.mean_[0]-features(a)[:,0].mean())<1e-10)
