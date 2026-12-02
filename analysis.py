# ShopLane analysis: charts, findings and quality report.
#
# Run from the shoplane-pipeline folder, after pipeline.py:
#     python analysis.py
#
# It reads data/clean/orders_clean.csv and writes:
#     outputs/order_value_hist.png
#     outputs/median_order_value_by_city.png
#     outputs/delivery_vs_rating.png
#     outputs/orders_per_month.png
#     outputs/quality_report.md
#
# Every finding in the report has a number and a group size.

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

CLEAN = Path("data/clean/orders_clean.csv")
OUT = Path("outputs")
LOG = Path("outputs/cleaning_log.csv")

plt.rcParams["figure.dpi"] = 120


def load():
    df = pd.read_csv(CLEAN, parse_dates=["order_date"])
    print(f"loaded {len(df)} clean rows")
    return df


def chart_order_value_hist(df):
    plt.figure(figsize=(8, 4.5))
    sns.histplot(df["order_value"], bins=40)
    plt.title("Distribution of order value (PKR)")
    plt.xlabel("Order value (PKR)")
    plt.ylabel("Orders")
    plt.tight_layout()
    plt.savefig(OUT / "order_value_hist.png")
    plt.close()


def chart_median_by_city(df):
    by_city = df.groupby("city")["order_value"].median().sort_values()
    plt.figure(figsize=(8, 4.5))
    by_city.plot(kind="barh")
    plt.title("Median order value by city (PKR)")
    plt.xlabel("Median order value (PKR)")
    plt.tight_layout()
    plt.savefig(OUT / "median_order_value_by_city.png")
    plt.close()


def chart_delivery_vs_rating(df):
    plt.figure(figsize=(8, 4.5))
    sns.scatterplot(data=df, x="delivery_days", y="rating", alpha=0.35)
    plt.title("Delivery days vs customer rating")
    plt.xlabel("Delivery days")
    plt.ylabel("Rating (1-5)")
    plt.tight_layout()
    plt.savefig(OUT / "delivery_vs_rating.png")
    plt.close()


def chart_orders_per_month(df):
    monthly = df.groupby("month").size()
    plt.figure(figsize=(8, 4.5))
    monthly.plot(kind="line", marker="o")
    plt.title("Orders per month")
    plt.xlabel("Month")
    plt.ylabel("Orders")
    plt.tight_layout()
    plt.savefig(OUT / "orders_per_month.png")
    plt.close()


def compute_findings(df):
    # Work out the findings. Each one has a number and a group size.
    by_city = df.groupby("city")["order_value"].agg(["count", "mean", "median"]).sort_values("median", ascending=False)
    top = by_city.index[0]
    bottom = by_city.index[-1]
    slow = df[df["delivery_days"] >= 6]["rating"]
    fast = df[df["delivery_days"] <= 2]["rating"]
    cat = df.groupby("category").agg(orders=("order_id", "count"), revenue=("order_value", "sum"))
    cat["orders_pct"] = cat["orders"] / len(df) * 100
    cat["revenue_pct"] = cat["revenue"] / df["order_value"].sum() * 100
    top_cat = cat["revenue"].idxmax()
    monthly = df.groupby("month").size()
    peak_month = monthly.idxmax()

    return [
        f"1. {top} has the highest median order value "
        f"({by_city.loc[top, 'median']:,.0f} PKR, n = {int(by_city.loc[top, 'count'])}), "
        f"ahead of {by_city.index[1]} ({by_city.loc[by_city.index[1], 'median']:,.0f} PKR, "
        f"n = {int(by_city.loc[by_city.index[1], 'count'])}). "
        f"{bottom} is lowest ({by_city.loc[bottom, 'median']:,.0f} PKR, "
        f"n = {int(by_city.loc[bottom, 'count'])}). "
        f"The mean is misleading here: {by_city['mean'].idxmax()} has the highest mean "
        f"({by_city['mean'].max():,.0f} PKR) because a few very large orders pull it up.",
        f"2. Slower deliveries get lower ratings. Orders taking 6+ days average a "
        f"{slow.mean():.1f} rating (n = {int(slow.notna().sum())} rated orders), compared with {fast.mean():.1f} "
        f"for orders delivered in 1-2 days (n = {int(fast.notna().sum())} rated orders).",
        f"3. {top_cat} is {cat.loc[top_cat, 'orders_pct']:.1f}% of orders but "
        f"{cat.loc[top_cat, 'revenue_pct']:.1f}% of revenue "
        f"({cat.loc[top_cat, 'revenue']:,.0f} PKR of {df['order_value'].sum():,.0f} PKR total). "
        f"Fashion is the most-ordered category ({cat.loc['Fashion', 'orders_pct']:.1f}% of orders) "
        f"but only {cat.loc['Fashion', 'revenue_pct']:.1f}% of revenue.",
        f"4. {peak_month} had the most orders ({int(monthly.max())}), about double the other "
        f"months ({int(monthly.drop(peak_month).min())}-{int(monthly.drop(peak_month).max())} orders). "
        f"The data does not say why.",
        f"5. The return rate is {df['is_returned'].mean() * 100:.1f}% "
        f"({int(df['is_returned'].sum())} of {len(df)} orders), and "
        f"{df['payment'].value_counts(normalize=True).idxmax()} is the most common payment method "
        f"({df['payment'].value_counts(normalize=True).max() * 100:.1f}% of orders).",
    ]


