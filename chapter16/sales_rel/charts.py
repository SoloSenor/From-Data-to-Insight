"""Deterministic, static charts; English ASCII labels."""
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
import numpy as np

from .metrics import complete_pairs
from .source import CHANNELS, X, Y

STYLE = {'Store': ('#006698', 'o'), 'Web': ('#a34611', '^')}
XL = 'Discount (%)'
YL = 'Net total (CU)'


def new_figure(width=6.2, height=3.3):
    fig = Figure(figsize=(width, height), layout='constrained')
    FigureCanvasAgg(fig)
    return fig


def save_chart(fig, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=180, facecolor='white')
    return path


def decorate(ax):
    ax.set(xlabel=XL, ylabel=YL)
    ax.set_axisbelow(True)
    ax.grid(alpha=.22)


def scatter_chart(frame):
    pairs = complete_pairs(frame)
    fig = new_figure()
    ax = fig.subplots()
    for channel in CHANNELS:
        group = pairs[pairs['channel'] == channel]
        color, marker = STYLE[channel]
        ax.scatter(group[X], group[Y], s=12 * group['units'], c=color,
                   marker=marker, alpha=.82, label=f'{channel} (n={len(group)})')
    handles = [Line2D([], [], linestyle='none', marker='o', color='#555555',
                      markersize=np.sqrt(12 * k), label=str(k)) for k in (2, 5, 9)]
    sizes = ax.legend(handles=handles, title='Units (area)', loc='upper left')
    ax.add_artist(sizes)
    ax.legend(loc='lower right', title='Channel / pair count')
    ax.set_title('Discount and net total | complete pairs')
    decorate(ax)
    return fig


def facet_chart(frame):
    pairs = complete_pairs(frame)
    fig = new_figure(7.2, 3.15)
    axes = fig.subplots(1, 2, sharex=True, sharey=True)
    for ax, channel in zip(axes, CHANNELS):
        group = pairs[pairs['channel'] == channel]
        color, marker = STYLE[channel]
        ax.scatter(group[X], group[Y], color=color, marker=marker, s=42)
        ax.set_title(f'{channel} (n={len(group)})')
        decorate(ax)
    axes[1].set_ylabel('')
    fig.suptitle('Common scales | complete pairs')
    return fig


def distribution_chart(frame):
    fig = new_figure(6.2, 3.2)
    ax = fig.subplots()
    labels = []
    for pos, channel in enumerate(CHANNELS, 1):
        data = frame.loc[frame['channel'] == channel, Y].dropna().to_numpy()
        labels.append(f'{channel} (n={len(data)})')
        if not len(data):
            continue
        ax.boxplot(data, positions=[pos], widths=.36, manage_ticks=False,
                   showfliers=False, medianprops={'color': 'black'})
        color, marker = STYLE[channel]
        offsets = np.linspace(-.1, .1, len(data)) if len(data) > 1 else [0]
        ax.scatter(pos + offsets, data, color=color, marker=marker, alpha=.82, zorder=3)
    ax.set_xticks(range(1, len(CHANNELS) + 1), labels)
    ax.set(xlim=(.55, 2.45), ylabel=YL, title='Recorded net totals | all points overlaid')
    ax.set_axisbelow(True)
    ax.grid(axis='y', alpha=.22)
    return fig


def make_charts(frame, output):
    return [save_chart(chart(frame), Path(output) / name) for chart, name in (
        (scatter_chart, 'sales-scatter.png'), (facet_chart, 'sales-facets.png'),
        (distribution_chart, 'sales-distributions.png'))]
