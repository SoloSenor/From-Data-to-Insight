import numpy as np
from quality_report.reporting import safe_ratio

print(safe_ratio(np.array([0, 1]), np.array([0, 4])).tolist())
