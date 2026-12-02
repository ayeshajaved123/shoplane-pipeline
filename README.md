# ShopLane Data Quality and Insights Pipeline

Fictional Pakistani online store. Raw orders data goes in messy, clean data,
charts and findings come out. All steps are documented, so the work can be
checked and rerun.

## Setup (first time only)

Python 3.10 or newer is needed.

1. Make a virtual environment

```
python -m venv .venv
```

2. Activate it

```
Windows:   .venv\Scripts\activate
Mac/Linux: source .venv/bin/activate
```

3. Install the packages

```
pip install -r requirements.txt
```

## Run (in order)

1. Clean the data (raw to clean, with a cleaning log)

```
python pipeline.py
```

Expected: last line says "done: 5120 raw rows to 4948 clean rows".
New files: data/clean/orders_clean.csv and outputs/cleaning_log.csv.

2. Make the charts and the quality report

```
python analysis.py
```

Expected: "wrote 4 charts to outputs/" and the 5 findings printed.
New files: 4 PNG charts and outputs/quality_report.md.

3. Run the tests

```
pytest -v
```

Expected: 4 passed.

4. Open the dashboard (in a second terminal)

```
streamlit run app.py
```

Expected: the dashboard opens in the browser at http://localhost:8501.

To check the notebook: open notebooks/eda.ipynb in VS Code or Jupyter
and run all cells from top to bottom. The 3 charts appear inside the notebook.

To check it works the same every time: delete data/clean/ and run
python pipeline.py again. You get the same output.

## Project structure

```
data/
  raw/orders_raw.csv      # never edited, the source of truth
  clean/orders_clean.csv  # made by pipeline.py (5120 to 4948 rows)
outputs/
  cleaning_log.csv        # one row per cleaning rule
  quality_report.md       # issues, actions, findings, limitations
  *.png                   # 4 charts
pipeline.py               # extract, transform, load and validation
analysis.py               # charts, findings and quality report
app.py                    # Streamlit dashboard with filters
tests/test_pipeline.py    # pytest tests for the cleaning rules
```

## What was wrong with the raw data

- 120 duplicate order_id values; 38 rows with no customer_id.
- 25 city spellings for 8 cities; 18 category spellings for 6 categories.
- Prices as text ("Rs 2,240", "N/A", "call for price"); dates in two formats.
- 14 ratings outside 1-5; 5 quantities below 1; 763 missing ratings; 205 missing delivery_days.

## Findings (from the clean data, 4,948 orders)

1. Hyderabad has the highest median order value (4,805 PKR, n = 208). Lahore is lowest (3,870 PKR, n = 1,278).
2. Orders taking 6+ days average a 2.7 rating (n = 744 rated orders), compared with 4.3 for 1-2 day deliveries (n = 763 rated orders).
3. Electronics is 15.8% of orders but 41.8% of revenue.
4. March 2026 had the most orders (1,357), about double the other months. The data does not say why.
5. Return rate is 5.6%, and Cash on delivery is the most common payment method (54.4%).

See outputs/quality_report.md for the full report, including limitations.
