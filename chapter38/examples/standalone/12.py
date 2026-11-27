from predict_lab.core import split, load
train, test = split(load('data/batches.csv'), 26)
print(train[-1][1], test[0][1])
