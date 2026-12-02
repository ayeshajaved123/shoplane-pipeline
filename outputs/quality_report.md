# ShopLane Data Quality Report

Fictional Pakistani online store. Raw file: `data/raw/orders_raw.csv` (5120 rows, 11 columns). Clean file: `data/clean/orders_clean.csv` (4948 rows, 13 columns).

## Issues found in the raw data

- 120 duplicate order_id values (the same order exported twice).
- 38 rows with no customer_id, 205 with no delivery_days, 763 with no rating.
- 25 city spellings for 8 real cities (case, spaces, KHI / LHR / ISB).
- 18 category spellings for 6 real categories.
- 9 unit_price values that are not numbers ('-', 'N/A', 'call for price'), and prices written as text like 'Rs 2,240'.
- Order dates in two formats: YYYY-MM-DD and DD/MM/YYYY.
- 14 ratings outside the 1-5 scale (0, 6, 7, 9) and 5 quantities below 1 (0, -1, -2).

## Cleaning log (what changed, and why)

| Step | Rule | Rows before | Rows after | Changed |
| --- | --- | ---: | ---: | ---: |
| 1 | Drop duplicate order_id | 5120 | 5000 | 120 |
| 2 | Standardise city names | 5000 | 5000 | 0 |
| 3 | Standardise category names | 5000 | 5000 | 0 |
| 4 | Parse unit_price to number | 5000 | 5000 | 0 |
| 5 | Parse order_date (two formats) | 5000 | 5000 | 0 |
| 6 | Rating outside 1-5 set to NaN | 5000 | 5000 | 0 |
| 7 | Drop rows missing customer_id | 5000 | 4962 | 38 |
| 8 | Drop rows with quantity below 1 | 4962 | 4957 | 5 |
| 9 | Drop rows with missing unit_price | 4957 | 4948 | 9 |
| 10 | Fill missing delivery_days with median | 4948 | 4948 | 0 |

Other fixes that do not change row counts: 14 ratings outside 1-5 set to NaN, 199 missing delivery_days filled with the median (4 days), city and category spellings standardised, prices and dates parsed. Two new columns were added: order_value (quantity x unit_price) and month.

## Validation

All checks pass on the clean data: no duplicate order_id, all ratings within 1-5 (or missing), all quantities 1 or more, no missing customer_id, no missing unit_price, all dates parsed, no missing order_value.

## Findings

1. Hyderabad has the highest median order value (4,805 PKR, n = 208), ahead of Multan (4,700 PKR, n = 315). Lahore is lowest (3,870 PKR, n = 1278). The mean is misleading here: Multan has the highest mean (8,197 PKR) because a few very large orders pull it up.
2. Slower deliveries get lower ratings. Orders taking 6+ days average a 2.7 rating (n = 744 rated orders), compared with 4.3 for orders delivered in 1-2 days (n = 763 rated orders).
3. Electronics is 15.8% of orders but 41.8% of revenue (14,934,490 PKR of 35,731,970 PKR total). Fashion is the most-ordered category (23.8% of orders) but only 21.5% of revenue.
4. 2026-03 had the most orders (1357), about double the other months (686-754 orders). The data does not say why.
5. The return rate is 5.6% (277 of 4948 orders), and Cash on delivery is the most common payment method (54.4% of orders).

## Limitations (what is still imperfect)

- Ratings exist for only 4199 of 4948 orders. Ratings come only from customers who chose to rate, so unhappy or happy customers may be over-represented.
- 199 delivery_days values were filled with the median. They are estimates, not measured deliveries.
- March has about double the orders of other months. The data does not explain why, so no reason is claimed here.
- The dataset is fictional, so findings describe ShopLane only. They do not describe real Pakistani online stores.
- Delivery speed and rating move together, but that does not prove slow delivery causes low ratings. Other factors (product, city, price) could play a part.
