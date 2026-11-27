from quality_report.reporting import analyze, load_readings

_, target, raw = load_readings('data/readings.csv')
valid, passing, _ = analyze(target, raw)
for mask in (valid, passing):
    print(int(mask.sum()), int(mask.sum(axis=0).sum()))
