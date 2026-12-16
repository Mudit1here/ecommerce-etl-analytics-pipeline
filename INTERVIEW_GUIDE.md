# Mini Project 1 — Learning and Placement Interview Guide

## 1. What you built

This is a batch ETL pipeline for a fictional Indian e-commerce business. Three raw CSV files contain deliberately dirty customer, product and order data. The program reads, profiles, cleans and joins them, generates a sales fact dataset and business reports, and saves results locally. PostgreSQL and Streamlit are optional extensions. The goal is reliable, reproducible analytics, not predicting sales.

**Flow:** CSV → extract → profile → clean → validate relationships → join → derive features → save processed CSV → aggregate → charts/reports → optional database/dashboard.

## 2. Learn the code in this order

1. `src/extract.py`: `Path(__file__).resolve().parents[1]` identifies the project root independently of the terminal directory. `pd.read_csv(dtype='string')` avoids losing malformed tokens before validation. Schema checks catch wrong headers. A tuple returns three DataFrames.
2. `src/inspect_data.py`: `isna().sum()` counts nulls; `isna().mean()*100` calculates missing percentages; `duplicated().sum()` counts repeat rows after the first; `nunique()` counts distinct non-null values. The report repeats dataset-level duplicate totals per column; do not sum those repeated totals.
3. `src/clean.py`: `text()` trims strings and makes blanks null. `pd.to_numeric(errors='coerce')` turns non-numeric tokens into missing values. Age validation preserves unknown ages; price and quantity validation avoids fabricated revenue. Date parsing uses two explicit formats to avoid interpreting day/month incorrectly. `_partition()` assigns the first rejection reason and retains original row numbers. It returns accepted and rejected DataFrames without changing raw inputs.
4. `src/transform.py`: `isin()` tests foreign-key membership. Orders referencing rejected products cannot be priced and are excluded. `merge(..., validate='many_to_one')` guarantees many orders can match only one customer/product record; an accidental duplicate dimension causes an error. `pd.cut()` produces age bands; `np.select()` assigns order-size labels; `.dt` derives time features.
5. `src/analysis.py`: `groupby().agg()` summarizes data; `resample('MS')` groups dates by month start; `pct_change()` calculates month-on-month change; `rolling()` computes a moving average. A pivot table sums revenue by city and category; a cross-tab counts orders by age group and category. NumPy median and percentile support descriptive statistics and anomaly detection. Matplotlib saves charts to files.
6. `main.py`: coordinates function calls, writes outputs, reconciles accepted and rejected counts, checks uniqueness, configures logging, and handles command-line options. The `if __name__ == '__main__':` guard prevents automatic execution when imported into tests. A failure raises an error rather than reporting success.
7. `src/database.py` (optional): SQLAlchemy defines relational tables and uses a single transaction for deleting and inserting the project's snapshot. Foreign keys enforce referential integrity. Repeating the same run does not append duplicate records. PostgreSQL-specific runtime has not been verified in this environment.
8. `dashboard.py` (optional): reads the processed CSV, applies filters with boolean indexing, calculates filtered KPIs, and shows charts and downloadable data. The dashboard uses Streamlit and must be run locally before claiming it works.
9. `tests/test_pipeline.py`: tests primary/foreign keys, value validity, date parsing, outlier detection, deterministic reruns, counts and revenue, and database snapshot reruns using SQLite. Five tests passed in the build environment.

## 3. Understand the data model

- Customers: `customer_id` primary key, name, city, age.
- Products: `product_id` primary key, product name, category, catalog price.
- Orders: `order_id` primary key, customer_id and product_id foreign keys, quantity, order date.
- Each order row corresponds to one product purchase with a quantity. Customers and products each have a one-to-many relationship with orders.
- The final sales dataset has one row per valid order and includes customer/product attributes plus total_amount, month, weekday, weekend, age group, order size and IQR flag.

## 4. Actual results you should know

