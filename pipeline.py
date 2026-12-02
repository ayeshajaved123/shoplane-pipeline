# ShopLane pipeline: clean the raw data and save a clean file.
#
# Run from the shoplane-pipeline folder:
#     python pipeline.py
#
# It reads data/raw/orders_raw.csv and writes
# data/clean/orders_clean.csv and outputs/cleaning_log.csv.
# The raw file is never changed.
# Run it again and you get the same result.

import logging
from pathlib import Path

import pandas as pd

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

RAW = Path("data/raw/orders_raw.csv")
CLEAN = Path("data/clean/orders_clean.csv")
LOG = Path("outputs/cleaning_log.csv")

CITY_FIXES = {"Khi": "Karachi", "Lhr": "Lahore", "Isb": "Islamabad"}

# One row in the log for each cleaning step.
log_rows = []


def log(step, rule, before, after):
    log_rows.append(
        {
            "step": step,
            "rule": rule,
            "rows_before": before,
            "rows_after": after,
            "changed": before - after,
        }
    )
    logging.info("%s: %d to %d rows", rule, before, after)


def extract(path):
    # Read the raw file as text, so we control every change ourselves.
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    logging.info("loaded %d rows, %d columns", len(df), len(df.columns))
    return df


def drop_duplicate_orders(df):
    # One order_id means one order. Keep the first copy.
    before = len(df)
    df = df.drop_duplicates(subset="order_id", keep="first")
    log(1, "Drop duplicate order_id", before, len(df))
    return df


def standardise_city(df):
    # One spelling for each city. Remove spaces, fix capital letters,
    # and change short forms like KHI to Karachi.
    before = len(df)
    df["city"] = df["city"].str.strip().str.title().replace(CITY_FIXES)
    log(2, "Standardise city names", before, len(df))
    return df


def standardise_category(df):
    # One spelling for each category. Same fix as city.
    before = len(df)
    df["category"] = df["category"].str.strip().str.title()
    log(3, "Standardise category names", before, len(df))
    return df


def parse_unit_price(df):
    # Prices should be numbers. Remove Rs and commas, then convert.
    # Values that cannot convert become NaN. We count them, not hide them.
    before = len(df)
    cleaned = df["unit_price"].str.replace("Rs", "", regex=False).str.replace(",", "", regex=False).str.strip()
    df["unit_price"] = pd.to_numeric(cleaned, errors="coerce")
    n_bad = int(df["unit_price"].isna().sum())
    logging.info("unit_price values that could not parse: %d (set to NaN)", n_bad)
    log(4, "Parse unit_price to number", before, len(df))
    return df


def parse_order_date(df):
    # Dates should be dates. Try 2026-03-14 first, then 15/02/2026.
    # We tell pandas the format. We never let it guess.
    before = len(df)
    iso = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(df["order_date"], format="%d/%m/%Y", errors="coerce")
    df["order_date"] = iso.fillna(dmy)
    n_bad = int(df["order_date"].isna().sum())
    logging.info("order_date values that could not parse: %d", n_bad)
    log(5, "Parse order_date (two formats)", before, len(df))
    return df


def parse_numbers(df):
    # quantity, delivery_days and rating should be numbers.
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["delivery_days"] = pd.to_numeric(df["delivery_days"], errors="coerce")
    df["rating"] = pd.to_numeric(df["rating"], errors="coerce")
    df["is_returned"] = df["is_returned"].str.strip().map({"True": True, "False": False})
    return df


def fix_rating(df):
    # Rating must be 1 to 5. Values outside that become NaN.
    # 14 ratings in the raw file are 0, 6, 7 or 9. They are impossible,
    # not unhappy customers, so we do not keep them as real ratings.
    before = len(df)
    bad = ~df["rating"].between(1, 5) & df["rating"].notna()
    n_bad = int(bad.sum())
    df.loc[bad, "rating"] = float("nan")
    logging.info("ratings outside 1-5 set to NaN: %d", n_bad)
    log(6, "Rating outside 1-5 set to NaN", before, len(df))
    return df


def drop_missing_customer(df):
    # Drop rows with no customer_id. A row without a customer
    # cannot be counted per customer, so the row is useless.
    before = len(df)
    df = df[df["customer_id"].str.strip() != ""]
    log(7, "Drop rows missing customer_id", before, len(df))
    return df


def drop_bad_quantity(df):
    # Drop rows where quantity is below 1.
    # You cannot buy 0 or -2 items. These are typing mistakes.
    before = len(df)
    df = df[df["quantity"] >= 1]
    log(8, "Drop rows with quantity below 1", before, len(df))
    return df


def drop_missing_price(df):
    # Drop rows with no usable unit_price.
    # order_value is quantity times unit_price. Without a price
    # there is no order value.
    before = len(df)
    df = df[df["unit_price"].notna()]
    log(9, "Drop rows with missing unit_price", before, len(df))
    return df


def fill_delivery_days(df):
    # Fill missing delivery_days with the median.
    # Only 205 of about 5,000 rows are missing, and a normal value
    # is fine here. We use the median, not the mean, because a few
    # very slow deliveries would pull the mean up.
    before = len(df)
    median_days = df["delivery_days"].median()
    n_missing = int(df["delivery_days"].isna().sum())
    df["delivery_days"] = df["delivery_days"].fillna(median_days)
    logging.info("delivery_days missing filled with median %.0f: %d rows", median_days, n_missing)
    log(10, "Fill missing delivery_days with median", before, len(df))
    return df


def add_derived_columns(df):
    # Add order_value and month. Both are calculated, never typed in.
    df["order_value"] = df["quantity"] * df["unit_price"]
    df["month"] = df["order_date"].dt.strftime("%Y-%m")
    return df


def transform(df):
    # Run every cleaning step, in order. Each step is one function.
    df = drop_duplicate_orders(df)
    df = standardise_city(df)
    df = standardise_category(df)
    df = parse_unit_price(df)
    df = parse_order_date(df)
    df = parse_numbers(df)
    df = fix_rating(df)
    df = drop_missing_customer(df)
    df = drop_bad_quantity(df)
    df = drop_missing_price(df)
    df = fill_delivery_days(df)
    df = add_derived_columns(df)
    return df


def validate(df):
    # Check the clean data. Returns a list of problems.
    # An empty list means the clean data passed every check.
    problems = []
    if df["order_id"].duplicated().any():
        problems.append("duplicate order_id")
    if not df["rating"].dropna().between(1, 5).all():
        problems.append("rating outside 1-5")
    if (df["quantity"] < 1).any():
        problems.append("quantity below 1")
    if df["customer_id"].str.strip().eq("").any():
        problems.append("missing customer_id")
    if df["unit_price"].isna().any():
        problems.append("missing unit_price")
    if df["order_date"].isna().any():
        problems.append("unparsed order_date")
    if df["order_value"].isna().any():
        problems.append("missing order_value")
    return problems


def load(df, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    logging.info("wrote %s (%d rows)", path, len(df))


def main():
    raw = extract(RAW)
    clean = transform(raw)
    problems = validate(clean)
    assert problems == [], f"validation failed: {problems}"
    logging.info("validation passed: no problems")
    load(clean, CLEAN)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(log_rows).to_csv(LOG, index=False)
    logging.info("wrote %s", LOG)
    logging.info("done: %d raw rows to %d clean rows", len(raw), len(clean))


if __name__ == "__main__":
    main()
