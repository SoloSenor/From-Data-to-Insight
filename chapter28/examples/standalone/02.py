faces = range(1, 7)
favorable = [x for x in faces if x % 2 == 0]
print(favorable, len(favorable) / len(faces))
