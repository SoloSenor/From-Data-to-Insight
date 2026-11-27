from tuning_lab.core import ALPHAS, folds
print(len(ALPHAS)*folds().get_n_splits())