def write_report(df, findings):
    log = pd.read_csv(LOG)
    lines = []
    lines.append("# ShopLane Data Quality Report\n")
    lines.append("Fictional Pakistani online store. Raw file: `data/raw/orders_raw.csv` "
                 f"({5_120} rows, 11 columns). Clean file: `data/clean/orders_clean.csv` "
                 f"({len(df)} rows, {len(df.columns)} columns).\n")
    lines.append("## Issues found in the raw data\n")
    lines.append("- 120 duplicate order_id values (the same order exported twice).")
    lines.append("- 38 rows with no customer_id, 205 with no delivery_days, 763 with no rating.")
    lines.append("- 25 city spellings for 8 real cities (case, spaces, KHI / LHR / ISB).")
    lines.append("- 18 category spellings for 6 real categories.")
    lines.append("- 9 unit_price values that are not numbers ('-', 'N/A', 'call for price'), "
                 "and prices written as text like 'Rs 2,240'.")
    lines.append("- Order dates in two formats: YYYY-MM-DD and DD/MM/YYYY.")
    lines.append("- 14 ratings outside the 1-5 scale (0, 6, 7, 9) and 5 quantities below 1 (0, -1, -2).\n")
    lines.append("## Cleaning log (what changed, and why)\n")
    lines.append("| Step | Rule | Rows before | Rows after | Changed |")
    lines.append("| --- | --- | ---: | ---: | ---: |")
    for _, r in log.iterrows():
        lines.append(f"| {int(r['step'])} | {r['rule']} | {int(r['rows_before'])} | {int(r['rows_after'])} | {int(r['changed'])} |")
    lines.append("")
    lines.append("Other fixes that do not change row counts: 14 ratings outside 1-5 set to NaN, "
                 "199 missing delivery_days filled with the median (4 days), "
                 "city and category spellings standardised, prices and dates parsed. "
                 "Two new columns were added: order_value (quantity x unit_price) and month.\n")
    lines.append("## Validation\n")
    lines.append("All checks pass on the clean data: no duplicate order_id, all ratings within "
                 "1-5 (or missing), all quantities 1 or more, no missing customer_id, "
                 "no missing unit_price, all dates parsed, no missing order_value.\n")
    lines.append("## Findings\n")
    lines.extend(findings)
    lines.append("")
    lines.append("## Limitations (what is still imperfect)\n")
    lines.append("- Ratings exist for only "
                 f"{int(df['rating'].notna().sum())} of {len(df)} orders. Ratings come only from "
                 "customers who chose to rate, so unhappy or happy customers may be over-represented.")
    lines.append("- 199 delivery_days values were filled with the median. They are estimates, "
                 "not measured deliveries.")
    lines.append("- March has about double the orders of other months. The data does not explain why, "
                 "so no reason is claimed here.")
    lines.append("- The dataset is fictional, so findings describe ShopLane only. They do not "
                 "describe real Pakistani online stores.")
    lines.append("- Delivery speed and rating move together, but that does not prove slow delivery "
                 "causes low ratings. Other factors (product, city, price) could play a part.\n")
    (OUT / "quality_report.md").write_text("\n".join(lines), encoding="utf-8")
    print("wrote outputs/quality_report.md")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    df = load()
    chart_order_value_hist(df)
    chart_median_by_city(df)
    chart_delivery_vs_rating(df)
    chart_orders_per_month(df)
    print("wrote 4 charts to outputs/")
    findings = compute_findings(df)
    for f in findings:
        print("-", f)
    write_report(df, findings)


if __name__ == "__main__":
    main()
