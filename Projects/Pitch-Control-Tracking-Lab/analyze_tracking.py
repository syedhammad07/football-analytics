"""25 Hz Football Tracking Data Pipeline (Metrica Sports Sample Game 2).

What this script does (clean, readable, leak-free):
1. Downloads real 25 Hz optical tracking data (Home, Away, Events) from Metrica's public GitHub repo.
2. Converts normalized [0, 1] coordinates into real FIFA pitch meters (105m x 68m).
3. Computes raw vs. cleaned player velocities & accelerations:
   - Clips optical tracking teleport glitches (> 11.5 m/s = 41.4 km/h)
   - Applies a 7-frame Savitzky-Golay filter (standard tracking-data smoothing)
4. Calculates a 90-minute Physical & Sprint Load Leaderboard for every player:
   - Total Distance (km), High-Speed Running (5.5-7.0 m/s), Sprinting (>7.0 m/s),
     Peak Speed (km/h), High-Intensity Accelerations (>3.0 m/s^2) & Decelerations (<-3.0 m/s^2).
5. Extracts every GOAL sequence (14 seconds leading up to the shot) for live Pitch Control replay
   and exports `tracking_bundle.json` for the interactive browser studio.
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import requests
from scipy.signal import savgol_filter

PITCH_LENGTH = 105.0  # meters
PITCH_WIDTH = 68.0    # meters
FPS = 25.0
DT = 1.0 / FPS
MAX_REALISTIC_SPEED = 11.5  # m/s (~41.4 km/h; anything above is an optical tracking glitch)

BASE_URL = "https://raw.githubusercontent.com/metrica-sports/sample-data/master/data/Sample_Game_2"
FILES = {
    "home": "Sample_Game_2_RawTrackingData_Home_Team.csv",
    "away": "Sample_Game_2_RawTrackingData_Away_Team.csv",
    "events": "Sample_Game_2_RawEventsData.csv",
}


def download_metrica_data(data_dir: Path) -> dict[str, Path]:
    """Download & cache Metrica Sample Game 2 CSVs locally."""
    data_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for key, fname in FILES.items():
        fpath = data_dir / fname
        if not fpath.exists():
            print(f"Downloading {fname}...")
            resp = requests.get(f"{BASE_URL}/{fname}", timeout=60)
            resp.raise_for_status()
            fpath.write_bytes(resp.content)
        paths[key] = fpath
    return paths


def load_tracking_csv(csv_path: Path, team_prefix: str) -> tuple[pd.DataFrame, list[str]]:
    """Parse Metrica's 3-header tracking CSV into clean meter coordinates."""
    # Row 1 has jersey numbers (e.g., 11, 1, 2...), Row 2 has column labels
    header_rows = pd.read_csv(csv_path, nrows=2, header=None)
    jerseys = header_rows.iloc[1].tolist()

    df = pd.read_csv(csv_path, skiprows=2)
    # Build clean column names: Period, Frame, Time [s], Home_11_x, Home_11_y, ..., ball_x, ball_y
    new_cols = ["Period", "Frame", "Time"]
    player_ids: list[str] = []
    col_idx = 3
    while col_idx < len(df.columns) - 2:
        jersey = str(jerseys[col_idx]).strip()
        pid = f"{team_prefix}_{jersey}"
        player_ids.append(pid)
        new_cols.extend([f"{pid}_x", f"{pid}_y"])
        col_idx += 2
    new_cols.extend(["ball_x", "ball_y"])
    df.columns = new_cols[: len(df.columns)]

    # Convert [0, 1] normalized coords -> FIFA pitch meters (105m x 68m)
    for col in df.columns:
        if col.endswith("_x"):
            df[col] = pd.to_numeric(df[col], errors="coerce") * PITCH_LENGTH
        elif col.endswith("_y"):
            df[col] = pd.to_numeric(df[col], errors="coerce") * PITCH_WIDTH

    return df, player_ids


