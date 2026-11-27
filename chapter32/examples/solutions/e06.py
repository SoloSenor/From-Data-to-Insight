from bootstrap_lab.core import resample, percentile
for reps in (300, 10000):
    print(reps, percentile(resample([1,3,4,5,10], reps)))
