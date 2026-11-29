# The Quiet Captain: Ilkay Gündoğan at Manchester City, season by season

A magazine-style portrait of Ilkay Gündoğan's eight Premier League seasons at City, one role per season: the false start, the comeback, the stand-in six, the quiet year, the goalscorer, the finisher, the captain and the return. Each season comes with its numbers against every regular Premier League midfielder, and a chart.

> Part of [**football-analytics**](../../README.md) › [**Players**](../README.md) · Author: **Hammad** · Python · pandas · matplotlib · WeasyPrint (HTML/CSS → PDF)

**📰 [Read the issue (PDF)](output/The_Quiet_Captain_Gundogan.pdf)** · Issue 04 of the player portraits, after [Yaya Touré](../Yaya-Toure-Man-City/), [David Silva](../David-Silva-Man-City/) and [Christian Eriksen](../Christian-Eriksen-Spurs/)

![Every season a different job](output/charts/01_career_ribbon.png)

## The eight seasons

| Season | Role | League games | Goals / assists | The number |
| --- | --- | --- | --- | --- |
| 2016/17 | The false start | 10 | 3 / 1 | Cruciate ligament injury against Watford in December |
| 2017/18 | The comeback | 30 (15 starts) | 4 / 1 | 3rd of 92 midfielders for pass accuracy |
| 2018/19 | The stand-in six | 31 | 6 / 3 | 1st of 87 for passes in the opposition half, covering for Fernandinho |
| 2019/20 | The quiet year | 31 | 2 / 1 | 87 passes per 90, 2nd of 83 |
| 2020/21 | The goalscorer | 28 | 13 / 2 | Best non-penalty goals per 90 of all 87 regular midfielders; PFA Team of the Year |
| 2021/22 | The finisher | 27 | 8 / 4 | Two goals in five minutes as a sub to win the title against Villa |
| 2022/23 | The captain | 31 | 8 / 4 | Fastest goal in FA Cup final history (12 seconds); captain of the Treble |
| 2024/25 | The return | 33 | 1 / 6 | Still 2nd of 83 for passes in the opposition half |

**The constant:** top 8 for pass accuracy and top 7 for passes completed in the opposition half in every regular season. **In context:** only De Bruyne scored more non-penalty league goals from City's midfield in 2016/17 to 2022/23 (41 to De Bruyne's 53).

## Charts

| | |
| --- | --- |
| [![Ribbon](output/charts/01_career_ribbon.png)](output/charts/01_career_ribbon.svg) | [![Fingerprint](output/charts/02_role_fingerprint.png)](output/charts/02_role_fingerprint.svg) |
| **1 ·** Every season a different job | **2 ·** The role fingerprint |
| [![Stand-in six](output/charts/03_stand_in_six.png)](output/charts/03_stand_in_six.svg) | [![Goalscorer](output/charts/04_goalscorer_2020.png)](output/charts/04_goalscorer_2020.svg) |
| **3 ·** 2018/19: the stand-in six, against Fernandinho | **4 ·** 2020/21: the best scoring rate of 87 midfielders |
| [![Goals vs xG](output/charts/05_goals_vs_expected.png)](output/charts/05_goals_vs_expected.svg) | [![City midfield goals](output/charts/06_city_midfield_goals.png)](output/charts/06_city_midfield_goals.svg) |
| **5 ·** Goals against expected goals, both spells | **6 ·** City's midfield goalscorers, first spell |
| [![The constant](output/charts/07_the_constant.png)](output/charts/07_the_constant.svg) | |
| **7 ·** The constant: passing rank every season | |

## Method

- **Data:** Opta season stats for every player listed as a midfielder in a Premier League squad, 2016/17 to 2024/25, from the public stats API behind premierleague.com ([`data/`](data/)). 2023/24 is missing because he was at Barcelona.
- **Comparisons:** each season, per 90 minutes, against midfielders with 1,500+ minutes (82 to 92 players a season). Wide forwards listed as forwards aren't in the pool.
- **Facts and quotes:** trophies, awards, match details and quotes are linked to their sources on the last page of the issue; quotes are kept short.

## How to run

From this folder (Python with pandas, matplotlib and weasyprint):

```bash
python analysis/seasons.py      # season table + every number → output/season_table.csv, output/numbers.json
python analysis/charts.py       # seven charts → output/charts/*.svg (and .png for this README)
python magazine/build.py        # magazine/issue.html + magazine.css → output/The_Quiet_Captain_Gundogan.pdf
```

## Folder structure

```
Ilkay-Gundogan-Man-City/
├── README.md
├── analysis/
│   ├── seasons.py          ← loads the Opta files, ranks every season, writes numbers.json
│   └── charts.py           ← the seven magazine charts (SVG)
├── magazine/
│   ├── issue.html          ← the issue: cover, opening, eight seasons, closing, sources
│   ├── magazine.css        ← pale sky-blue paper, DM Serif Display, Spectral and IBM Plex Mono (fonts/ — SIL Open Font License)
│   └── build.py            ← HTML → PDF with WeasyPrint
├── data/                   ← Opta season stats and PFA Team of the Year
└── output/
    ├── The_Quiet_Captain_Gundogan.pdf
    ├── season_table.csv, numbers.json
    └── charts/
```
