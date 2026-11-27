from feature_lab.core import load, split, features, target
a, b, c = split(load("data/batches.csv"))
from feature_lab.core import make_model, selected_names
n = "engineered_k3"
m = make_model(n).fit(features(a), target(a))
print(m.n_features_in_,m.named_steps["reg"].n_features_in_)
