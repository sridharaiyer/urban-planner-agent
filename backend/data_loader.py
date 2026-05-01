import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).parent.parent / "data" / "monroe_county_car_crach_2003-2015.csv"

_df: pd.DataFrame | None = None


def load_data() -> pd.DataFrame:
    global _df
    if _df is None:
        _df = pd.read_csv(DATA_PATH, encoding="latin-1")
        _df.columns = _df.columns.str.strip()
        _df["Primary Factor"] = _df["Primary Factor"].fillna("UNKNOWN")
        _df["Reported_Location"] = _df["Reported_Location"].fillna("UNKNOWN")
        _df["Hour"] = pd.to_numeric(_df["Hour"], errors="coerce").fillna(0).astype(int)
    return _df


def get_summary_stats() -> dict:
    df = load_data()
    return {
        "total_crashes": len(df),
        "year_range": f"{int(df['Year'].min())}-{int(df['Year'].max())}",
        "top_primary_factors": df["Primary Factor"].value_counts().head(10).to_dict(),
        "collision_types": df["Collision Type"].value_counts().to_dict(),
        "injury_types": df["Injury Type"].value_counts().to_dict(),
        "weekend_vs_weekday": df["Weekend?"].value_counts().to_dict(),
    }
