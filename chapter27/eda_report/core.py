"""Create an offline exploratory report from synthetic monthly observations."""
import html
import json
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio

from .analysis import METHOD_CHANGE, compare, read_monthly, rolling_view

REPORT_KEYS = ('h1_mean', 'h1_median', 'h1_exclude_flag', 'h1_paired_mean',
               'h1_paired_exclude_flag')
LABELS = ('Observed mean', 'Median', 'Mean without flag', 'Paired-month mean',
          'Paired mean without flag')
COLORS = {'A': '#1d6585', 'B': '#744699'}
MARK = '#a7412b'
CONFIG = {'displaylogo': False, 'responsive': True}


def scenario_rows(frame):
    return [compare(frame, key) for key in REPORT_KEYS]


def report_status(rows):
    signs = {row['direction'] for row in rows}
    if not signs or 'unavailable' in signs:
        return 'insufficient_data'
    return 'sensitive' if len(signs) > 1 else 'stable_within_scope'


def month_labels(frame):
    return frame.index.to_timestamp().strftime('%Y-%m-%d').tolist()


def series_values(values):
    return [float(v) if v == v else None for v in values]


def timeline_figure(frame):
    days = month_labels(frame)
    fig = go.Figure()
    for method in COLORS:
        mask = frame['method'].eq(method)
        y = series_values(frame['strength_n'].where(mask))
        fig.add_scatter(x=days, y=y, name=f'Method {method}', mode='lines+markers',
                        connectgaps=False, line={'color': COLORS[method]},
                        hovertemplate='%{x|%Y-%m}<br>%{y:.1f} N<extra>%{fullData.name}</extra>')
    rolling = rolling_view(frame)['strict_same_method_mean_3m']
    fig.add_scatter(x=days, y=series_values(rolling), name='Complete 3-month mean',
                    connectgaps=False, mode='lines+markers', marker={'size': 4},
                    line={'dash': 'dash', 'color': '#42785a'})
    mask = frame['flagged']
    fig.add_scatter(x=month_labels(frame.loc[mask]),
                    y=series_values(frame.loc[mask, 'strength_n']), name='Sensitivity flag',
                    mode='markers', marker={'symbol': 'diamond', 'size': 10, 'color': MARK})
    fig.add_vline(x=METHOD_CHANGE.to_timestamp().strftime('%Y-%m-%d'),
                  line_dash='dot', line_color='#414957')
    fig.update_layout(template='plotly_white', height=465,
                      title='Gaps and a method change interrupt the monthly series',
                      xaxis={'title': 'Calendar month', 'type': 'date'},
                      yaxis={'title': 'Monthly strength indicator (N)'},
                      margin={'l': 65, 'r': 25, 't': 78, 'b': 65},
                      legend={'orientation': 'h', 'y': 1.10})
    return fig


def scenario_figure(rows):
    deltas = [r['delta_n'] for r in rows]
    colors = ['#1d6585' if d is not None and d >= 0 else MARK for d in deltas]
    fig = go.Figure(go.Bar(
        x=list(LABELS), y=deltas, marker_color=colors,
        customdata=[[r['used_2023'], r['used_2024'], r['methods_2023'],
                     r['methods_2024']] for r in rows],
        hovertemplate=('%{x}<br>Change: %{y:+.1f} N<br>Months used: '
                       '%{customdata[0]} vs %{customdata[1]}<br>Methods: '
                       '%{customdata[2]} vs %{customdata[3]}<extra></extra>')))
    fig.add_hline(y=0, line_color='#28384a')
    status = report_status(rows)
    titles = {'sensitive': 'The direction changes across reasonable H1 definitions',
              'stable_within_scope': 'H1 direction agrees across the tested scenarios',
              'insufficient_data': 'At least one H1 scenario lacks a comparable value'}
    fig.update_layout(template='plotly_white', height=460, title=titles[status],
                      yaxis_title='2024 minus 2023 (N)',
                      margin={'l': 65, 'r': 25, 't': 65, 'b': 135},
                      xaxis_tickangle=-20)
    return fig


def static_preview(frame, rows, path):
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure

    fig = Figure(figsize=(9.4, 5.5), constrained_layout=True)
    FigureCanvasAgg(fig)
    a, b = fig.subplots(2, 1)
    for method, color in COLORS.items():
        y = frame['strength_n'].where(frame['method'].eq(method))
        a.plot(frame.index.to_timestamp(), y, '-o', ms=3, color=color, label=f'Method {method}')
    a.axvline(METHOD_CHANGE.to_timestamp(), color='#414957', linestyle=':',
              label='Method B starts')
    flagged = frame.loc[frame['flagged']]
    a.plot(flagged.index.to_timestamp(), flagged['strength_n'], 'D', ms=5,
           color=MARK, label='Sensitivity flag')
    a.set(title='Synthetic indicator: gaps and a method change', ylabel='Strength (N)')
    a.legend(loc='upper left', fontsize=8, ncols=2)
    deltas = [r['delta_n'] for r in rows]
    labels = ['Mean', 'Median', 'No flag', 'Paired', 'Paired, no flag']
    for i, d in enumerate(deltas):
        if d is not None:
            b.bar(i, d, color='#1d6585' if d >= 0 else MARK)
        else:
            b.text(i, 0, 'NA', ha='center', va='bottom')
    b.axhline(0, color='#25374a', lw=.8)
    b.set_xticks(range(len(labels)), labels)
    b.set(title=f'H1 scenario status: {report_status(rows)}', ylabel='2024 minus 2023 (N)')
    fig.savefig(path, dpi=150)


