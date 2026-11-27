from tuning_lab.core import load, partition, features, target
a, g, b = partition(load("data/batches.csv"))
from tuning_lab.core import folds
x = features(a)
windows = list(folds().split(x))
from tuning_lab.core import make_model
tr,va=windows[0]
m=make_model().fit(x[tr],target(a)[tr])
print(abs(m.named_steps["scale"].mean_[0]-x[tr,0].mean())<1e-12)