def compute_player_physical_stats(
    df: pd.DataFrame, player_ids: list[str], team_label: str
) -> tuple[list[dict], dict]:
    """Compute raw vs smoothed velocities, sprint zones, and glitch-audit metrics."""
    rows = []
    audit_sample = None

    for pid in player_ids:
        x = df[f"{pid}_x"].to_numpy(dtype=float)
        y = df[f"{pid}_y"].to_numpy(dtype=float)
        valid = ~np.isnan(x) & ~np.isnan(y)
        minutes = float(valid.sum() / FPS / 60.0)
        if minutes < 5.0:
            continue

        # Raw frame-to-frame velocity
        vx_raw = np.diff(x, prepend=x[0]) / DT
        vy_raw = np.diff(y, prepend=y[0]) / DT
        speed_raw = np.hypot(vx_raw, vy_raw)

        # Flag & clip optical tracking glitches (speed > 11.5 m/s or NaN)
        glitches = np.isnan(speed_raw) | (speed_raw > MAX_REALISTIC_SPEED)
        glitch_count = int(np.sum((~np.isnan(speed_raw)) & (speed_raw > MAX_REALISTIC_SPEED)))

        vx_clean = np.where(glitches, 0.0, vx_raw)
        vy_clean = np.where(glitches, 0.0, vy_raw)

        # Savitzky-Golay smoothing (7-frame window = 0.28s, polyorder=1)
        vx_smooth = savgol_filter(vx_clean, window_length=7, polyorder=1)
        vy_smooth = savgol_filter(vy_clean, window_length=7, polyorder=1)
        speed = np.where(valid, np.hypot(vx_smooth, vy_smooth), 0.0)
        speed = np.clip(speed, 0.0, MAX_REALISTIC_SPEED)

        # Acceleration (m/s^2)
        accel = np.diff(speed, prepend=speed[0]) / DT
        accel = np.where(valid, np.clip(accel, -8.0, 8.0), 0.0)

        # Distance per frame (meters)
        dist_step = speed * DT
        total_km = float(dist_step.sum() / 1000.0)
        hsr_m = float(dist_step[(speed >= 5.5) & (speed < 7.0)].sum())
        sprint_m = float(dist_step[speed >= 7.0].sum())
        peak_kmh = float(np.nanpercentile(speed[valid], 99.9) * 3.6)

        # Count distinct high-intensity accel (>3.0 m/s^2) and decel (<-3.0 m/s^2) bursts
        hi_accels = int(np.sum((accel[1:] > 3.0) & (accel[:-1] <= 3.0)))
        hi_decels = int(np.sum((accel[1:] < -3.0) & (accel[:-1] >= -3.0)))

        jersey = pid.split("_")[1]
        rows.append(
            {
                "player": f"{team_label} #{jersey}",
                "team": team_label,
                "minutes": round(minutes, 1),
                "distance_km": round(total_km, 2),
                "hsr_m": round(hsr_m, 0),
                "sprint_m": round(sprint_m, 0),
                "peak_kmh": round(peak_kmh, 1),
                "hi_accels": hi_accels,
                "hi_decels": hi_decels,
                "glitches_fixed": glitch_count,
            }
        )

        # Save one 20-second burst with a real sprint + noise for the Tracking Quality Audit tab
        if audit_sample is None and sprint_m > 120:
            peak_idx = int(np.argmax(speed))
            s0 = max(0, peak_idx - 250)
            s1 = min(len(speed), peak_idx + 250)
            audit_sample = {
                "player": f"{team_label} #{jersey}",
                "time_sec": [round((i - s0) / FPS, 2) for i in range(s0, s1, 2)],
                "raw_kmh": [
                    round(float(min(speed_raw[i] * 3.6, 52.0)) if not np.isnan(speed_raw[i]) else 0.0, 1)
                    for i in range(s0, s1, 2)
                ],
                "clean_kmh": [round(float(speed[i] * 3.6), 1) for i in range(s0, s1, 2)],
            }

    return rows, audit_sample or {}


