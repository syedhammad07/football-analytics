"""Gündoğan at Manchester City, season by season.

Reads the Opta season files in ../data, writes ../output/season_table.csv and ../output/numbers.json
(every number quoted in the magazine), and prints them. Run from anywhere:  python analysis/seasons.py
"""
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
DATA, OUT = HERE.parent / "data", HERE.parent / "output"
OUT.mkdir(exist_ok=True)

ILKAY = "Ilkay Gündogan"
SEASONS = [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2024]          # 2023/24 was at Barcelona
LABEL = {s: f"{s}/{str(s + 1)[2:]}" for s in SEASONS}
REGULAR = 1500                                                      # minutes for a "regular" midfielder

# The role he played, the headline of each season in the magazine
ROLE = {2016: "The false start", 2017: "The comeback", 2018: "The stand-in six", 2019: "The quiet year",
        2020: "The goalscorer", 2021: "The finisher", 2022: "The captain", 2024: "The return"}
TROPHIES = {2016: [], 2017: ["League", "League Cup"], 2018: ["League", "FA Cup", "League Cup"], 2019: ["League Cup"],
            2020: ["League", "League Cup"], 2021: ["League"], 2022: ["League", "FA Cup", "Champions League"], 2024: []}


def load():
    d = pd.concat([pd.read_csv(DATA / "pl_midfielders_2010-2018.csv"), pd.read_csv(DATA / "pl_midfielders_2018-2026.csv")])
    d = d[d.season.isin(SEASONS)].copy()
    m = d.timePlayed.where(d.timePlayed > 0)
    p90 = lambda c: d[c] / m * 90
    d["npg"] = d.goals - d.penaltyGoals
    d["npg90"] = d.npg / m * 90
    d["box90"] = p90("totalTouchesInOppositionBox")
    d["cc90"] = p90("keyPassesAttemptAssists")
    d["opp90"] = p90("successfulPassesOppositionHalf")
    d["pass90"] = p90("totalPasses")
    d["pct"] = 1 - d.totalUnsuccessfulPassesExclCrossesAndCorners / d.totalPasses
    d["def90"] = (d.recoveries + d.interceptions) / m * 90
    d["rec90"] = p90("recoveries")
    d["int90"] = p90("interceptions")
    d["loss90"] = p90("totalLossesOfPossession")
    d["sh90"] = p90("totalShots")
    return d


METRICS = {"npg90": "Non-penalty goals", "box90": "Touches in the box", "cc90": "Chances created",
           "opp90": "Passes in the opposition half", "pct": "Pass accuracy", "def90": "Recoveries + interceptions"}


def main():
    d = load()
    R = d[d.timePlayed >= REGULAR].copy()
    for c in list(METRICS) + ["pass90", "loss90", "sh90"]:
        R["rank_" + c] = R.groupby("season")[c].rank(ascending=(c == "loss90"), method="min").astype(int)
        R["pctl_" + c] = R.groupby("season")[c].rank(pct=True, ascending=(c != "loss90")) * 100
    R["n"] = R.groupby("season").id.transform("size")

    me = d[d.name == ILKAY].set_index("season").sort_index()
    ranks = R[R.name == ILKAY].set_index("season")
    table = me[["appearances", "starts", "timePlayed", "goals", "penaltyGoals", "goalAssists", "expectedGoals",
                "expectedAssists", "totalShots", "npg90", "box90", "cc90", "opp90", "pass90", "pct", "def90"]].copy()
    table = table.join(ranks[[c for c in ranks if c.startswith(("rank_", "pctl_"))] + ["n"]])
    table.insert(0, "label", [LABEL[s] for s in table.index])
    table.insert(1, "role", [ROLE[s] for s in table.index])
    table.to_csv(OUT / "season_table.csv", float_format="%.3f")

    num = {"seasons": {}}
    for s, r in table.iterrows():
        e = {k: (None if pd.isna(v) else (round(float(v), 3) if isinstance(v, float) else (int(v) if hasattr(v, "item") else v)))
             for k, v in r.items()}
        e["trophies"] = TROPHIES[s]
        num["seasons"][LABEL[s]] = e

    # Career totals in the Premier League (both spells)
    num["career"] = {k: int(me[k].sum()) for k in ["appearances", "starts", "timePlayed", "goals", "penaltyGoals", "goalAssists", "totalShots"]}
    num["career"]["xg"] = round(float(me.expectedGoals.sum()), 1)
    num["career"]["xa"] = round(float(me.expectedAssists.sum()), 1)
    num["career"]["league_titles"] = sum("League" in TROPHIES[s] for s in SEASONS)

    # 2018/19: the stand-in six, against Fernandinho in the same season
    six = R[(R.season == 2018) & R.name.isin([ILKAY, "Fernandinho"])].set_index("name")
    num["six_2018"] = six[["timePlayed", "pass90", "pct", "opp90", "rec90", "int90", "loss90", "rank_pass90", "rank_pct", "rank_opp90"]].round(3).to_dict("index")

    # 2020/21: every regular midfielder's non-penalty goals per 90
    s20 = R[R.season == 2020].sort_values("npg90", ascending=False)
    num["goals_2020"] = {"n": int(len(s20)), "top": s20[["name", "team", "npg", "npg90"]].head(6).round(3).to_dict("records")}

    # City midfielders, first spell (2016/17 to 2022/23), non-penalty goals
    city = d[(d.team == "Man City") & d.season.between(2016, 2022)].groupby("name").agg(
        npg=("npg", "sum"), minutes=("timePlayed", "sum"), assists=("goalAssists", "sum"))
    city = city[city.minutes >= 3000].sort_values("npg", ascending=False)
    num["city_midfield_goals"] = city.reset_index().to_dict("records")

    # Every regular season: pass accuracy rank (1 = most accurate)
    num["pass_accuracy_rank"] = {LABEL[s]: [int(ranks.loc[s, "rank_pct"]), int(ranks.loc[s, "n"])] for s in ranks.index}
    num["opp_half_rank"] = {LABEL[s]: [int(ranks.loc[s, "rank_opp90"]), int(ranks.loc[s, "n"])] for s in ranks.index}

    # Fingerprint: percentiles for the six roles of the midfield, each regular season
    num["fingerprint"] = {LABEL[s]: {m: round(float(ranks.loc[s, "pctl_" + m]), 1) for m in METRICS} for s in ranks.index}

    (OUT / "numbers.json").write_text(json.dumps(num, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    pd.set_option("display.width", 220)
    print(table[["label", "role", "appearances", "starts", "timePlayed", "goals", "goalAssists", "expectedGoals", "npg90", "rank_npg90",
                 "rank_box90", "rank_cc90", "rank_opp90", "rank_pct", "rank_def90", "n"]].round(2).to_string())
    print(json.dumps({k: num[k] for k in ["career", "six_2018", "goals_2020", "pass_accuracy_rank", "opp_half_rank"]}, indent=1, ensure_ascii=False))
    print(city.head(8))


if __name__ == "__main__":
    main()
