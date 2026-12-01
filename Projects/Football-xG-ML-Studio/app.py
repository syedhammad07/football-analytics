"""Colorful, Informative Football xG ML Dashboard & Shot Simulator."""

from __future__ import annotations

from pathlib import Path
import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from mplsoccer import VerticalPitch

from train_xg import FEATURE_COLS, compute_shot_geometry

st.set_page_config(page_title="Football xG ML Studio", page_icon="⚽", layout="wide")

st.markdown(
    """
    <style>
    .xg-banner {
        background: linear-gradient(135deg, #0f2027 0%, #203a43 50%, #2c5364 100%);
        padding: 1.0rem 1.4rem;
        border-radius: 14px;
        border-left: 6px solid #00f5d4;
        margin-bottom: 1.0rem;
        color: white;
    }
    .xg-banner h1 { margin: 0; font-size: 1.75rem; color: #ffffff; }
    .xg-banner p { margin: 0.25rem 0 0 0; color: #c8f7f0; font-size: 0.95rem; }
    .chance-badge {
        display: inline-block;
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        font-weight: 700;
        font-size: 0.92rem;
        margin-top: 0.35rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

MODEL_PATH = Path("xg_model.joblib")
if not MODEL_PATH.exists():
    st.error("Model file `xg_model.joblib` not found! Run `python train_xg.py` first.")
    st.stop()

bundle = joblib.load(MODEL_PATH)
model = bundle["model"]
model_name = bundle["model_name"]
metrics_df: pd.DataFrame = bundle["metrics_df"]
feature_impact_df: pd.DataFrame = bundle["feature_impact_df"]
cal = bundle["calibration"]
test_shots: pd.DataFrame = bundle["test_shots"]
all_shots: pd.DataFrame = bundle.get("all_shots", test_shots)
ds = bundle["dataset_summary"]

st.markdown(
    f"""
    <div class="xg-banner">
        <h1>⚽ Football Expected Goals (xG) ML Studio</h1>
        <p>Trained from scratch on <b>{ds['n_shots']:,} World Cup 2022 non-penalty shots</b> ({ds['n_matches']} matches) •
        Spatial Freeze-Frame Features • Active Model: <b>{model_name}</b></p>
    </div>
    """,
    unsafe_allow_html=True,
)


def chance_tier(xg: float) -> tuple[str, str]:
    if xg >= 0.35:
        return "🔥 Big Chance (High Quality)", "#ff4d6d"
    if xg >= 0.15:
        return "⚡ Good Scoring Opportunity", "#ffb703"
    if xg >= 0.06:
        return "🎯 Moderate / Half-Chance", "#00bbf9"
    return "❄️ Low-Probability / Speculative", "#9b5de5"


@st.cache_data
def build_xg_surface(
    _model,
    defenders: int,
    gk_dist: float,
    is_header: int,
    under_pressure: int,
    is_first_time: int,
    is_open_play: int,
    is_counter: int,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Compute a 2D grid of xG probabilities across the attacking half for the pitch heatmap."""
    gx = np.linspace(80.0, 119.5, 42)
    gy = np.linspace(4.0, 76.0, 42)
    XX, YY = np.meshgrid(gx, gy)
    dist, ang = compute_shot_geometry(XX.ravel(), YY.ravel())
    grid_df = pd.DataFrame(
        {
            "distance_to_goal": dist,
            "shot_angle_deg": ang,
            "defenders_in_triangle": defenders,
            "gk_distance_to_goal": gk_dist,
            "is_header": is_header,
            "under_pressure": under_pressure,
            "is_first_time": is_first_time,
            "is_open_play": is_open_play,
            "is_counter_attack": is_counter,
        }
    )[FEATURE_COLS]
    ZZ = _model.predict_proba(grid_df)[:, 1].reshape(XX.shape)
    return XX, YY, ZZ


tab_sim, tab_eval, tab_explore = st.tabs(
    ["🎯 Interactive Shot Simulator", "📊 Model Benchmark & Calibration", "🏆 World Cup Shot Explorer"]
)

# ==================== TAB 1: SHOT SIMULATOR ====================
with tab_sim:
    col_ctrl, col_viz = st.columns([1, 1.35])

    with col_ctrl:
        st.subheader("1. Shot Location & Traffic")
        x = st.slider("Pitch X (120 = Goal Line, 102 = Box Edge)", 80.0, 119.0, 109.0, 0.5)
        y = st.slider("Pitch Y (40 = Center of Goal)", 8.0, 72.0, 40.0, 0.5)
        defenders = st.slider("Defenders Blocking Shot Triangle", 0, 5, 1, 1)
        gk_dist = st.slider("Goalkeeper Distance Off Goal Line (yards)", 0.5, 14.0, 3.0, 0.5)

        st.subheader("2. Shot Context")
        c_a, c_b = st.columns(2)
        with c_a:
            body_part = st.radio("Body Part", ["Foot", "Header"], horizontal=True)
            under_pressure = st.checkbox("Under Pressure", value=False)
            first_time = st.checkbox("First-Time Shot", value=False)
        with c_b:
            open_play = st.checkbox("Open Play", value=True)
            counter_attack = st.checkbox("Counter-Attack", value=False)
            show_heatmap = st.checkbox("Show xG Pitch Heatmap", value=True)

        dist_arr, ang_arr = compute_shot_geometry(np.array([x]), np.array([y]))
        distance, angle = float(dist_arr[0]), float(ang_arr[0])

        shot_df = pd.DataFrame(
            [
                {
                    "distance_to_goal": distance,
                    "shot_angle_deg": angle,
                    "defenders_in_triangle": defenders,
                    "gk_distance_to_goal": gk_dist,
                    "is_header": int(body_part == "Header"),
                    "under_pressure": int(under_pressure),
                    "is_first_time": int(first_time),
                    "is_open_play": int(open_play),
                    "is_counter_attack": int(counter_attack),
                }
            ]
        )[FEATURE_COLS]

        xg_pred = float(model.predict_proba(shot_df)[0, 1])
        label, badge_color = chance_tier(xg_pred)

        st.divider()
        m1, m2, m3 = st.columns(3)
        m1.metric("Predicted xG", f"{xg_pred:.3f}")
        m2.metric("Goal Odds", f"{xg_pred * 100:.1f}%")
        m3.metric("Dist / Angle", f"{distance:.1f} yd | {angle:.1f}°")
        st.markdown(
            f'<span class="chance-badge" style="background:{badge_color}; color:#111;">{label}</span>',
            unsafe_allow_html=True,
        )

        st.caption(
            f"**Summary:** {distance:.1f} yds from goal • {angle:.1f}° visible goal mouth • "
            f"{defenders} defender(s) in lane • GK {gk_dist:.1f} yds off line."
        )

    with col_viz:
        pitch = VerticalPitch(
            pitch_type="statsbomb",
            half=True,
            pitch_color="#0b132b",
            line_color="#a9bcd0",
            linewidth=1.5,
        )
        fig, ax = pitch.draw(figsize=(6.8, 6.0))

        if show_heatmap:
            XX, YY, ZZ = build_xg_surface(
                model,
                defenders,
                gk_dist,
                int(body_part == "Header"),
                int(under_pressure),
                int(first_time),
                int(open_play),
                int(counter_attack),
            )
            cf = ax.contourf(YY, XX, ZZ, levels=16, cmap="turbo", alpha=0.36, zorder=2)
            cbar = fig.colorbar(cf, ax=ax, fraction=0.032, pad=0.02)
            cbar.set_label("Expected Goals (xG)", color="white")
            cbar.ax.yaxis.set_tick_params(color="white")
            plt.setp(plt.getp(cbar.ax.axes, "yticklabels"), color="white")

        # Shaded shot triangle to both goalposts + center trajectory line
        ax.fill([y, 36, 44], [x, 120, 120], color="#00f5d4", alpha=0.16, zorder=3)
        pitch.lines(x, y, 120, 36, color="#00f5d4", lw=1.6, ls="--", ax=ax, zorder=4)
        pitch.lines(x, y, 120, 44, color="#00f5d4", lw=1.6, ls="--", ax=ax, zorder=4)
        pitch.lines(x, y, 120, 40, color="white", lw=1.0, ls=":", alpha=0.6, ax=ax, zorder=4)

        # Goalkeeper marker (gold diamond)
        gk_x = 120.0 - min(gk_dist, max(distance - 1.5, 0.5)) * ((120.0 - x) / max(distance, 0.1))
        gk_y = 40.0 + min(gk_dist, max(distance - 1.5, 0.5)) * ((y - 40.0) / max(distance, 0.1))
        pitch.scatter(
            gk_x, gk_y, s=170, marker="D", color="#ffd166", edgecolors="black", lw=1.4,
            zorder=6, ax=ax, label="Goalkeeper"
        )

        # Defenders spaced cleanly inside the shot triangle (never overlapping shooter)
        if defenders > 0:
            for i in range(defenders):
                frac = 0.28 + 0.48 * ((i + 0.5) / defenders)
                dx_p = x + frac * (120.0 - x)
                lateral_offset = ((i % 2) * 2 - 1) * (0.9 + 0.35 * (i // 2))
                dy_p = np.clip(y + frac * (40.0 - y) + lateral_offset, 34.0, 46.0)
                pitch.scatter(
                    dx_p, dy_p, s=120, marker="s", color="#ff9f1c", edgecolors="white", lw=1.1,
                    zorder=6, ax=ax, label="Defender" if i == 0 else None
                )

        # Crisp hollow target ring + small white ball dot (never covers the ball or sightlines!)
        pitch.scatter(
            x, y, s=360, facecolors="none", edgecolors=badge_color, linewidth=2.6,
            zorder=7, ax=ax, label="Shot Zone"
        )
        pitch.scatter(
            x, y, s=55, color="white", edgecolors="#111111", linewidth=1.2,
            zorder=8, ax=ax, label="Ball"
        )

        # Offset callout label beside shot
        label_y = y + 5.5 if y < 60 else y - 14.0
        label_x = max(x - 4.0, 82.0)
        ax.text(
            label_y,
            label_x,
            f"xG: {xg_pred:.3f}\n{distance:.1f} yd | {angle:.1f}°",
            color="white",
            fontsize=9.5,
            fontweight="bold",
            bbox={"boxstyle": "round,pad=0.35", "facecolor": "#1c2541", "edgecolor": badge_color, "alpha": 0.92},
            zorder=9,
        )

        # On-pitch Context HUD showing every active factor so nothing is hidden!
        hud_lines = [
            f"Body: {body_part}",
            f"Pressure: {'YES' if under_pressure else 'NO'}",
            f"First-Time: {'YES' if first_time else 'NO'}",
            f"Play: {'Open Play' if open_play else 'Set Piece'}",
            f"Counter: {'YES' if counter_attack else 'NO'}",
        ]
        ax.text(
            77.5,
            62.5,
            "\n".join(hud_lines),
            color="#e0fbfc",
            fontsize=8.5,
            ha="right",
            va="bottom",
            bbox={"boxstyle": "round,pad=0.4", "facecolor": "#111b33", "edgecolor": "#00f5d4", "alpha": 0.88},
            zorder=9,
        )

        ax.legend(loc="lower left", fontsize=8.5, facecolor="#1c2541", edgecolor="#a9bcd0", labelcolor="white")
        ax.set_title(f"Live Shot Map — Predicted xG = {xg_pred:.3f}", color="white", fontsize=12.5, pad=8)
        fig.patch.set_facecolor("#0b132b")
        st.pyplot(fig)
        plt.close(fig)

# ==================== TAB 2: BENCHMARK & CALIBRATION (COMPACT + EXPLAINED) ====================
with tab_eval:
    st.subheader("Held-Out Match Validation (Zero Match Leakage via GroupShuffleSplit)")
    st.dataframe(metrics_df, use_container_width=True, hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**1. Model Comparison**")
        fig_m, axes = plt.subplots(1, 2, figsize=(6.2, 2.8))
        colors = ["#00bbf9", "#9b5de5", "#00f5d4"]
        short_names = ["LogReg", "GBM", "StatsBomb"]
        axes[0].bar(short_names, metrics_df["ROC-AUC"], color=colors)
        axes[0].set_ylim(0.65, 0.92)
        axes[0].set_title("ROC-AUC (↑ Better)", fontsize=10)

        axes[1].bar(short_names, metrics_df["Brier Score"], color=colors)
        axes[1].set_ylim(0.055, 0.088)
        axes[1].set_title("Brier Score (↓ Better)", fontsize=10)
        fig_m.tight_layout()
        st.pyplot(fig_m)
        plt.close(fig_m)

    with c2:
        st.markdown("**2. Probability Calibration Curve**")
        fig_c, ax_c = plt.subplots(figsize=(5.2, 2.8))
        ax_c.plot([0, 0.55], [0, 0.55], "k--", alpha=0.6, label="Perfect")
        ax_c.plot(cal["model_pred"], cal["model_true"], "o-", color="#ff4d6d", lw=2.2, label=f"Our {model_name}")
        ax_c.plot(cal["sb_pred"], cal["sb_true"], "s--", color="#00bbf9", lw=1.8, label="StatsBomb")
        ax_c.set_xlabel("Predicted xG", fontsize=9)
        ax_c.set_ylabel("Actual Goal Rate", fontsize=9)
        ax_c.legend(fontsize=8)
        ax_c.grid(alpha=0.25)
        fig_c.tight_layout()
        st.pyplot(fig_c)
        plt.close(fig_c)

    st.markdown("**3. Feature Impact (Standardized Log-Odds Weights)**")
    fig_f, ax_f = plt.subplots(figsize=(7.6, 2.7))
    bar_colors = ["#ff4d6d" if v < 0 else "#00c49a" for v in feature_impact_df["Log-Odds Impact (Std)"]]
    ax_f.barh(feature_impact_df["Feature"], feature_impact_df["Log-Odds Impact (Std)"], color=bar_colors)
    ax_f.axvline(0, color="gray", lw=1)
    ax_f.set_xlabel("Effect on Scoring Odds (Green = Boosts xG | Red = Lowers xG)", fontsize=9)
    ax_f.tick_params(labelsize=8.5)
    ax_f.grid(axis="x", alpha=0.25)
    fig_f.tight_layout()
    st.pyplot(fig_f)
    plt.close(fig_f)

    st.info(
        "**How to Read These Validation Charts:**\n"
        "- **ROC-AUC (higher is better):** Measures how well the model ranks goals above misses (0.50 = coin flip, 1.00 = perfect).\n"
        "- **Brier Score (lower is better):** Measures mean squared probability error—rewards *honest, calibrated* xG values.\n"
        "- **Calibration Curve:** Dots close to the dashed diagonal mean when our model predicts `0.20 xG`, ~20% of those shots truly become goals.\n"
        "- **Why StatsBomb leads slightly:** Commercial xG also includes 3D shot height and full defender-body geometry beyond our 9 open-data features."
    )

# ==================== TAB 3: WORLD CUP SHOT EXPLORER (ALL WC PLAYERS!) ====================
with tab_explore:
    st.subheader("World Cup 2022 Player & Shot Explorer")

    f1, f2, f3, f4 = st.columns([1.2, 1.2, 1.3, 1.1])
    with f1:
        scope = st.radio(
            "Dataset Scope",
            ["All WC 2022 Shots (64 Matches)", "Held-Out Test Matches Only"],
            horizontal=False,
        )
    base_df = all_shots if scope.startswith("All") else test_shots

    teams = ["All Teams"] + sorted(base_df["team"].dropna().unique().tolist())
    with f2:
        selected_team = st.selectbox("Filter by Team", teams)
    with f3:
        player_query = st.text_input("Search Player (e.g., Messi, Mbappé, Giroud)", "")
    with f4:
        min_xg_filter = st.slider("Min Model xG", 0.0, 0.5, 0.0, 0.02)

    filtered = base_df[base_df["model_xg"] >= min_xg_filter].copy()
    if selected_team != "All Teams":
        filtered = filtered[filtered["team"] == selected_team]
    if player_query.strip():
        filtered = filtered[
            filtered["player"].str.contains(player_query.strip(), case=False, na=False)
        ]

    col_map, col_tbl = st.columns([1.05, 1.25])
    with col_map:
        pitch2 = VerticalPitch(pitch_type="statsbomb", half=True, pitch_color="#0b132b", line_color="#a9bcd0")
        fig2, ax2 = pitch2.draw(figsize=(6.2, 5.4))
        misses = filtered[filtered["is_goal"] == 0]
        goals = filtered[filtered["is_goal"] == 1]

        pitch2.scatter(
            misses["x"],
            misses["y"],
            s=misses["model_xg"] * 420 + 18,
            color="#00bbf9",
            alpha=0.40,
            edgecolors="white",
            lw=0.5,
            ax=ax2,
            label=f"No Goal ({len(misses)})",
        )
        pitch2.scatter(
            goals["x"],
            goals["y"],
            s=goals["model_xg"] * 580 + 75,
            marker="*",
            color="#ffd166",
            edgecolors="#ff4d6d",
            lw=0.9,
            zorder=5,
            ax=ax2,
            label=f"Goal ({len(goals)})",
        )
        ax2.legend(loc="lower left", fontsize=8.5, facecolor="#1c2541", edgecolor="#a9bcd0", labelcolor="white")
        ax2.set_title(
            f"{len(filtered)} Shots | {len(goals)} Goals vs {filtered['model_xg'].sum():.1f} Model xG",
            color="white",
            fontsize=11.5,
        )
        fig2.patch.set_facecolor("#0b132b")
        st.pyplot(fig2)
        plt.close(fig2)

    with col_tbl:
        st.markdown("**Top World Cup 2022 Players (Aggregated Non-Penalty xG Leaderboard)**")
        leaderboard = (
            filtered.groupby(["player", "team"], as_index=False)
            .agg(
                Shots=("is_goal", "count"),
                Goals=("is_goal", "sum"),
                Model_xG=("model_xg", "sum"),
                StatsBomb_xG=("shot_statsbomb_xg", "sum"),
            )
            .sort_values("Model_xG", ascending=False)
        )
        leaderboard["Model_xG"] = leaderboard["Model_xG"].round(2)
        leaderboard["StatsBomb_xG"] = leaderboard["StatsBomb_xG"].round(2)
        leaderboard["Goals - xG"] = (leaderboard["Goals"] - leaderboard["Model_xG"]).round(2)

        st.dataframe(leaderboard.head(50), use_container_width=True, hide_index=True, height=250)

        st.markdown("**Individual Shot Log (Top 100 by Model xG)**")
        shot_cols = [
            "player",
            "team",
            "minute",
            "is_goal",
            "model_xg",
            "shot_statsbomb_xg",
            "distance_to_goal",
            "defenders_in_triangle",
        ]
        st.dataframe(
            filtered[shot_cols].sort_values("model_xg", ascending=False).head(100),
            use_container_width=True,
            hide_index=True,
            height=220,
        )
