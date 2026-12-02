# Tests for the cleaning rules. Each rule is one function,
# so we can test each one on its own.
#
# Run from the shoplane-pipeline folder:
#     pytest -v

from pathlib import Path

import pandas as pd
import pytest

import pipeline


def sample_df():
    # A small test table with the same problems as the real data:
    # a duplicate order, messy city names, a bad rating and a bad quantity.
    return pd.DataFrame(
        {
            "order_id": ["1", "1", "2", "3"],
            "order_date": ["2026-03-14", "2026-03-14", "15/02/2026", "2026-03-01"],
            "customer_id": ["C1", "C1", "C2", ""],
            "city": [" lahore ", "Lahore", "KHI", "LHR"],
            "category": ["books", "Books", "Fashion", "Fashion"],
            "quantity": ["2", "2", "0", "1"],
            "unit_price": ["Rs 1,499", "1499", "N/A", "500"],
            "payment": ["Card", "Card", "Card", "Card"],
            "delivery_days": ["3", "", "4", "2"],
            "rating": ["4", "4", "9", "5"],
            "is_returned": ["False", "False", "False", "False"],
        }
    )


def test_drop_duplicate_orders():
    df = pipeline.drop_duplicate_orders(sample_df())
    assert len(df) == 3
    assert df["order_id"].tolist() == ["1", "2", "3"]


def test_standardise_city():
    df = pipeline.standardise_city(sample_df())
    assert df["city"].tolist() == ["Lahore", "Lahore", "Karachi", "Lahore"]


def test_rating_outside_range_becomes_nan():
    df = pipeline.parse_numbers(sample_df())
    df = pipeline.fix_rating(df)
    assert pd.isna(df.loc[2, "rating"])
    assert df.loc[0, "rating"] == 4.0


def test_clean_data_passes_validation():
    clean = pd.read_csv(Path(__file__).parent.parent / "data/clean/orders_clean.csv")
    assert pipeline.validate(clean) == []
