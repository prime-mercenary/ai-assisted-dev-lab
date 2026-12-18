"""Render text-free Matplotlib SVGs. HTML supplies responsive labels and tooltips."""
from base64 import b64encode
from functools import lru_cache
from io import BytesIO
from threading import RLock

import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import PathPatch
from matplotlib.path import Path

TEAL, PURPLE, BLUE, ORANGE = "#0eaa91", "#8672ee", "#468cf5", "#f59b45"
LOCK = RLock()


def svg(fig):
    buffer = BytesIO()
    with LOCK:
        fig.savefig(buffer, format="svg", transparent=True)
    data = buffer.getvalue().replace(b"<svg ", b'<svg preserveAspectRatio="none" ', 1)
    return "data:image/svg+xml;base64," + b64encode(data).decode("ascii")


def curve(ax, values, color, mini=False):
    # Cubic Hermite interpolation with flat tangents at local extrema.
    # This keeps each segment between the two actual response counts.
    delta = np.diff(values)
    slopes = [delta[0]]
    for a, b in zip(delta, delta[1:]):
        slopes.append(2 * a * b / (a + b) if a * b > 0 else 0)
    slopes.append(delta[-1])
    vertices = [(0, values[0])]
    for i in range(1, len(values)):
        vertices.extend([(i - 2/3, values[i-1] + slopes[i-1]/3),
                         (i - 1/3, values[i] - slopes[i]/3), (i, values[i])])
    codes = [Path.MOVETO] + [Path.CURVE4] * (len(vertices) - 1)
    outline = Path(vertices, codes)
    end = len(values) - 1
    polygon = Path(vertices + [(end, 0), (0, 0)], codes + [Path.LINETO]*2)
    ax.add_patch(PathPatch(polygon, fc=color, ec="none", alpha=.09))
    ax.add_patch(PathPatch(outline, fc="none", ec=color, lw=1.55 if mini else 2))
    if not mini:
        ax.scatter(range(len(values)), values, s=19, c=color, edgecolors="white",
                   linewidths=1, zorder=4, clip_on=False)


@lru_cache(maxsize=64)
def lines(series, ceiling, mini_color=None):
    mini = mini_color is not None
    fig = Figure(figsize=(1.13, .52) if mini else (6.3, 2.1))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    if not mini:
        for y in np.linspace(0, ceiling, 5):
            ax.axhline(y, color="#dde3e9", ls=(0, (3, 3)), lw=.8, zorder=0)
    for values, color in zip(series, [mini_color] if mini else [TEAL, PURPLE]):
        curve(ax, values, color, mini)
    padding = 0 if mini else .02
    end = len(series[0]) - 1
    ax.set(xlim=(-padding * end, (1 + padding) * end),
           ylim=(-padding * ceiling, (1 + padding) * ceiling))
    return svg(fig)


@lru_cache(maxsize=16)
def donut(sizes):
    fig = Figure(figsize=(2.5, 2.5))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.pie(sizes, startangle=90, counterclock=False, colors=[TEAL, PURPLE, ORANGE],
           wedgeprops={"width": .25, "edgecolor": "white", "linewidth": 1.7})
    ax.set(xlim=(-1, 1), ylim=(-1, 1))
    return svg(fig)


@lru_cache(maxsize=64)
def columns(groups):
    fig = Figure(figsize=(6, 2))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    x = np.arange(len(groups))
    for offset, values, color in zip([-.15, .15], zip(*groups), [TEAL, PURPLE]):
        ax.bar(x + offset, values, width=.26, color=color)
    ax.set_xlim(-.5, len(groups) - .5)
    return svg(fig)
