"""Poster variants of the report figures (larger relative text), read-only.

Reuses the unmodified report scripts:
  stage7/final_report/make_figures.py           (Figs 3, 4, 6, 7 from saved CSVs; its asserts still run)
  stage7/final_report_draft/scripts/make_fig1_framework.py   (Fig 1 schematic)
The only change is that every figure canvas is drawn smaller (FIGSCALE), so that fonts,
which are specified in points, are relatively larger once the figure is scaled up on the poster.
No statistic is computed here; output goes to ../figures/ and never overwrites.

Usage: STAGE7=/path/to/stage7 python make_poster_figures.py
"""
import importlib.util
import os
import sys

STAGE7 = os.environ["STAGE7"]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

_fig = plt.figure
SCALE = {"v": 0.72}


def figure(*a, **kw):
    if "figsize" in kw:
        w, h = kw["figsize"]
        kw["figsize"] = (w * SCALE["v"], h * SCALE["v"])
    return _fig(*a, **kw)


plt.figure = figure


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


mf = load("make_figures", os.path.join(STAGE7, "final_report", "make_figures.py"))
f1 = load("make_fig1", os.path.join(STAGE7, "final_report_draft", "scripts", "make_fig1_framework.py"))
os.makedirs(OUT, exist_ok=True)
mf.OUT = f1.OUT = OUT
# Fig 1 keeps its original canvas: at a smaller canvas its box text overflows (checked 2026-12-01).
# Fig 6 is not on the poster: its five small panels collide at a smaller canvas.
JOBS = ((mf.fig3, 0.6, "fig3_stage7_test_paired_forest"), (mf.fig4, 0.6, "fig4_stage7_test_return_vs_compute"),
        (mf.fig7, 0.85, "fig7_stage8_h10_validation_only"), (f1.main, 1.0, "fig1_framework"))
for fn, s, name in JOBS:
    if os.path.exists(os.path.join(OUT, name + ".pdf")):
        print("exists, skipped", name)
        continue
    SCALE["v"] = s
    fn()
