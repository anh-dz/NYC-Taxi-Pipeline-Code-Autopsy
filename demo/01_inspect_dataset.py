"""Day 10 demo — dataset inspection (local taxi slices)."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REF = DATA / "taxi_reference.csv"
CUR = DATA / "taxi_current.csv"


def summarize(path: Path) -> None:
    df = pd.read_csv(path)
    print(f"\n=== {path.name} ===")
    print("shape:", df.shape)
    print("columns:", df.columns.tolist())
    print("dtypes:\n", df.dtypes)
    print("nulls:\n", df.isna().sum())
    print("duplicate rows:", int(df.duplicated().sum()))
    print("passenger_count describe:\n", df["passenger_count"].describe())
    print("fare_amount describe:\n", df["fare_amount"].describe())
    print("head:\n", df.head(3))


if __name__ == "__main__":
    summarize(REF)
    summarize(CUR)