| Metric | Value |
|---|---:|
| Raw rows across inputs | 5,600 |
| Accepted customers | 490 |
| Accepted products | 87 |
| Accepted orders | 4,230 |
| Rejected order rows | 770 |
| All rejected rows across inputs | 793 |
| Total modeled gross revenue | ₹1,98,90,163 |
| Average order value | ₹4,702.17 |
| Median order value | ₹1,299 |
| Units sold | 8,353 |
| Unique buyers | 490 |
| IQR quantity flags | 260 |
| Revenue without flagged quantities | ₹1,49,18,171 |
| Top category by revenue | Electronics |
| Highest revenue month | October 2026 |
| Top city by revenue | Delhi |

Order rejection breakdown: 100 duplicates, 20 missing foreign keys, 110 invalid/missing quantities, 65 invalid/missing dates, 30 unmatched customers, 445 unmatched or invalid products. Product rejects: 4 duplicates and 9 invalid/missing prices. Customer rejects: 10 duplicates. Rejection reasons are mutually exclusive by priority. These are simulated business results, not evidence about real Indian commerce.

## 5. Practice and explain these examples

```python
import pandas as pd
import numpy as np
x = pd.Series(['100', 'bad', '-5'])
print(pd.to_numeric(x, errors='coerce'))
# 100, NaN, -5; validation must still reject negative prices.

s = pd.Series([1, 1, 2, 2, 3, 100])
q1, q3 = np.percentile(s, [25, 75])
iqr = q3-q1
print(s[(s < q1-1.5*iqr) | (s > q3+1.5*iqr)])
# The unusually large observation is flagged, not necessarily deleted.
```

```python
import pandas as pd
sales = pd.DataFrame({'city':['Delhi','Delhi','Mumbai'], 'amount':[100,200,500]})
print(sales.groupby('city').amount.sum())
# Delhi 300; Mumbai 500
```

Try changing the example values, then explain the output without looking at the solution. Open the real CSVs and generated reports. Trace one rejected order using `source_row` and one accepted order through price × quantity. Re-run the pipeline and check that results match.

## 6. Two-minute interview explanation (adapt after running it)

I developed a modular batch ETL and analytics project for synthetic e-commerce data. The input consists of customer, product and order CSVs containing 5,600 rows. My pipeline first profiles missing values, duplicate keys and column types. It then standardizes strings and dates, validates transaction fields and quarantines unusable records with rejection reasons. I validate foreign keys before using many-to-one joins, which avoids multiplying order rows. The resulting dataset contains 4,230 valid orders. I derive total order amount and calendar features and generate sales, city, product and monthly reports using Pandas. NumPy helps detect unusual order quantities with IQR, and I retain these records in the primary report while offering sensitivity analysis. The pipeline saves processed CSVs and Matplotlib charts and includes automated tests for repeatability and data quality. Optional extensions include a relational PostgreSQL loader and a Streamlit dashboard. The project taught me why reproducible data cleaning and validation are important before business analysis.

Mention the optional extensions as implemented and tested only once you have actually executed them locally. Be transparent about AI assistance and your own testing and modifications if asked.

## 7. Interview questions and answers

