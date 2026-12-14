"""Generates the figures in this folder from values reported in the project thesis.

Run from the repository root:  python visuals/generate_figures.py
Requires: matplotlib
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.dirname(os.path.abspath(__file__))
NAVY, TEAL, AMBER, GREY, LIGHT = "#1f3a5f", "#2a9d8f", "#e9a23b", "#555555", "#eaf4f3"


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# ---------------------------------------------------------------- architecture
def box(ax, x, y, w, h, text, fc=LIGHT, ec=TEAL, fs=9.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.1",
                                fc=fc, ec=ec, lw=1.7))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=NAVY, fontweight="bold")


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.5))


fig, ax = plt.subplots(figsize=(13.4, 6.2))
ax.set_xlim(0, 13.4); ax.set_ylim(0, 6.2); ax.axis("off")
ax.text(6.7, 5.95, "System Architecture", ha="center", fontsize=15, color=NAVY, fontweight="bold")

ax.text(0.2, 5.3, "Training pipeline  (training/main.py)", fontsize=11, color=TEAL, fontweight="bold")
train = ["DICOM files\n(DOTATOC, PSMA)", "Slice selection\n(ROI signal)", "Resize 128x128\n+ normalise",
         "ROI features\n+ metadata", "CNN training\n(Keras)", "radiopharma_\nmodel.h5"]
w, h, gap = 1.8, 1.0, 0.42
for i, t in enumerate(train):
    x = 0.2 + i * (w + gap)
    box(ax, x, 4.0, w, h, t)
    if i < len(train) - 1:
        arrow(ax, x + w + 0.02, 4.5, x + w + gap - 0.02, 4.5)

ax.text(0.2, 2.9, "Web application  (app/app.py, Flask)", fontsize=11, color=AMBER, fontweight="bold")
app = ["Upload\nDICOM file", "Read with\npydicom", "Resize + CNN\nprediction", "Organ ROI\nannotation (PIL)",
       "Results page:\ncounts + metadata"]
for i, t in enumerate(app):
    x = 0.2 + i * (w + gap)
    box(ax, x, 1.6, w, h, t, fc="#fdf3e3", ec=AMBER)
    if i < len(app) - 1:
        arrow(ax, x + w + 0.02, 2.1, x + w + gap - 0.02, 2.1)

# model hand-off arrow from training output to the prediction step
arrow(ax, 0.2 + 5 * (w + gap) + w / 2, 4.0, 0.2 + 2 * (w + gap) + w / 2, 2.62)
ax.text(9.2, 2.75, "trained model loaded at start-up", fontsize=8.5, color=GREY, style="italic")
ax.text(0.2, 0.7, "Liver, pancreas and kidney regions are evaluated as potential non-targeted tissues.",
        fontsize=9.5, color=GREY, style="italic")
save(fig, "system_architecture.png")

# ------------------------------------------------------ cross-validation chart
folds = ["Fold 1", "Fold 2", "Fold 3", "Fold 4", "Fold 5"]
acc = [90.21, 91.16, 92.79, 90.72, 92.44]
fig, ax = plt.subplots(figsize=(7.5, 4.4))
bars = ax.bar(folds, acc, color=TEAL, width=0.6)
ax.axhline(91.46, color=AMBER, lw=2, ls="--", label="Mean accuracy: 91.46%")
for b, a in zip(bars, acc):
    ax.text(b.get_x() + b.get_width() / 2, a + 0.1, f"{a:.2f}%", ha="center", fontsize=9, color=NAVY)
ax.set_ylim(88, 94); ax.set_ylabel("Accuracy (%)")
ax.set_title("Five-fold cross-validation accuracy", color=NAVY, fontweight="bold")
ax.legend(frameon=False, loc="upper left")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
save(fig, "cross_validation_accuracy.png")

# ------------------------------------------------------------ per-class metrics
import numpy as np
metrics = ["Precision", "Recall", "F1-score"]
dota = [1.00, 0.79, 0.88]
psma = [0.88, 1.00, 0.93]
x = np.arange(3); wd = 0.36
fig, ax = plt.subplots(figsize=(7.5, 4.4))
b1 = ax.bar(x - wd / 2, dota, wd, label="DOTATOC (n = 2,321)", color=TEAL)
b2 = ax.bar(x + wd / 2, psma, wd, label="PSMA (n = 3,502)", color=AMBER)
for bars in (b1, b2):
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.01, f"{b.get_height():.2f}",
                ha="center", fontsize=9, color=NAVY)
ax.set_xticks(x); ax.set_xticklabels(metrics); ax.set_ylim(0, 1.15)
ax.set_title("Per-class classification metrics", color=NAVY, fontweight="bold")
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
save(fig, "per_class_metrics.png")

# ----------------------------------------------------------- simulated uptake
organs = ["Target tissue", "Liver", "Kidneys", "Pancreas", "Bone marrow"]
vals = [100, 65, 48, 35, 25]
fig, ax = plt.subplots(figsize=(7.5, 4.2))
cols = [NAVY] + [TEAL] * 4
bars = ax.barh(organs[::-1], vals[::-1], color=cols[::-1], height=0.6)
for b, v in zip(bars, vals[::-1]):
    ax.text(v + 1.5, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9.5, color=NAVY)
ax.set_xlim(0, 115); ax.set_xlabel("Relative uptake (target tissue = 100)")
ax.set_title("Simulated relative uptake by organ", color=NAVY, fontweight="bold")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
save(fig, "simulated_relative_uptake.png")
print("figures written to", OUT)
