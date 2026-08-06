"""Day 10 demo — Evidently DataDriftPreset on taxi_reference vs taxi_current."""
from pathlib import Path

import pandas as pd
from evidently import Report
from evidently.presets import DataDriftPreset

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "demo" / "drift_report.html"

# Columns useful for a fast classroom demo
COLS = [
    "passenger_count",
    "trip_distance",
    "fare_amount",
    "tip_amount",
    "total_amount",
]


def main() -> None:
    reference = pd.read_csv(DATA / "taxi_reference.csv")[COLS]
    current = pd.read_csv(DATA / "taxi_current.csv")[COLS]

    report = Report([DataDriftPreset()])
    snapshot = report.run(current, reference)
    snapshot.save_html(str(OUT))
    print(f"Wrote {OUT}")
    # Print a compact summary if available
    try:
        d = snapshot.dict()
        print("snapshot keys:", list(d.keys())[:12])
    except Exception as exc:  # noqa: BLE001
        print("summary skip:", exc)


if __name__ == "__main__":
    main()
