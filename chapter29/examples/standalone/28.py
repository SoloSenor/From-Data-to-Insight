from probability_lab.core import read_alerts
r = read_alerts('data/alerts.csv')
tp = r['present', 'yes']
fp = r['absent', 'yes']
print(tp, tp+fp, f'{tp/(tp+fp):.6f}')
