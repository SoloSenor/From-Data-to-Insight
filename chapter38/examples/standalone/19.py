from predict_lab.core import classification
r = classification([75]*9 + [66],[70]*10,70)
print(r['accuracy'],r['recall'])