def extract_goal_clips(
    home_df: pd.DataFrame,
    away_df: pd.DataFrame,
    events_df: pd.DataFrame,
    home_ids: list[str],
    away_ids: list[str],
) -> list[dict]:
    """Extract 12-second tracking clips (12.5 Hz = every 2nd frame) leading up to every Goal."""
    goals = events_df[
        (events_df["Type"] == "SHOT") & (events_df["Subtype"].astype(str).str.contains("GOAL", na=False))
    ].copy()

    clips = []
    for idx, g in enumerate(goals.itertuples(index=False), start=1):
        end_frame = int(g._4)  # Start Frame of shot event (column index 3 -> _4)
        # Safer column lookup via dict-like access:
        start_f = max(1, end_frame - int(11.0 * FPS))
        stop_f = min(len(home_df) - 1, end_frame + int(1.5 * FPS))

        sub_h = home_df[(home_df["Frame"] >= start_f) & (home_df["Frame"] <= stop_f)].iloc[::2]
        sub_a = away_df[(away_df["Frame"] >= start_f) & (away_df["Frame"] <= stop_f)].iloc[::2]

        frames_data = []
        for (_, rh), (_, ra) in zip(sub_h.iterrows(), sub_a.iterrows()):
            h_players = []
            for pid in home_ids:
                px, py = rh[f"{pid}_x"], rh[f"{pid}_y"]
                if not np.isnan(px) and not np.isnan(py):
                    h_players.append([pid.split("_")[1], round(float(px), 2), round(float(py), 2)])

            a_players = []
            for pid in away_ids:
                px, py = ra[f"{pid}_x"], ra[f"{pid}_y"]
                if not np.isnan(px) and not np.isnan(py):
                    a_players.append([pid.split("_")[1], round(float(px), 2), round(float(py), 2)])

            bx = None if np.isnan(rh["ball_x"]) else round(float(rh["ball_x"]), 2)
            by = None if np.isnan(rh["ball_y"]) else round(float(rh["ball_y"]), 2)

            frames_data.append(
                {
                    "t": round(float(rh["Time"]), 2),
                    "ball": [bx, by] if bx is not None else None,
                    "home": h_players,
                    "away": a_players,
                }
            )

        team_scored = str(g.Team)
        minute = int(float(g._5) // 60) + 1  # Start Time [s]
        clips.append(
            {
                "id": idx,
                "title": f"Goal #{idx} — {team_scored} ({minute}')",
                "team": team_scored,
                "minute": minute,
                "scorer": str(g.From),
                "fps": 12.5,
                "frames": frames_data,
            }
        )

    return clips


def run_pipeline() -> None:
    here = Path(__file__).resolve().parent
    paths = download_metrica_data(here / "data")

    print("Loading 25 Hz Home & Away tracking CSVs (this takes ~10 seconds)...")
    home_df, home_ids = load_tracking_csv(paths["home"], "Home")
    away_df, away_ids = load_tracking_csv(paths["away"], "Away")
    events_df = pd.read_csv(paths["events"])

    print(f"Loaded {len(home_df):,} frames ({len(home_df)/FPS/60:.1f} mins) at {int(FPS)} Hz.")

    home_stats, audit_sample = compute_player_physical_stats(home_df, home_ids, "Home")
    away_stats, _ = compute_player_physical_stats(away_df, away_ids, "Away")
    all_stats = sorted(home_stats + away_stats, key=lambda r: r["distance_km"], reverse=True)

    # Extract goal clips using explicit column names to avoid tuple-index fragility
    goals_mask = (events_df["Type"] == "SHOT") & (
        events_df["Subtype"].astype(str).str.contains("GOAL", na=False)
    )
    goal_rows = events_df[goals_mask]
    clips = []
    for idx, (_, row) in enumerate(goal_rows.iterrows(), start=1):
        shot_frame = int(row["Start Frame"])
        start_f = max(1, shot_frame - int(10.0 * FPS))
        stop_f = min(int(home_df["Frame"].max()), shot_frame + int(1.5 * FPS))

        sub_h = home_df[(home_df["Frame"] >= start_f) & (home_df["Frame"] <= stop_f)].iloc[::2]
        sub_a = away_df[(away_df["Frame"] >= start_f) & (away_df["Frame"] <= stop_f)].iloc[::2]

        frames_data = []
        for (_, rh), (_, ra) in zip(sub_h.iterrows(), sub_a.iterrows()):
            h_players = [
                [pid.split("_")[1], round(float(rh[f"{pid}_x"]), 2), round(float(rh[f"{pid}_y"]), 2)]
                for pid in home_ids
                if not np.isnan(rh[f"{pid}_x"]) and not np.isnan(rh[f"{pid}_y"])
            ]
            a_players = [
                [pid.split("_")[1], round(float(ra[f"{pid}_x"]), 2), round(float(ra[f"{pid}_y"]), 2)]
                for pid in away_ids
                if not np.isnan(ra[f"{pid}_x"]) and not np.isnan(ra[f"{pid}_y"])
            ]
            bx = None if np.isnan(rh["ball_x"]) else round(float(rh["ball_x"]), 2)
            by = None if np.isnan(rh["ball_y"]) else round(float(rh["ball_y"]), 2)
            frames_data.append(
                {
                    "t": round(float(rh["Time"]), 2),
                    "ball": [bx, by] if bx is not None else None,
                    "home": h_players,
                    "away": a_players,
                }
            )

        minute = int(float(row["Start Time [s]"]) // 60) + 1
        clips.append(
            {
                "id": idx,
                "title": f"Goal #{idx} — {row['Team']} ({minute}')",
                "team": str(row["Team"]),
                "minute": minute,
                "scorer": str(row["From"]),
                "fps": 12.5,
                "frames": frames_data,
            }
        )

    total_glitches = sum(r["glitches_fixed"] for r in all_stats)
    bundle = {
        "match_summary": {
            "frames": int(len(home_df)),
            "fps": int(FPS),
            "duration_min": round(len(home_df) / FPS / 60.0, 1),
            "players_tracked": len(all_stats),
            "goals_captured": len(clips),
            "glitches_removed": total_glitches,
            "home_total_km": round(sum(r["distance_km"] for r in home_stats), 1),
            "away_total_km": round(sum(r["distance_km"] for r in away_stats), 1),
        },
        "leaderboard": all_stats,
        "audit_sample": audit_sample,
        "goal_clips": clips,
    }

    out_path = here / "tracking_bundle.json"
    out_path.write_text(json.dumps(bundle, separators=(",", ":")), encoding="utf-8")

    print("\n=== Metrica Sample Game 2 Summary ===")
    print(f"Players tracked (>=5 min): {len(all_stats)} | Goals captured: {len(clips)}")
    print(f"Home Team Total Distance: {bundle['match_summary']['home_total_km']} km")
    print(f"Away Team Total Distance: {bundle['match_summary']['away_total_km']} km")
    print(f"Optical tracking glitches (>11.5 m/s) cleaned: {total_glitches:,}")
    print("\nTop 5 Distance Covered:")
    for r in all_stats[:5]:
        print(
            f"  {r['player']:10s} | {r['distance_km']:5.2f} km | HSR: {int(r['hsr_m']):4d} m "
            f"| Sprint: {int(r['sprint_m']):3d} m | Peak: {r['peak_kmh']:4.1f} km/h"
        )
    print(f"\nSaved -> {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    run_pipeline()
