reference, candidate = [12, 14, 16], [13, 16, 15]
print([b-a for a, b in zip(reference, candidate, strict=True)])
