from eda_report.core import report_status
for rows in [[{'direction': 'up'}], [{'direction': 'unavailable'}]]:
    print(report_status(rows))
