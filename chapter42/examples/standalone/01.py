from tuning_lab.core import load
rows=load("data/batches.csv")
print(len(rows),rows[0][1],rows[-1][1])
