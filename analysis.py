import os
import glob
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# Set clean, publication-ready styling
plt.style.use("seaborn-v0_8-whitegrid")
sns.set_palette("deep")

DATA_DIR = Path("data")
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Official UK DfT STATS19 Standard Lookup Mappings
DFT_LOOKUPS = {
    "accident_severity": {1: "Fatal", 2: "Serious", 3: "Slight", -1: "Data missing / out of range"},
    "day_of_week": {
        1: "Sunday", 2: "Monday", 3: "Tuesday", 4: "Wednesday",
        5: "Thursday", 6: "Friday", 7: "Saturday", -1: "Data missing / out of range"
    },
    "weather_conditions": {
        1: "Fine no high winds", 2: "Raining no high winds", 3: "Snowing no high winds",
        4: "Fine + high winds", 5: "Raining + high winds", 6: "Snowing + high winds",
        7: "Fog or mist", 8: "Other", 9: "Unknown", -1: "Data missing / out of range"
    },
    "road_surface_conditions": {
        1: "Dry", 2: "Wet or damp", 3: "Snow", 4: "Frost or ice",
        5: "Flood over 3cm deep", 6: "Oil or diesel", 7: "Mud",
        9: "Unknown (self reported)", -1: "Data missing / out of range"
    },
    "urban_or_rural_area": {
        1: "Urban", 2: "Rural", 3: "Unallocated", -1: "Data missing / out of range"
    },
    "light_conditions": {
        1: "Daylight", 4: "Darkness - lights lit", 5: "Darkness - lights unlit",
        6: "Darkness - no lighting", 7: "Darkness - lighting unknown",
        -1: "Data missing / out of range"
    }
}


def find_dataset() -> Path:
    csv_files = sorted(DATA_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found in '{DATA_DIR}/'. Place your DfT collision CSV inside '{DATA_DIR}/' and re-run."
        )
    # Pick the largest CSV in data/ if multiple exist
    target = max(csv_files, key=lambda p: p.stat().st_size)
    print(f"[INFO] Loaded dataset: {target} ({target.stat().st_size / (1024*1024):.2f} MB)")
    return target


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )
    # Handle DfT naming variations (collision_index vs accident_index, etc.)
    rename_map = {
        "collision_severity": "accident_severity",
        "collision_index": "accident_index",
        "collision_year": "accident_year",
    }
    df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns and v not in df.columns})
    return df


def decode_column(df: pd.DataFrame, col: str) -> pd.Series:
    if col not in df.columns:
        return pd.Series(dtype="object")
    mapping = DFT_LOOKUPS.get(col, {})
    numeric_series = pd.to_numeric(df[col], errors="coerce")
    # If column is numeric coded, map to labels; otherwise keep string values intact
    if numeric_series.notna().sum() > 0:
        decoded = numeric_series.map(mapping)
        return decoded.fillna(df[col].astype(str))
    return df[col].astype(str)


def run_column_audit(df: pd.DataFrame) -> pd.DataFrame:
    audit_rows = []
    for col in df.columns:
        null_count = int(df[col].isna().sum())
        minus_one_count = int((pd.to_numeric(df[col], errors="coerce") == -1).sum())
        total_missing = null_count + minus_one_count
        audit_rows.append({
            "column_name": col,
            "dtype": str(df[col].dtype),
            "non_null_count": int(df[col].notna().sum()),
            "null_count": null_count,
            "dft_minus_1_missing": minus_one_count,
            "total_missing_pct": round((total_missing / len(df)) * 100, 2),
            "unique_values": int(df[col].nunique(dropna=True)),
            "sample_values": ", ".join(map(str, df[col].dropna().unique()[:5]))
        })
    audit_df = pd.DataFrame(audit_rows)
    audit_df.to_csv(OUTPUT_DIR / "01_column_audit.csv", index=False)
    return audit_df


def generate_summary(df: pd.DataFrame, col: str, filename: str, order: list = None) -> pd.DataFrame:
    if col not in df.columns:
        print(f"[WARN] Column '{col}' not found — skipping {filename}")
        return pd.DataFrame()
    
    series = decode_column(df, col) if col in DFT_LOOKUPS else df[col].fillna("Missing")
    summary = (
        series.value_counts(dropna=False)
        .rename_axis(col)
        .reset_index(name="collision_count")
    )
    summary["percentage"] = (summary["collision_count"] / len(df) * 100).round(2)
    
    if order:
        summary[col] = pd.Categorical(summary[col], categories=order, ordered=True)
        summary = summary.sort_values(col).dropna(subset=[col])
        
    summary.to_csv(OUTPUT_DIR / filename, index=False)
    return summary


def plot_bar(summary_df: pd.DataFrame, x_col: str, title: str, xlabel: str, filename: str, rotate: int = 0):
    if summary_df.empty:
        return
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = sns.barplot(data=summary_df, x=x_col, y="collision_count", ax=ax, color="#1f4e78")
    ax.set_title(title, fontsize=14, fontweight="bold", pad=14)
    ax.set_xlabel(xlabel, fontsize=11, fontweight="bold")
    ax.set_ylabel("Number of Collisions", fontsize=11, fontweight="bold")
    if rotate:
        plt.xticks(rotation=rotate, ha="right")
    
    for bar, pct in zip(bars.patches, summary_df["percentage"]):
        height = bar.get_height()
        ax.annotate(
            f"{int(height):,}\n({pct:.1f}%)",
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center", va="bottom", fontsize=9
        )
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=300)
    plt.close()


