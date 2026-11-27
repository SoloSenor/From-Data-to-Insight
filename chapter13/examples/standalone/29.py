from quality_report.reporting import analyze, load_readings

ids, targets, raw = load_readings('data/readings.csv')
valid, passing, errors = analyze(targets, raw)
print(ids[0], errors[0].tolist(), passing[0].tolist())
print(ids[3], valid[3].tolist(), passing[3].tolist())
