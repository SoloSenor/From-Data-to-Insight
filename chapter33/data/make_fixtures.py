#!/usr/bin/env python3
"""Rebuild synthetic CSV fixtures; run from the chapter root."""
from pathlib import Path
from random import Random

def write(name, groups):
    rows = ["block,unit,reading,arm,score"]
    for i, (b, arm, score, offsets) in enumerate(groups, 1):
        for j, off in enumerate(offsets, 1):
            rows.append(f"{b},B{i:02},R{i:02}_{j},{arm},{score+off}")
    Path(f"data/{name}.csv").write_text("\n".join(rows)+"\n", encoding="ascii")

if __name__ == "__main__":
    write("observational", [(b,a,s,(-1,1)) for b,a,s,n in [
        ("H","control",30,4),("H","treated",32,1),
        ("L","control",10,1),("L","treated",12,4)] for _ in range(n)])
    rng = Random(33)
    groups = []
    for i, base in enumerate((8,11,14,17,20,23),1):
        chosen = rng.randrange(2)
        for j in range(2):
            arm = "treated" if j == chosen else "control"
            groups.append((f"P{i:02}", arm, base+j+2*(j == chosen), (-1,0,1) if j == 0 else (-1,1)))
    write("trial", groups)