def plot_hourly_trend(df: pd.DataFrame):
    if "time" not in df.columns:
        print("[WARN] Column 'time' not found — skipping hourly chart.")
        return
    hours = pd.to_datetime(df["time"], format="%H:%M", errors="coerce").dt.hour
    hourly = hours.value_counts().sort_index().reset_index()
    hourly.columns = ["hour", "collision_count"]
    hourly["percentage"] = (hourly["collision_count"] / len(df) * 100).round(2)
    hourly.to_csv(OUTPUT_DIR / "07_hourly_collisions.csv", index=False)

    fig, ax = plt.subplots(figsize=(11, 5))
    sns.lineplot(data=hourly, x="hour", y="collision_count", marker="o", linewidth=2.5, color="#c00000", ax=ax)
    ax.fill_between(hourly["hour"], hourly["collision_count"], color="#c00000", alpha=0.12)
    ax.set_title("UK Road Collisions by Hour of Day", fontsize=14, fontweight="bold", pad=14)
    ax.set_xlabel("Hour of Day (00:00 – 23:00)", fontsize=11, fontweight="bold")
    ax.set_ylabel("Number of Collisions", fontsize=11, fontweight="bold")
    ax.set_xticks(range(0, 24))
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "chart_hourly_collisions.png", dpi=300)
    plt.close()


def write_executive_notes(df: pd.DataFrame, dataset_path: Path, sev_df: pd.DataFrame, day_df: pd.DataFrame):
    duplicate_rows = int(df.duplicated().sum())
    id_col = "accident_index" if "accident_index" in df.columns else None
    duplicate_ids = int(df[id_col].duplicated().sum()) if id_col else "N/A"

    lines = [
        "# MR.POLURU — UK Road Safety Analysis Report",
        f"**Source File:** `{dataset_path.name}`",
        f"**Total Collision Records:** {len(df):,}",
        f"**Total Columns Audited:** {len(df.columns)}",
        f"**Exact Duplicate Rows:** {duplicate_rows:,}",
        f"**Duplicate Collision Index IDs:** {duplicate_ids}",
        "",
        "## Key Breakdown Highlights (Verified from Dataset)"
    ]

    if not sev_df.empty:
        lines.append("### 1. Collision Severity")
        for _, row in sev_df.iterrows():
            lines.append(f"- **{row['accident_severity']}**: {int(row['collision_count']):,} ({row['percentage']}%)")
        lines.append("")

    if not day_df.empty:
        top_day = day_df.sort_values("collision_count", ascending=False).iloc[0]
        lines.append("### 2. Peak Day of Week")
        lines.append(f"- Highest collision day: **{top_day['day_of_week']}** ({int(top_day['collision_count']):,} collisions, {top_day['percentage']}%)\n")

    lines.append("## Output Files Generated")
    lines.append("- `01_column_audit.csv` — Schema, missingness (`NaN` and DfT `-1` codes), and cardinality")
    lines.append("- `02_severity_summary.csv` & `chart_severity.png`")
    lines.append("- `03_weekday_summary.csv` & `chart_weekday.png`")
    lines.append("- `04_weather_summary.csv`")
    lines.append("- `05_road_surface_summary.csv`")
    lines.append("- `06_speed_limit_summary.csv` & `chart_speed_limit.png`")
    lines.append("- `07_urban_rural_summary.csv`")
    lines.append("- `07_hourly_collisions.csv` & `chart_hourly_collisions.png`")

    report_path = OUTPUT_DIR / "ANALYSIS_NOTES.md"
    report_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"[INFO] Executive notes written to {report_path}")


def main():
    dataset_path = find_dataset()
    df = pd.read_csv(dataset_path, low_memory=False)
    df = normalize_columns(df)

    print("[INFO] Running column & data quality audit...")
    run_column_audit(df)

    print("[INFO] Generating decoded statistical summaries & charts...")
    sev_df = generate_summary(df, "accident_severity", "02_severity_summary.csv", order=["Fatal", "Serious", "Slight"])
    plot_bar(sev_df, "accident_severity", "Collisions by Severity", "Severity", "chart_severity.png")

    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    day_df = generate_summary(df, "day_of_week", "03_weekday_summary.csv", order=weekday_order)
    plot_bar(day_df, "day_of_week", "Collisions by Day of Week", "Day of Week", "chart_weekday.png", rotate=20)

    generate_summary(df, "weather_conditions", "04_weather_summary.csv")
    generate_summary(df, "road_surface_conditions", "05_road_surface_summary.csv")

    speed_df = generate_summary(df, "speed_limit", "06_speed_limit_summary.csv")
    if not speed_df.empty:
        speed_df["speed_num"] = pd.to_numeric(speed_df["speed_limit"], errors="coerce")
        speed_df = speed_df.sort_values("speed_num").drop(columns=["speed_num"])
        speed_df.to_csv(OUTPUT_DIR / "06_speed_limit_summary.csv", index=False)
        plot_bar(speed_df, "speed_limit", "Collisions by Speed Limit (mph)", "Speed Limit (mph)", "chart_speed_limit.png")

    generate_summary(df, "urban_or_rural_area", "07_urban_rural_summary.csv")
    plot_hourly_trend(df)

    write_executive_notes(df, dataset_path, sev_df, day_df)
    print("[SUCCESS] Pipeline completed. All deliverables saved inside 'outputs/'.")


if __name__ == "__main__":
    main()
