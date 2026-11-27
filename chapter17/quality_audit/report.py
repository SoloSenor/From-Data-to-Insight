"""Render an audit, not a cleaned or certified dataset."""
from collections import Counter
import csv
import json
from pathlib import Path
import tempfile

from .rules import MAX_LAG_HOURS, RULE_VERSION, profile, utc_text, validate
from .source import read_snapshot


def summarize(snapshot, issues):
    flagged = len({issue.record_no for issue in issues})
    return {'rows': len(snapshot.rows), 'flagged_rows': flagged,
            'unflagged_rows': len(snapshot.rows) - flagged,
            'findings': len(issues)}


def render_report(snapshot, issues, as_of):
    metrics = summarize(snapshot, issues)
    counts = Counter(issue.rule for issue in issues)
    lines = [f'Quality audit | {RULE_VERSION}', f'As of: {utc_text(as_of)}',
             f'Max ingest lag: {MAX_LAG_HOURS} h (inclusive)',
             f"Rows: {metrics['rows']}", f"Flagged rows: {metrics['flagged_rows']}",
             f"Unflagged rows: {metrics['unflagged_rows']}",
             f"Findings: {metrics['findings']}", 'Findings by rule:']
    return '\n'.join(lines + [f'{key}: {counts[key]}' for key in sorted(counts)] +
                     ([] if counts else ['None']))


def csv_file(path, header, rows):
    with path.open('w', encoding='ascii', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(header)
        writer.writerows(rows)


def publish(source, target, as_of):
    target = Path(target)
    if target.exists() or target.is_symlink() or target.name in ('', '..'):
        raise FileExistsError('Use a new output directory')
    snapshot = read_snapshot(source)
    issues = validate(snapshot, as_of)
    report = render_report(snapshot, issues, as_of)
    stats = summarize(snapshot, issues)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.qc-audit-', dir=target.parent) as staging:
        draft = Path(staging) / 'audit'
        draft.mkdir()
        (draft / 'report.txt').write_bytes((report + '\n').encode('ascii'))
        csv_file(draft / 'issues.csv', ('record_no', 'rule', 'field'),
                 ((i.record_no, i.rule, i.field) for i in issues))
        columns = ('field', 'rows', 'blank', 'distinct_nonblank_raw')
        csv_file(draft / 'profile.csv', columns,
                 ([row[c] for c in columns] for row in profile(snapshot)))
        lineage = {'source_name': Path(source).name, 'source_sha256': snapshot.digest,
                   'source_bytes': snapshot.size_bytes, 'audit_as_of': utc_text(as_of),
                   'rule_version': RULE_VERSION, 'max_lag_hours': MAX_LAG_HOURS,
                   'action': 'profile_and_validate_no_source_changes', **stats}
        record = json.dumps(lineage, ensure_ascii=True, indent=2) + '\n'
        (draft / 'lineage.json').write_bytes(record.encode('ascii'))
        if target.exists() or target.is_symlink():
            raise FileExistsError('Use a new output directory')
        draft.rename(target)
    return report