def fmt_delta(value):
    return 'NA' if value is None else f'{value:+.1f}'


def table_html(rows):
    content = []
    for label, r in zip(LABELS, rows):
        cells = [label, str(r['used_2023']), str(r['used_2024']),
                 r['methods_2023'] or 'NA', r['methods_2024'] or 'NA', fmt_delta(r['delta_n'])]
        content.append('<tr>' + ''.join(f'<td>{html.escape(v)}</td>' for v in cells) + '</tr>')
    return ('<table><caption>H1 scenarios, 2024 minus 2023</caption><thead><tr>'
            '<th scope="col">Scenario</th><th scope="col">Used 2023</th>'
            '<th scope="col">Used 2024</th><th scope="col">Method 2023</th>'
            '<th scope="col">Method 2024</th><th scope="col">Change (N)</th>'
            '</tr></thead><tbody>' + ''.join(content) + '</tbody></table>')


def report_html(frame, rows, summary):
    chart1 = pio.to_html(timeline_figure(frame), full_html=False, include_plotlyjs=True,
                         include_mathjax=False, div_id='monthly-chart', config=CONFIG)
    chart2 = pio.to_html(scenario_figure(rows), full_html=False, include_plotlyjs=False,
                         include_mathjax=False, div_id='scenario-chart', config=CONFIG)
    n = summary['measured_months']
    obs = (f'{n} of {summary["expected_months"]} calendar months contain a numeric indicator. '
           f'Observed H1 mean change: {fmt_delta(rows[0]["delta_n"])} N. '
           f'H1 median change: {fmt_delta(rows[1]["delta_n"])} N.')
    coverage = ('Absent records: ' + (', '.join(summary['absent_months']) or 'none') +
                '. Recorded but blank: ' + (', '.join(summary['blank_months']) or 'none') + '.')
    interpretation = (f'H1 scenario status: {summary["h1_status"]}. The scenarios change the '
                      'statistic or the inclusion rules. This is not a significance test.')
    method = ('The full-year comparison uses one common method.' if summary['full_year_same_method']
              else 'The full-year raw comparison is not a same-method comparison.')
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Synthetic pellet-strength EDA</title><style>'
            'body{font:16px/1.55 system-ui,sans-serif;color:#193146;margin:auto;max-width:1080px;padding:1rem}'
            'table{border-collapse:collapse;width:100%;margin:1rem 0}td,th{padding:.4rem;'
            'border:1px solid #bccbd6;text-align:left}caption{text-align:left;font-weight:bold}'
            '.note{background:#eef4f7;padding:.8rem}h1,h2{line-height:1.25}</style></head><body>'
            '<main><h1>Does the apparent H1 increase hold?</h1>'
            '<p class="note">Synthetic data only. Not for industrial assessment, causal claims, '
            'or product release. Hover or zoom to inspect the charts; use the table for the numeric summary.</p>'
            '<h2>Observation</h2><p>' + html.escape(obs) + '</p><p>' + html.escape(method) + '</p>'
            '<h2>Monthly indicator</h2><p>Missing months are not zero. The dotted line marks '
            'the start of method B in July 2024, outside H1. The full calendar is retained.</p><p>' +
            html.escape(coverage) + '</p>' + chart1 +
            '<h2>Sensitivity scenarios</h2>' + chart2 + table_html(rows) +
            '<h2>Interpretation</h2><p>' + html.escape(interpretation) + '</p>'
            '<h2>Hypothesis to investigate</h2><p>Coverage differences may matter within H1. '
            'Method differences may matter in the full-year comparison. The figures establish neither as a cause.</p>'
            '<h2>Next check</h2><p>Recover missing months, review the flagged value and compare '
            'the two methods on shared samples before making a cross-method claim.</p>'
            '<noscript><p>JavaScript is disabled. The scenario table remains available.</p></noscript>'
            '</main></body></html>\n')


def build(data_dir, out_dir):
    frame = read_monthly(Path(data_dir) / 'monthly.csv')
    rows = scenario_rows(frame)
    summary = dict(data='synthetic', expected_months=len(frame),
                   recorded_months=int(frame['recorded'].sum()),
                   measured_months=int(frame['strength_n'].count()),
                   absent_months=[str(m) for m in frame.index[~frame['recorded']]],
                   blank_months=[str(m) for m in frame.index[frame['recorded'] & frame['strength_n'].isna()]],
                   h1_status=report_status(rows), method_change=str(METHOD_CHANGE),
                   full_year_same_method=bool(compare(frame, 'full_mean')['same_single_method']),
                   scenarios=rows)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'report.html').write_text(report_html(frame, rows, summary), encoding='utf-8')
    (out / 'report-summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='ascii')
    static_preview(frame, rows, out / 'preview.png')
    return summary
