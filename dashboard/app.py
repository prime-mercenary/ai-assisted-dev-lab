"""Local dashboard for the lab's class survey."""
from collections import Counter
from math import ceil

import numpy as np
import pandas as pd
from flask import Flask, Response, abort, render_template, request

import charts
from survey import HEADERS, LABELS, LIMITS, MULTI, load_survey

app = Flask(__name__)


def summary(frame):
    times = frame.time.dropna().dt.floor("30s").value_counts().sort_index()
    metrics = [
        ("users", "Total responses", len(frame), "", charts.TEAL, times.tolist(),
         "Submissions per active 30-second interval"),
    ]
    for field, icon, label, color in [
        ("sleep", "moon", "Avg. sleep", charts.PURPLE),
        ("screen", "monitor", "Avg. screen time", charts.BLUE),
        ("commute", "car", "Median commute", charts.ORANGE),
    ]:
        data = frame.sort_values("time")[field].dropna()
        stat = "median" if field == "commute" else "mean"
        groups = np.array_split(data.to_numpy(), min(len(data), 14) or 1)
        trend = [float(getattr(np, stat)(g)) for g in groups if g.size]
        result = f"{data.agg(stat):.1f}".removesuffix(".0") if len(data) else "—"
        metrics.append((icon, label, result, "min" if field == "commute" else "hrs",
                        color, trend, f"{len(data)} answers · {stat.title()} by submission order, "
                        f"in {len(trend)} groups"))
    for icon, title, value, unit, color, trend, info in metrics:
        small = None
        if len(trend) > 1:
            low = min(trend) * .85
            scaled = tuple(v - low for v in trend)
            small = charts.lines((scaled,), (max(scaled) or 1) * 1.12, color)
        yield dict(icon=icon, title=title, value=value, unit=unit, color=color,
                   chart=small, info=info)


def ranking(data, key):
    counts, valid = data.counts(key)
    peak = max(counts.max(), 1) if len(counts) else 1
    rows = [dict(name=f"{k:g}" if isinstance(k, (int, float)) else k,
                 count=int(v), percent=round(100*v/valid, 1) if valid else 0,
                 width=100*v/peak) for k, v in counts.items()]
    return dict(rows=rows, total=valid, key=key, multi=key in MULTI)


def overview(data):
    frame = data.frame
    series = []
    for field in ("sleep", "screen"):
        values = frame[field].dropna().astype(int).clip(upper=16)
        series.append(tuple(values.value_counts().reindex(range(17), fill_value=0).tolist()))
    highest = max(map(max, series))
    ceiling = max(4, ceil(highest / 4) * 4)
    if ceiling > 20:
        ceiling = ceil(ceiling / 20) * 20
    hourly = dict(image=charts.lines(tuple(series), ceiling),
                  ticks=range(ceiling, -1, -ceiling//4), points=list(zip(*series)))
    sections = frame.groupby("section")[["sleep", "screen"]].mean().round(1)
    means = tuple(sections.fillna(0).itertuples(index=False, name=None))
    ai, valid = data.counts("ai")
    counts = tuple(int(ai.get(k, 0)) for k in ("Yes", "Sometimes", "No"))
    return dict(metrics=summary(frame), hourly=hourly, sections=sections,
                columns=charts.columns(means) if means else None,
                ring=charts.donut(counts) if valid else None,
                ai=list(zip(("Yes", "Sometimes", "No"), counts)), valid=valid,
                languages=ranking(data, "language"), music=ranking(data, "music"))


def date_span(times):
    if not times.count():
        return "Class survey"
    first, last = times.min(), times.max()
    if first.date() == last.date():
        return first.strftime("%b %d, %Y")
    start = "%b %d" if first.year == last.year else "%b %d, %Y"
    end = "%d, %Y" if first.strftime("%Y%m") == last.strftime("%Y%m") else "%b %d, %Y"
    return f"{first:{start}} – {last:{end}}"


@app.get("/")
@app.get("/explore")
@app.get("/cleaning")
@app.get("/export.csv")
def report():
    survey = load_survey()
    choices = sorted(survey.frame.section.dropna().unique())
    section = request.args.get("section", "")
    if section and section not in choices:
        abort(400, "Unknown section")
    data = survey.select(section)
    frame = data.frame
    if request.path == "/export.csv":
        name = f"class-survey-{('section-' + section) if section.isdigit() else 'clean'}.csv"
        return Response("\ufeff" + data.csv(), mimetype="text/csv",
                        headers={"Content-Disposition": f'attachment; filename="{name}"'})
    page = request.path.strip("/") or "overview"
    context = dict(page=page, section=section, choices=choices, labels=LABELS, total=len(frame),
                   period=date_span(frame.time))
    if page == "overview":
        context.update(overview(data))
        context["class_reports"] = [
            dict(section=choice, total=len(survey.select(choice).frame),
                 questions=[dict(key=key, title=title, result=ranking(survey.select(choice), key))
                            for key, title in LABELS.items() if key != "section"])
            for choice in choices if not section or choice == section
        ]
    elif page == "explore":
        field = request.args.get("field", "language")
        if field not in LABELS:
            abort(400, "Unknown question")
        stats = {}
        if field in LIMITS and frame[field].count():
            stats = {name: f"{frame[field].agg(op):,.1f}" for name, op in
                     [("Average", "mean"), ("Median", "median")]}
        context.update(question=HEADERS[field], field=field, stats=stats,
                       results=ranking(data, field))
    else:
        changes = Counter(c[1:] for c in data.corrections)
        context.update(changes=changes, removed=sum(data.duplicates.values()),
                       exclusions=sum(n for k, n in changes.items() if k[-1] == "Excluded"),
                       blanks=int(frame[list(LABELS)].isna().sum().sum()))
    return render_template(page + ".html", **context)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050)
