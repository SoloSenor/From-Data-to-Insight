from predict_lab.core import classification
c = classification([65,70,80,60],[72,73,66,59],70)
print(c['fp'],c['fn'])