1. **What is ETL?** Extract, transform and load: obtain source data, convert it to reliable usable form, and store results for analysis.
2. **What are your sources?** Three synthetic CSV files representing customer, product and order data; 5,600 rows including deliberate errors.
3. **Why synthetic data?** It offers reproducible examples of quality problems. It does not represent actual market conditions.
4. **Why use Pandas?** It provides efficient tabular operations such as reading, filtering, joining and aggregation.
5. **Why NumPy?** It provides numerical operations, percentiles, median and vectorized conditions.
6. **Why read all raw columns as strings?** It preserves messy tokens such as currency-formatted prices and malformed dates until explicit conversion.
7. **What is a DataFrame?** A two-dimensional labeled table with rows and columns.
8. **How did you handle missing names/cities/categories?** Standardized text and used an explicit Unknown label rather than inventing values.
9. **How did you handle age?** Parsed numeric values, accepted integer ages 18–100 under the project assumption, otherwise retained null age and used Unknown age group.
10. **Why reject missing prices/quantity?** Imputing transaction amounts would invent revenue. Rejected records remain available for review.
11. **What is a duplicate row?** A record whose values repeat. The pipeline keeps the first exact duplicate occurrence and logs subsequent ones.
12. **What if two different rows have the same primary key?** They are conflicting versions; quarantine them rather than choosing arbitrarily.
13. **What is a primary key?** A unique non-null identifier for each record.
14. **What is a foreign key?** A reference to a key in another table, maintaining referential integrity.
15. **How do you validate foreign keys?** `isin()` checks membership in the accepted customer and product identifiers.
16. **Why not blindly use an inner join?** It could silently drop orphan orders. Explicit validation records why an order was excluded.
17. **What is a many-to-one join?** Many orders can refer to the same customer or product, but each order must match only one dimension row.
18. **Why use merge validation?** To catch unexpected duplicates that would multiply rows and inflate sales.
19. **How are dates parsed?** Two explicit formats (ISO and DD/MM/YYYY), using `errors='coerce'`; unparseable dates are rejected.
20. **What is IQR?** Q3 minus Q1; values outside Q1−1.5×IQR to Q3+1.5×IQR are flagged.
21. **Why retain IQR outliers?** Large orders and premium products can be legitimate. An IQR flag is not proof of error.
22. **What is sensitivity analysis?** Recalculating results under an alternative assumption, here excluding flagged quantities, to see how totals change.
23. **How is revenue calculated?** Catalog price × quantity for each valid order, then summed. It is simulated gross sales, not profit.
24. **How is average order value calculated?** Total valid-order revenue divided by number of distinct valid orders.
25. **What is groupby?** Split records into groups, aggregate each group, combine results.
26. **What is a pivot table?** A summary organized across two dimensions, here city and category revenue.
27. **What is crosstab?** A contingency table of frequencies, here order counts by age group and category.
28. **What is feature engineering?** Creating useful derived columns from existing data, e.g. month, age band and order amount.
29. **What is resampling?** Aggregating time-indexed data at a new frequency, e.g. daily orders into monthly revenue.
30. **What is a moving average?** The average of values over a rolling window, useful for smoothing short-term variation.
31. **How is monthly growth computed?** `(current - previous)/previous × 100`; first month has no prior comparison.
32. **What is modular programming?** Splitting code into functions and files by responsibility to improve reuse, debugging and testing.
33. **What is idempotence?** Repeating the same operation produces the same intended state. Outputs are overwritten and optional database snapshot replaced, avoiding duplicate accumulation.
34. **What is logging?** Recording execution status and key information for troubleshooting.
35. **Why use PostgreSQL?** It offers relational tables, SQL queries, constraints and transactions. This project has an optional loader.
36. **What is a database transaction?** A group of changes committed together or rolled back if a failure occurs.
37. **Why use SQLAlchemy?** It provides a Python database abstraction, table definitions and transaction handling.
38. **How did you test the project?** Five automated tests check keys, dates, invalid values, IQR, repeat runs, report output and snapshot logic against SQLite. PostgreSQL and UI need separate local verification.
39. **What are the project limitations?** Synthetic data, catalog prices, no discounts/returns, batch full refresh, local single-machine execution, and optional components not yet verified on their target runtimes.
40. **How would you improve it?** Add incremental ingestion, staging tables and upserts, schema contracts, orchestration, monitoring, real transaction data, and deployment. These are future enhancements, not current features.

## 8. Resume bullets (use after reviewing and running the project yourself)

**Automated E-commerce ETL and Analytics Pipeline | Personal Project, December 2026**
- Implemented a modular Python ETL pipeline to profile, clean and integrate 5,600 synthetic e-commerce records using Pandas and NumPy.
- Applied data quality checks, referential integrity validation and IQR-based anomaly detection; generated 4,230 valid order records and auditable rejection reports.
- Automated KPI reporting, monthly revenue analysis and Matplotlib visualizations, with five automated validation tests.

Only after verifying PostgreSQL and Streamlit locally, optionally add: Integrated PostgreSQL snapshot storage using SQLAlchemy and built an interactive Streamlit sales dashboard with category, city and time filters.

## 9. Before your interview

- Run `python main.py` on your laptop and verify results.
- Read each module and explain its inputs and outputs aloud.
- Modify one validation rule and see how the results change; restore the original afterwards.
- Run tests and understand what each checks.
- Run optional features if you intend to mention them.
- Push to your own GitHub with accurate project dates and honest descriptions of your contributions.
