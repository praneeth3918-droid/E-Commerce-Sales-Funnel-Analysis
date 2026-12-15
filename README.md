# E-Commerce Sales Funnel Analysis 🛒

![Python](https://img.shields.io/badge/Python-Data%20Analysis-3776AB?style=flat-square&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-EDA-150458?style=flat-square&logo=pandas&logoColor=white)
![SQL](https://img.shields.io/badge/SQL-SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
[![Analytics tests](https://github.com/praneeth3918-droid/E-Commerce-Sales-Funnel-Analysis/actions/workflows/analytics-tests.yml/badge.svg)](https://github.com/praneeth3918-droid/E-Commerce-Sales-Funnel-Analysis/actions/workflows/analytics-tests.yml)

## Overview

A **Python, Pandas, Streamlit and Plotly** analytics portfolio project using the checked-in `Ecommerce.csv`. The dashboard includes exploratory data analysis, customer-session funnel metrics, cohort analysis, revenue breakdowns, and interactive filters. A separate reproducible **SQL analytics pipeline** now demonstrates relational modeling, joins, subqueries/CTEs, aggregations, and data-quality checks with SQLite.

> **Data caveat:** Many categories (including `marketing_channel`, `device_type`, and `product_category`) are numerically encoded in the CSV. Without a supplied category dictionary, charts show **codes**, not named categories. The notebook and dashboard are descriptive demonstrations, not proof of real business impact.

## Quick start

```bash
python -m pip install -r requirements.txt
streamlit run app2.py
```

Run the independent SQL/EDA workflow and tests:

```bash
python sql_analysis.py --csv Ecommerce.csv --db ecommerce.sqlite
python -m unittest discover -s tests -v
```

The SQL workflow validates column presence, drops exact duplicates, invalid dates and missing key identifiers, checks non-negative revenue and binary purchase flags, and deduplicates session IDs. It writes three relational tables: `customers`, `products`, and `sessions` with foreign keys and indexes. Reports include channel conversion/revenue, product category sales via JOIN, and repeat customers with GROUP BY/HAVING. It uses **SQLite** to work without a remote database. **It does not claim MySQL was used to build the original dashboard.**

## Project files

| File | Purpose |
| --- | --- |
| `app2.py` | Interactive Streamlit dashboard |
| `E-Commerce Sales Funnel Analysis.ipynb` | Original analysis notebook |
| `Ecommerce.csv` | Source dataset |
| `sql_analysis.py` | Reproducible relational SQL reporting pipeline |
| `tests/test_sql_analysis.py` | Data quality and query tests |

## Metric definitions and limitations

- **Visits** = distinct session IDs; **purchases** = sessions with `purchased=1`; conversion = purchases / visits.
- Funnel stages are session-level proxies: `pages_viewed > 0`, `added_to_cart=1`, `purchased=1`. The sequence is not verified event tracking.
- Cohort retention reflects customers present in the currently **filtered dataset**; it is not a randomized causal study.
- Correlation describes association only; it does not establish causality.
- CSV contains category codes; they should not be relabeled without a documented mapping.
- SQL pipeline deduplicates repeated `session_id` values, keeping the first valid occurrence.

## Potential next steps

A real MySQL deployment, documented source provenance, and categorical code mapping would require additional verified source information and database access. These are **not** claimed as completed.
