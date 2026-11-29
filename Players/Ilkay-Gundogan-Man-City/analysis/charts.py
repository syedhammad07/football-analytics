"""Draw the magazine's charts as SVG (text converted to outlines, so they look the same everywhere).

Style: cream paper, ink-black text, DM Serif Display titles, Spectral text, IBM Plex Mono numbers,
Gündoğan in terracotta. Run after seasons.py:  python analysis/charts.py
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd

from seasons import ILKAY, LABEL, METRICS, REGULAR, SEASONS, load

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "output" / "charts"
OUT.mkdir(parents=True, exist_ok=True)
NUM = json.loads((HERE.parent / "output" / "numbers.json").read_text(encoding="utf-8"))

for f in (HERE.parent / "magazine" / "fonts").glob("*.ttf"):
    font_manager.fontManager.addfont(str(f))
SERIF, TITLE, MONO = "Spectral", "DM Serif Display", "IBM Plex Mono"

# Manchester City sky blue for shapes, a deeper sky blue where small text needs contrast on the pale blue page
PAPER, INK, ACCENT, ACCENT_INK, MUTED, RULE, FAINT = "#EAF3FA", "#1C2C5B", "#6CABDD", "#2F7FBF", "#6E7F96", "#CFE0EE", "#B7CBDD"
plt.rcParams.update({
    "font.family": SERIF, "font.size": 10.5, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.facecolor": PAPER, "figure.facecolor": PAPER, "savefig.facecolor": PAPER,
    "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.8, "svg.fonttype": "path",
    "xtick.major.size": 0, "ytick.major.size": 0,
})
SRC = "Data: Premier League official stats (Opta), premierleague.com"


def head(fig, kicker, title, note=None):
    """Magazine chart header: small mono kicker, serif title, and a source line under the chart."""
    h = fig.get_figheight()
    fig.text(0.0, 1.0 + 0.45 / h, kicker.upper(), family=MONO, fontsize=8.5, color=ACCENT_INK, weight="medium", transform=fig.transFigure)
    fig.text(0.0, 1.0, title, family=TITLE, fontsize=19, color=INK, transform=fig.transFigure, va="bottom")
    fig.text(0.0, -0.22 / h, (note + "  ·  " if note else "") + SRC, family=SERIF, style="italic", fontsize=8.2, color=MUTED, transform=fig.transFigure)


def save(fig, name):
    fig.savefig(OUT / f"{name}.svg", bbox_inches="tight", pad_inches=0.18)
    fig.savefig(OUT / f"{name}.png", dpi=170, bbox_inches="tight", pad_inches=0.18)   # for the README preview
    plt.close(fig)


d = load()
me = d[d.name == ILKAY].set_index("season").sort_index()
S = NUM["seasons"]


# 1 · The career ribbon: minutes per season, the role, goals and trophies
def ribbon():
    fig, ax = plt.subplots(figsize=(10, 3.9))
    xs = list(range(len(SEASONS) + 1))                       # one gap column for 2023/24 at Barcelona
    pos = {s: (i if s < 2023 else i + 1) for i, s in enumerate(SEASONS)}
    for s in SEASONS:
        x, m = pos[s], me.loc[s, "timePlayed"]
        ax.bar(x, m, width=0.62, color=ACCENT if s in (2020, 2021, 2022) else INK, zorder=2)
        ax.text(x, m + 90, f"{int(me.loc[s, 'goals'])}g  {int(me.loc[s, 'goalAssists'])}a", ha="center", family=MONO, fontsize=8.6, color=INK)
        ax.text(x, -330, LABEL[s], ha="center", family=MONO, fontsize=8.6, color=INK)
        ax.text(x, -620, S[LABEL[s]]["role"].replace("The ", "the\n"), ha="center", va="top", style="italic", fontsize=9, color=MUTED, linespacing=1.0)
        tro = S[LABEL[s]]["trophies"]
        if tro:
            ax.text(x, m + 330, "·".join({"League": "PL", "League Cup": "LC", "FA Cup": "FA", "Champions League": "UCL"}[t] for t in tro),
                    ha="center", family=MONO, fontsize=7.4, color=ACCENT_INK if "League" in tro else MUTED, weight="semibold")
    ax.text(pos[2022] + 1, 650, "Barcelona", ha="center", rotation=90, style="italic", color=MUTED, fontsize=9.5)
    ax.axhline(0, color=INK, lw=0.8)
    ax.set_xlim(-0.6, max(xs) + 0.6); ax.set_ylim(-1400, 3100)
    ax.set_yticks([1000, 2000, 3000]); ax.set_yticklabels(["1,000", "2,000", "3,000 min"], family=MONO, fontsize=8)
    ax.set_xticks([]); ax.spines["left"].set_bounds(0, 3000); ax.spines["bottom"].set_visible(False)
    ax.grid(axis="y", color=RULE, lw=0.6, zorder=0)
    head(fig, "Eight seasons, eight roles", "Every season a different job",
         "Premier League minutes, goals (g) and assists (a). Above: trophies won (PL = league). Sky blue = his scoring peak")
    save(fig, "01_career_ribbon")


# 2 · The role fingerprint: percentile in six parts of the midfield job, every regular season
def fingerprint():
    fp = NUM["fingerprint"]
    rows = [LABEL[s] for s in SEASONS if LABEL[s] in fp]
    cols = list(METRICS)
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for i, r in enumerate(rows):
        for j, c in enumerate(cols):
            v = fp[r][c]
            ax.scatter(j, i, s=30 + 9.5 * v, color=ACCENT if v >= 90 else (INK if v >= 60 else FAINT), zorder=2, edgecolors="none")
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", family=MONO, fontsize=7.8, color=INK if v >= 90 else (PAPER if v >= 60 else INK), zorder=3)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{r}  {S[r]['role'].lower()}" for r in rows], fontsize=9.6)
    ax.set_xticks(range(len(cols))); ax.set_xticklabels([METRICS[c].replace(" the ", "\nthe ").replace(" + ", " +\n") for c in cols], fontsize=9.2)
    ax.xaxis.tick_top(); ax.invert_yaxis(); ax.set_xlim(-0.5, len(cols) - 0.5); ax.set_ylim(len(rows) - 0.5, -0.6)
    for sp in ax.spines.values(): sp.set_visible(False)
    head(fig, "The shape-shifter", "Same player, different job every year",
         f"Percentile among Premier League midfielders with {REGULAR:,}+ minutes that season (100 = best), per 90. Sky blue = top 10%")
    save(fig, "02_role_fingerprint")


# 3 · 2018/19: standing in at the six, against Fernandinho
def stand_in_six():
    six = NUM["six_2018"]
    g, f = six[ILKAY], six["Fernandinho"]
    rows = [("pass90", "Passes per 90", "{:.0f}"), ("pct", "Pass accuracy", "{:.0%}"), ("opp90", "Passes in the opp. half per 90", "{:.0f}"),
            ("rec90", "Recoveries per 90", "{:.1f}"), ("int90", "Interceptions per 90", "{:.1f}"), ("loss90", "Times losing the ball per 90", "{:.1f}")]
    fig, ax = plt.subplots(figsize=(9.6, 3.9))
    for i, (k, lab, fmt) in enumerate(rows):
        a, b = g[k], f[k]; top = max(a, b) * 1.15
        ax.plot([0, 1], [i, i], color=RULE, lw=6, solid_capstyle="round", zorder=1)
        ax.scatter(b / top, i, s=90, color=MUTED, zorder=3); ax.scatter(a / top, i, s=110, color=ACCENT, zorder=4)
        lo, hi = sorted([(a / top, fmt.format(a), ACCENT_INK), (b / top, fmt.format(b), MUTED)])
        ax.text(lo[0] - 0.025, i, lo[1], ha="right", va="center", family=MONO, fontsize=8.6, color=lo[2])
        ax.text(hi[0] + 0.025, i, hi[1], ha="left", va="center", family=MONO, fontsize=8.6, color=hi[2])
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[1] for r in rows], fontsize=9.8); ax.invert_yaxis()
    ax.set_xlim(0, 1.12); ax.set_xticks([]); ax.spines["left"].set_visible(False); ax.spines["bottom"].set_visible(False)
    ax.text(1.12, -0.95, "● Gündoğan", ha="right", color=ACCENT_INK, fontsize=9.5, family=SERIF)
    ax.text(0.86, -0.95, "● Fernandinho", ha="right", color=MUTED, fontsize=9.5, family=SERIF)
    head(fig, "2018/19 · the stand-in six", "A passer in the holding role, and he held it",
         "Per 90 minutes, 2018/19 Premier League. Each row scaled to the higher of the two")
    save(fig, "03_stand_in_six")


# 4 · 2020/21: the goalscorer, every regular midfielder's non-penalty goals per 90 as a beeswarm
def beeswarm():
    R = d[(d.season == 2020) & (d.timePlayed >= REGULAR)].sort_values("npg90")
    vals = R.npg90.values; names = R.name.values
    # dot-stack beeswarm: points in the same 0.02-wide bin stack outwards from the centre line
    bins = np.floor(vals / 0.02).astype(int); ys, seen = [], {}
    for b in bins:
        k = seen.get(b, 0); seen[b] = k + 1
        ys.append(((k + 1) // 2) * 0.13 * (1 if k % 2 else -1))
    fig, ax = plt.subplots(figsize=(10, 3.4))
    for v, y, n in zip(vals, ys, names):
        me_ = n == ILKAY
        ax.scatter(v, y, s=150 if me_ else 46, color=ACCENT if me_ else (INK if n == "Phil Foden" else FAINT), zorder=3 if me_ else 2, edgecolors="none")
    top = R.iloc[-1]; fo = R[R.name == "Phil Foden"].iloc[0]
    ax.annotate(f"Gündoğan  {top.npg90:.2f}\n{int(top.npg)} non-penalty goals", (top.npg90, ys[-1]), xytext=(-8, 34), textcoords="offset points",
                ha="right", family=SERIF, fontsize=10, color=ACCENT_INK, arrowprops=dict(arrowstyle="-", color=ACCENT_INK, lw=0.8))
    i_fo = list(names).index("Phil Foden")
    ax.annotate(f"Foden  {fo.npg90:.2f}", (fo.npg90, ys[i_fo]), xytext=(-6, -30), textcoords="offset points", ha="right", fontsize=9.2, color=INK,
                arrowprops=dict(arrowstyle="-", color=INK, lw=0.6))
    med = np.median(vals); ax.axvline(med, color=MUTED, lw=0.8, ls=(0, (2, 3)))
    ax.text(med + 0.006, -0.72, f"median {med:.2f}", family=MONO, fontsize=8, color=MUTED, ha="left", va="bottom")
    ax.set_ylim(-0.78, 0.78); ax.set_yticks([]); ax.spines["left"].set_visible(False)
    ax.set_xlabel("Non-penalty goals per 90", fontsize=9.6); ax.tick_params(axis="x", labelsize=8.5)
    for l in ax.get_xticklabels(): l.set_family(MONO)
    head(fig, "2020/21 · the goalscorer", f"The best scoring rate of all {len(R)} regular midfielders",
         f"Every Premier League midfielder with {REGULAR:,}+ minutes in 2020/21, by non-penalty goals per 90")
    save(fig, "04_goalscorer_2020")


# 5 · Goals against expected goals, cumulative over both spells
def cumulative():
    g = me.goals.cumsum().values; x = me.expectedGoals.cumsum().values
    xs = np.arange(len(SEASONS))
    fig, ax = plt.subplots(figsize=(9.6, 4.0))
    ax.fill_between(xs, x, g, where=g >= x, color=ACCENT, alpha=0.14, step=None, zorder=1)
    ax.plot(xs, x, color=MUTED, lw=1.6, ls=(0, (3, 2)), marker="o", ms=4, label="Expected goals (xG)")
    ax.plot(xs, g, color=ACCENT, lw=2.4, marker="o", ms=5.5, label="Goals")
    for i, (a, b) in enumerate(zip(g, x)):
        ax.text(i, a + 1.6, f"{int(a)}", ha="center", family=MONO, fontsize=8.4, color=ACCENT_INK)
    ax.text(xs[-1] + 0.15, x[-1] - 1.4, f"{x[-1]:.1f} xG", family=MONO, fontsize=8.4, color=MUTED, va="top")
    ax.set_xticks(xs); ax.set_xticklabels([LABEL[s] for s in SEASONS], family=MONO, fontsize=8.4)
    ax.set_ylabel("Premier League goals, running total", fontsize=9.4); ax.grid(axis="y", color=RULE, lw=0.6)
    ax.legend(frameon=False, loc="upper left", fontsize=9.4)
    ax.set_xlim(-0.4, len(SEASONS) - 0.4); ax.set_ylim(0, max(g) * 1.18)
    head(fig, "Finishing", f"{int(g[-1])} goals from {x[-1]:.1f} expected, and 2020/21 beat it by the most (+{me.loc[2020, 'goals'] - me.loc[2020, 'expectedGoals']:.1f})",
         "Running totals of Premier League goals and Opta expected goals (penalties included in both)")
    save(fig, "05_goals_vs_expected")


# 6 · City midfielders in his first spell, non-penalty goals
def city_goals():
    c = pd.DataFrame(NUM["city_midfield_goals"]).head(8)[::-1]
    fig, ax = plt.subplots(figsize=(9.2, 3.7))
    for i, r in enumerate(c.itertuples()):
        me_ = r.name == ILKAY
        ax.plot([0, r.npg], [i, i], color=ACCENT if me_ else FAINT, lw=2.2 if me_ else 1.6, zorder=1)
        ax.scatter(r.npg, i, s=110 if me_ else 60, color=ACCENT if me_ else INK, zorder=2)
        ax.text(r.npg + 1.2, i, f"{r.npg}", va="center", family=MONO, fontsize=9, color=ACCENT_INK if me_ else INK)
        ax.text(r.npg + 4.2, i, f"in {r.minutes:,} min", va="center", family=MONO, fontsize=7.6, color=MUTED)
    ax.set_yticks(range(len(c))); ax.set_yticklabels(c.name, fontsize=10)
    for l in ax.get_yticklabels():
        if l.get_text() == ILKAY: l.set_color(ACCENT_INK)
    ax.set_xticks([]); ax.spines["bottom"].set_visible(False); ax.set_xlim(0, c.npg.max() * 1.35)
    head(fig, "In context", "Only De Bruyne scored more from City's midfield",
         "Non-penalty Premier League goals for Manchester City, 2016/17 to 2022/23; players listed as midfielders, 3,000+ minutes")
    save(fig, "06_city_midfield_goals")


# 7 · The constant: pass accuracy and passes in the opposition half, rank every season
def constant():
    lab = [LABEL[s] for s in SEASONS if LABEL[s] in NUM["pass_accuracy_rank"]]
    pa = [NUM["pass_accuracy_rank"][l][0] for l in lab]; oh = [NUM["opp_half_rank"][l][0] for l in lab]; n = [NUM["pass_accuracy_rank"][l][1] for l in lab]
    xs = np.arange(len(lab))
    fig, ax = plt.subplots(figsize=(9.6, 3.6))
    ax.axhspan(0.5, 10.5, color=RULE, alpha=0.45, zorder=0)
    ax.text(len(lab) - 0.45, 10.2, "top 10", ha="right", family=MONO, fontsize=8, color=MUTED)
    ax.plot(xs, pa, color=INK, lw=1.8, marker="o", ms=6, label="Pass accuracy", zorder=3)
    ax.plot(xs, oh, color=ACCENT, lw=1.8, marker="s", ms=6, label="Completed passes in the opposition half, per 90", zorder=3)
    for i in xs:   # the better-ranked line gets its label above, the other below, so they never collide
        above, below = ((oh[i], ACCENT_INK), (pa[i], INK)) if oh[i] <= pa[i] else ((pa[i], INK), (oh[i], ACCENT_INK))
        ax.text(i, above[0] - 0.9, f"{above[0]}", ha="center", va="bottom", family=MONO, fontsize=8.2, color=above[1])
        ax.text(i, below[0] + 1.0, f"{below[0]}", ha="center", va="top", family=MONO, fontsize=8.2, color=below[1])
    ax.set_ylim(14, -2.2); ax.set_yticks([1, 5, 10]); ax.set_ylabel("Rank (1 = best)", fontsize=9.4)
    ax.set_xticks(xs); ax.set_xticklabels([f"{l}\nof {k}" for l, k in zip(lab, n)], family=MONO, fontsize=8.2)
    ax.legend(frameon=False, loc="lower center", ncol=2, fontsize=9.2, bbox_to_anchor=(0.5, -0.42))
    head(fig, "The constant", "Whatever the role, the passing never dropped",
         f"Rank among Premier League midfielders with {REGULAR:,}+ minutes, every regular season")
    save(fig, "07_the_constant")


if __name__ == "__main__":
    for f in (ribbon, fingerprint, stand_in_six, beeswarm, cumulative, city_goals, constant):
        f(); print("drew", f.__name__)
