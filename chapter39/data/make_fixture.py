import csv
from pathlib import Path
from random import Random

rng = Random(9039)
with Path(__file__).with_name('batches.csv').open('w',encoding='ascii',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['batch','day','repeat','intake_index','score'])
    for d in range(1,37):
        x = 2 + (d*5 % 11)
        offset = rng.choice([-5,-2,0,2,5])
        shift = 5 if d>=29 else 0
        for i,e in enumerate((-0.5,0,0.5),1):
            w.writerow([f'B{d:02d}',d,i,x,60+2*x+offset+shift+e])
