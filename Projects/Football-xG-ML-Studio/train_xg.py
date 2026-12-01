"""Train and evaluate an upgraded Football Expected Goals (xG) ML model using StatsBomb open data.

Upgrades included:
1. Spatial Freeze-Frame features: defenders blocking the shot triangle + goalkeeper distance off line.
2. Tactical context: counter-attacks, open play, under pressure, first-time shots, headers.
3. Leak-free match-level validation (GroupShuffleSplit on match_id).
4. Saves model + calibration curve + feature coefficients + held-out test shots for the Streamlit dashboard.
"""

from __future__ import annotations

import warnings
import joblib
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from statsbombpy import sb

warnings.filterwarnings("ignore")

# StatsBomb pitch: 120 x 80 yards, goal at x=120, posts at y=36 and y=44
GOAL_X = 120.0
GOAL_Y = 40.0
GOAL_POST_LEFT = 36.0
GOAL_POST_RIGHT = 44.0

FEATURE_COLS = [
    "distance_to_goal",
    "shot_angle_deg",
    "defenders_in_triangle",
    "gk_distance_to_goal",
    "is_header",
    "under_pressure",
    "is_first_time",
    "is_open_play",
    "is_counter_attack",
]


def compute_shot_geometry(x: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Compute distance to goal center (yards) and visible goal-mouth angle (degrees)."""
    dx = np.maximum(GOAL_X - x, 0.1)
    dy = GOAL_Y - y
    distance = np.sqrt(dx**2 + dy**2)

    v1_x, v1_y = GOAL_X - x, GOAL_POST_LEFT - y
    v2_x, v2_y = GOAL_X - x, GOAL_POST_RIGHT - y
    dot = v1_x * v2_x + v1_y * v2_y
    norms = np.sqrt(v1_x**2 + v1_y**2) * np.sqrt(v2_x**2 + v2_y**2)
    cos_angle = np.clip(dot / np.maximum(norms, 1e-8), -1.0, 1.0)
    angle_deg = np.degrees(np.arccos(cos_angle))
    return distance, angle_deg


def _point_in_triangle(
    px: float, py: float, ax: float, ay: float, bx: float, by: float, cx: float, cy: float
) -> bool:
    """Barycentric test checking whether point P lies inside triangle ABC."""
    v0x, v0y = cx - ax, cy - ay
    v1x, v1y = bx - ax, by - ay
    v2x, v2y = px - ax, py - ay

    dot00 = v0x * v0x + v0y * v0y
    dot01 = v0x * v1x + v0y * v1y
    dot02 = v0x * v2x + v0y * v2y
    dot11 = v1x * v1x + v1y * v1y
    dot12 = v1x * v2x + v1y * v2y

    denom = dot00 * dot11 - dot01 * dot01
    if abs(denom) < 1e-9:
        return False
    inv = 1.0 / denom
    u = (dot11 * dot02 - dot01 * dot12) * inv
    v = (dot00 * dot12 - dot01 * dot02) * inv
    return (u >= 0) and (v >= 0) and (u + v <= 1)


def extract_freeze_frame_features(
    shot_x: float, shot_y: float, freeze_frame: object
) -> tuple[int, float]:
    """Count opponent outfield defenders inside the shot-to-goal triangle and find GK distance to goal."""
    if not isinstance(freeze_frame, list) or len(freeze_frame) == 0:
        return 1, 3.0

    defenders_in_tri = 0
    gk_dist = 3.0

    for player in freeze_frame:
        if player.get("teammate", False):
            continue
        loc = player.get("location")
        if not loc or len(loc) < 2:
            continue
        px, py = float(loc[0]), float(loc[1])
        pos_name = (player.get("position") or {}).get("name", "")

        if pos_name == "Goalkeeper":
            gk_dist = float(np.hypot(GOAL_X - px, GOAL_Y - py))
        else:
            if _point_in_triangle(
                px, py, shot_x, shot_y, GOAL_X, GOAL_POST_LEFT, GOAL_X, GOAL_POST_RIGHT
            ):
                defenders_in_tri += 1

    return defenders_in_tri, min(gk_dist, 25.0)


def load_statsbomb_shots(competition_id: int = 43, season_id: int = 106) -> pd.DataFrame:
    """Download non-penalty shots with freeze-frame spatial features from StatsBomb Open Data."""
    print(f"Loading matches (competition_id={competition_id}, season_id={season_id})...")
    matches = sb.matches(competition_id=competition_id, season_id=season_id)

    all_shots = []
    for match_id in matches["match_id"]:
        events = sb.events(match_id=match_id)
        shots = events[events["type"] == "Shot"].copy()
        if shots.empty:
            continue
        shots["match_id"] = match_id
        all_shots.append(shots)

    df = pd.concat(all_shots, ignore_index=True)
    df = df[df["shot_type"] != "Penalty"].copy()

    df["x"] = df["location"].apply(lambda loc: float(loc[0]))
    df["y"] = df["location"].apply(lambda loc: float(loc[1]))
    df["distance_to_goal"], df["shot_angle_deg"] = compute_shot_geometry(
        df["x"].to_numpy(), df["y"].to_numpy()
    )

    ff_col = df["shot_freeze_frame"] if "shot_freeze_frame" in df.columns else [None] * len(df)
    ff_results = [
        extract_freeze_frame_features(sx, sy, ff)
        for sx, sy, ff in zip(df["x"], df["y"], ff_col)
    ]
    df["defenders_in_triangle"] = [r[0] for r in ff_results]
    df["gk_distance_to_goal"] = [r[1] for r in ff_results]

    df["is_header"] = (df["shot_body_part"] == "Head").astype(int)
    df["under_pressure"] = df.get("under_pressure", False).fillna(False).astype(int)
    df["is_first_time"] = df.get("shot_first_time", False).fillna(False).astype(int)
    df["is_open_play"] = (df["shot_type"] == "Open Play").astype(int)
    df["is_counter_attack"] = (df.get("play_pattern", "") == "From Counter").astype(int)
    df["is_goal"] = (df["shot_outcome"] == "Goal").astype(int)

    meta_cols = ["match_id", "player", "team", "minute", "x", "y", "shot_statsbomb_xg", "is_goal"]
    for c in ("player", "team", "minute"):
        if c not in df.columns:
            df[c] = "Unknown"

    return df[meta_cols + FEATURE_COLS].dropna(subset=["x", "y", "shot_statsbomb_xg"] + FEATURE_COLS).reset_index(drop=True)


def train_and_evaluate() -> None:
    df = load_statsbomb_shots()
    print(f"\nLoaded {len(df)} non-penalty shots across {df['match_id'].nunique()} matches.")
    print(f"Goal conversion rate: {df['is_goal'].mean():.2%}\n")

    X = df[FEATURE_COLS]
    y = df["is_goal"]
    groups = df["match_id"]

    splitter = GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=42)
    train_idx, test_idx = next(splitter.split(X, y, groups=groups))

    X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
    y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]

    log_reg = Pipeline(
        [
            ("scaler", ColumnTransformer([("num", StandardScaler(), FEATURE_COLS)])),
            ("clf", LogisticRegression(max_iter=1000)),
        ]
    )
    gbm = HistGradientBoostingClassifier(
        max_depth=3, learning_rate=0.05, max_iter=120, random_state=42
    )

    models = {"Logistic Regression": log_reg, "Gradient Boosting": gbm}
    metrics_rows = []
    best_name = ""
    best_brier = 999.0
    best_model = None
    best_probs = None

    print("=== Validation Results (Held-Out Matches) ===")
    for name, model in models.items():
        model.fit(X_train, y_train)
        probs = model.predict_proba(X_test)[:, 1]
        auc = float(roc_auc_score(y_test, probs))
        brier = float(brier_score_loss(y_test, probs))
        metrics_rows.append({"Model": name, "ROC-AUC": round(auc, 4), "Brier Score": round(brier, 4)})
        print(f"{name:22s} | ROC-AUC: {auc:.3f} | Brier Score: {brier:.4f}")

        if brier < best_brier:
            best_brier = brier
            best_name = name
            best_model = model
            best_probs = probs

    sb_probs = df.iloc[test_idx]["shot_statsbomb_xg"].to_numpy()
    sb_auc = float(roc_auc_score(y_test, sb_probs))
    sb_brier = float(brier_score_loss(y_test, sb_probs))
    metrics_rows.append(
        {"Model": "StatsBomb Commercial xG", "ROC-AUC": round(sb_auc, 4), "Brier Score": round(sb_brier, 4)}
    )
    print(f"{'StatsBomb Benchmark':22s} | ROC-AUC: {sb_auc:.3f} | Brier Score: {sb_brier:.4f}")

    # Calibration curves for visual validation in Streamlit
    prob_true_model, prob_pred_model = calibration_curve(y_test, best_probs, n_bins=8, strategy="quantile")
    prob_true_sb, prob_pred_sb = calibration_curve(y_test, sb_probs, n_bins=8, strategy="quantile")

    # Standardized Logistic Regression coefficients (interpretable feature impact!)
    coefs = log_reg.named_steps["clf"].coef_[0]
    feature_impact = pd.DataFrame(
        {"Feature": FEATURE_COLS, "Log-Odds Impact (Std)": coefs}
    ).sort_values("Log-Odds Impact (Std)", ascending=True)

    # Save held-out test shots AND full WC 2022 shot table (tagged with Train/Test split)
    all_shots = df.copy()
    all_shots["model_xg"] = np.round(best_model.predict_proba(X)[:, 1], 4)
    all_shots["split"] = "Train"
    all_shots.iloc[test_idx, all_shots.columns.get_loc("split")] = "Test (Unseen)"

    test_shots = all_shots.iloc[test_idx].copy()

    joblib.dump(
        {
            "model": best_model,
            "model_name": best_name,
            "features": FEATURE_COLS,
            "metrics_df": pd.DataFrame(metrics_rows),
            "feature_impact_df": feature_impact,
            "calibration": {
                "model_pred": prob_pred_model,
                "model_true": prob_true_model,
                "sb_pred": prob_pred_sb,
                "sb_true": prob_true_sb,
            },
            "test_shots": test_shots,
            "all_shots": all_shots,
            "dataset_summary": {
                "n_shots": int(len(df)),
                "n_matches": int(df["match_id"].nunique()),
                "goal_rate": float(df["is_goal"].mean()),
            },
        },
        "xg_model.joblib",
    )
    print(f"\nSaved best model ({best_name}) + dashboard analytics -> xg_model.joblib")


if __name__ == "__main__":
    train_and_evaluate()
