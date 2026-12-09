# How the Metrics Work (Methodology)

A plain breakdown of the formulas, coordinate rules, and limits behind PitchScope's numbers.

---

## 1. Ground rules

- **No made-up numbers.** Every stat comes from real match events, shots, or Transfermarkt records.
- **No mixing xG models.** StatsBomb xG and Understat xG are never summed together in the same season total.
- **Missing stats stay missing.** For example, StatsBomb Open Data gives pre-shot xG rather than true Post-Shot xG (`PSxG`), so goalkeeper `PSxG` is marked unavailable instead of approximated.
- **Math first, text second.** All calculations run deterministically in Python (`backend/app/analytics/`). Reports only summarize numbers that were already computed.

---

## 2. Pitch coordinates

Every coordinate is converted to a standard **$105\text{ m} \times 68\text{ m}$** pitch attacking left-to-right ($x = 0$ own goal line, $x = 105$ opponent goal line):

- **StatsBomb (`120 × 80` yards):** $x = (x_{\text{sb}} / 120) \times 105$, $y = (y_{\text{sb}} / 80) \times 68$
- **Understat (`0..1`):** $x = x_{\text{us}} \times 105$, $y = (1 - y_{\text{us}}) \times 68$

Tactical zones used in Spatial Events:
- **5 Width Lanes:** Left Wing `[0, 13.84]`, Left Half-Space `[13.84, 24.84]`, Central `[24.84, 43.16]`, Right Half-Space `[43.16, 54.16]`, Right Wing `[54.16, 68.0]`.
- **Zone 14:** Central space right outside the box ($x \in [70.0, 88.5]\text{ m},\; y \in [20.16, 47.84]\text{ m}$).
- **Shooting heatmaps:** 2D Gaussian KDE over actual shot locations (shot distribution only, not player movement).

---

## 3. Expected Threat (`xT`)

Uses Karun Singh's **$12 \times 8$ Expected Threat grid** (`backend/app/analytics/tactical.py`). For every completed pass or progressive carry from $(x_1, y_1)$ to $(x_2, y_2)$:

$$\Delta xT = xT(x_2, y_2) - xT(x_1, y_1)$$

- Positive $\Delta xT$ values are summed into **Pass xT**, **Carry xT**, and **Total xT Added** (and normalized per 90).
- **Net xT** (including backward passes) is shown right next to it for transparency.

---

## 4. Possession-Adjusted (`PAdj`) defending

Defenders on teams with 65% possession get far fewer chances to tackle than defenders on teams with 35% possession. To compare them fairly (`backend/app/analytics/context_adjusted.py`), each match's team possession is estimated from its pass share:

$$p_m = \frac{\text{Team Attempted Passes}_m}{\text{Total Match Attempted Passes}_m}$$

Defensive actions in that match (`tackles`, `tackles_won`, `interceptions`, `pressures`, `clearances`, `ball_recoveries`) are multiplied by StatsBomb's sigmoid factor:

$$M(p_m) = \frac{2}{1 + e^{-10(p_m - 0.5)}}$$

- At 50% possession, $M = 1.00\times$.
- Above 50% possession, defensive numbers scale up (capped smoothly below $2\times$); below 50%, they scale down.
- Adjusted match totals are summed across the season and divided by minutes played to get **PAdj / 90**.

---

## 5. Game-state splits (`Drawing` / `Leading` / `Trailing`)

For every match, the scoreline is rebuilt minute-by-minute from recorded goal shots. Each shot and pitch event is tagged with the score state **right before** that action happened (so a goal scored at `0–0` counts under `Drawing`, not `Leading`).

Per-90 rates are only shown when a player has at least **25 estimated minutes** in that score state, so tiny 5-minute samples don't produce silly numbers. Matches with unshot own goals or partial sub appearances are noted in the UI.

---

## 6. Percentiles, K-Means roles & player similarity

- Players are grouped into **8 positions** (`GK`, `CB`, `FB`, `CDM`, `CM`, `CAM`, `W`, `ST`) and ranked against same-position peers who meet minimum minutes.
- **Playing-style groups** (`backend/app/analytics/scouting_ml.py`) standardize per-90 features to $z$-scores, run K-Means clustering (`scipy.cluster.vq.kmeans2`), and report the mean **Silhouette score**.
- **Similar players** are found via **Cosine Similarity** between standardized feature vectors.

---

## 7. Known limits

- **On-ball data only:** Open event data doesn't include 25 Hz off-ball tracking, so decoy runs and off-ball pressing shape aren't directly measured.
- **Pass share vs clock possession:** Team pass share tracks possession closely, though extreme direct-play matches can differ slightly from stop-watch possession.
- **Cross-era comparisons:** Comparing 2003/04 Premier League players to 2023/24 Bundesliga players doesn't apply an era adjustment; the competition and season are always displayed alongside the numbers.
