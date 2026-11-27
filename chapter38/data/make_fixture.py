import csv
from pathlib import Path

path = Path(__file__).with_name('batches.csv')
with path.open('w', encoding='ascii', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['batch','day','intake_index','final_score','final_recheck'])
    for day in range(1,36):
        x = 2 + (day * 5 % 11)
        y = 61 + 2*x + (day%3-1)*2 - (3 if day>=26 else 0)
        w.writerow([f'B{day:02d}',day,x,y,y+(day%3-1)*0.25])
