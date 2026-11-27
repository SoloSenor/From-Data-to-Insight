from math import ceil
from scipy.stats import norm
alpha, power, sd, target = .05, .80, 3, 1
print(ceil(((norm.isf(alpha/2)+norm.ppf(power))*sd/target)**2))
