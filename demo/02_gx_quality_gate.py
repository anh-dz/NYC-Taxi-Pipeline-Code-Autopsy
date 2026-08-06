"""Day 10 demo — Great Expectations quality gate on local taxi CSV."""
from pathlib import Path

import great_expectations as gx
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV = ROOT / "data" / "taxi_reference.csv"
# Optional: point to a corrupted copy for fail demo
# CSV = ROOT / "data" / "taxi_corrupted.csv"


def main() -> None:
    df = pd.read_csv(CSV)
    context = gx.get_context(mode="ephemeral")
    data_source = context.data_sources.add_pandas("taxi_pandas")
    data_asset = data_source.add_dataframe_asset(name="taxi_df")
    batch_def = data_asset.add_batch_definition_whole_dataframe("whole_df")
    batch = batch_def.get_batch(batch_parameters={"dataframe": df})

    suite = context.suites.add(gx.ExpectationSuite(name="taxi_suite"))
    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="passenger_count", min_value=1, max_value=6
        )
    )
    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToNotBeNull(column="fare_amount")
    )
    # Sample data includes negative fares (refunds/adjustments). Allow them in
    # baseline so the gate passes; use corruption demo for intentional fails.
    suite.add_expectation(
        gx.expectations.ExpectColumnValuesToBeBetween(
            column="fare_amount", min_value=-100, max_value=5000
        )
    )

    results = batch.validate(suite)
    print("success:", results.success)
    for r in results.results:
        exp_type = r.expectation_config.type
        print(f"- {exp_type}: success={r.success}")


if __name__ == "__main__":
    main()
