"""Day 10 demo — intentional corruption (Q1): passenger_count = 99 on 10 rows."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "taxi_reference.csv"
OUT = ROOT / "data" / "taxi_corrupted.csv"


def main() -> None:
    df = pd.read_csv(SRC)
    df.loc[:9, "passenger_count"] = 99
    df.to_csv(OUT, index=False)
    print(f"Wrote {OUT}")
    print("passenger_count value counts (top):")
    print(df["passenger_count"].value_counts().head())


if __name__ == "__main__":
    main()
