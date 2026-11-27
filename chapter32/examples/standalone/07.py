from bootstrap_lab.core import resample
x = resample([2, 6], reps=1000)
print(float(x.min()), float(x.max()))
