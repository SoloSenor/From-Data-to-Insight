from tuning_lab.core import load, partition, features, target
a, g, b = partition(load("data/batches.csv"))
import json
from pathlib import Path
r = json.loads(Path("outputs/report.json").read_text())
print(abs(features(a)[:,0].mean()-r["final_scale_means"][0])<1e-12)
