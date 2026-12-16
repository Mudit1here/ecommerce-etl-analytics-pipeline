# Automated E-commerce ETL and Analytics Pipeline

A personal Data Engineering portfolio project using 5,600 synthetic Indian e-commerce CSV rows (500 customers, 100 products, 5,000 orders, including duplicates). It demonstrates batch extraction, data profiling, validation, cleaning, relational joins, feature engineering, CSV loading, KPI reporting and visualization. Optional components are a Streamlit dashboard and a PostgreSQL snapshot loader.

## Quick start (Windows PowerShell in VS Code)

Open the extracted `E-Commerce_pipeline` folder, not the parent folder. If you already have an environment called `venv_ecomm` in this folder, reuse it; otherwise run `python -m venv venv_ecomm`. Run these commands from the project root:

```powershell
.\venv_ecomm\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, use the environment's Python directly instead of changing security settings:

```powershell
.\venv_ecomm\Scripts\python.exe -m pip install -r requirements.txt
.\venv_ecomm\Scripts\python.exe main.py
```

In VS Code, select the interpreter using Ctrl+Shift+P → Python: Select Interpreter → `venv_ecomm\Scripts\python.exe`.

The supplied CSVs are the original synthetic files. Do not overwrite them. Output files in `data/processed_files/` and `reports/` are regenerated each run; the package includes an example of a successful run.

## Optional dashboard and tests

```powershell
python -m pip install -r requirements-optional.txt
python -m streamlit run dashboard.py
python -m pytest -q
```

Run the dashboard after `python main.py`. Use the browser link printed by Streamlit; Ctrl+C in the terminal stops the server. The dashboard reads the final CSV and is not a live database dashboard. It offers city, category, month filters, an IQR sensitivity toggle, charts and a filtered CSV export.

## Optional PostgreSQL integration

Requires a running local PostgreSQL server and an account with permission to create and modify tables in a dedicated project database. In pgAdmin Query Tool connected to the default `postgres` database, execute `CREATE DATABASE ecommerce_pipeline;` separately (outside a transaction). Alternatively create it using pgAdmin's Create Database UI. Do not use a production database.

Install optional requirements. In PowerShell set the connection URL for this terminal only (replace USER and PASSWORD; URL-encode special characters in the password, e.g. `@` as `%40`). Do not commit credentials.

```powershell
$env:DATABASE_URL = 'postgresql+psycopg2://USER:PASSWORD@localhost:5432/ecommerce_pipeline'
python main.py --postgres
```

Refresh Tables under the database in pgAdmin. The loader creates `ecomm_customers`, `ecomm_products`, `ecomm_orders`, `ecomm_sales` with keys and checks. It transactionally replaces only these four project tables' contents on each run, not the entire database. This is a batch snapshot, not incremental ingestion. Run `sql/analysis_queries.sql` in the project's Query Tool to compare results with CSVs. Clear credentials afterwards with `Remove-Item Env:DATABASE_URL`.

## Data policy

- Raw columns loaded as strings for safe parsing. Exact duplicate rows after the first are rejected. Conflicting primary-key versions are quarantined. The original CSV row number (including header) is recorded for each rejected row.
- Names, cities and categories standardized; missing descriptive values labeled Unknown; unknown/invalid adult ages left null (assumed valid age 18–100). Do not invent demographic facts.
- Prices stripped of rupee symbols and grouping commas, parsed as positive numbers. Orders must have positive integer quantities, valid ISO or day/month/year dates, and valid customer/product keys. Missing/invalid prices, quantities and dates are rejected rather than imputed because they affect revenue.
- IQR flags unusual values; they are not automatic errors. The report includes revenue excluding IQR-flagged quantities as sensitivity analysis, not a replacement for the full valid-order total.
- Only one rejection reason per row is recorded, prioritized by code order. This is not a count of all anomalies. Unknown values corrected in retained rows are not counted as rejected.
- `total_amount = catalog price * quantity` is simulated gross sales, not profit or actual realized revenue. No transaction-price history, discounts, tax, returns or cost data is supplied.

## Verified results from supplied data

| Dataset | Raw | Accepted | Rejected |
|---|---:|---:|---:|
| Customers | 500 | 490 | 10 |
| Products | 100 | 87 | 13 |
| Orders | 5000 | 4230 | 770 |
| Total | 5600 | 4807 | 793 |

Revenue INR 19,890,163; average order value INR 4,702.17; 490 unique buyers; 8,353 units. 260 orders have IQR-flagged quantities; excluding those yields INR 14,918,171. Electronics leads category revenue; October 2026 leads monthly revenue. These are synthetic results only.

## Structure

`main.py` orchestrates; `src/extract.py` reads input; `src/inspect_data.py` profiles; `src/clean.py` validates and cleans; `src/transform.py` validates relationships and derives features; `src/analysis.py` builds reports and charts; `src/database.py` optional database loading; `dashboard.py` optional UI; `tests/test_pipeline.py` tests the code; `sql/analysis_queries.sql` sample queries. `INTERVIEW_GUIDE.md` explains the implementation and interview answers.

## Verification and limitations

Core pipeline executed with Python, Pandas 2.2.3, NumPy 2.3.5 and Matplotlib 3.10.8; all five pytest tests passed, including deterministic reruns and SQLAlchemy snapshot loading against SQLite. PostgreSQL server and Streamlit were unavailable in the build environment, so those optional components were syntax-checked but their actual PostgreSQL/Streamlit runtime must be verified locally. The project is intentionally small, single-machine, batch-oriented, and does not use distributed processing or orchestration.

## GitHub

Review the code and run it yourself first. From this folder, after installing Git, `git init`, `git add .`, `git status`, then `git commit -m "Build e-commerce ETL pipeline"`. Create an empty GitHub repository and follow GitHub's instructions to add a remote and push. The `.gitignore` excludes the virtual environment and local secrets. The included data is synthetic. Use your real project dates and only list features you have run and understood.
