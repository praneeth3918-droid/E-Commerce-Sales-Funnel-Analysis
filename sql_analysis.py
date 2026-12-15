"""Reproducible SQL analysis of the project's existing e-commerce CSV.

Run: python sql_analysis.py --csv Ecommerce.csv --db ecommerce.sqlite
SQLite is used so the portfolio workflow runs without credentials.
The queries are portable SQL examples; no MySQL execution is claimed.
"""
import argparse
import sqlite3
from pathlib import Path

import pandas as pd

REQUIRED = {
    "customer_id", "session_id", "product_id", "visit_date",
    "marketing_channel", "product_category", "purchased", "revenue"
}


def prepare_sessions(frame: pd.DataFrame) -> pd.DataFrame:
    """Validate identifiers and metrics; remove duplicate sessions."""
    missing = REQUIRED - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    df = frame.copy().drop_duplicates()
    df = df.dropna(subset=["customer_id", "session_id", "product_id"])
    df["visit_date"] = pd.to_datetime(
        df["visit_date"], format="%d-%m-%Y", errors="coerce"
    )
    df = df.dropna(subset=["visit_date", "marketing_channel", "product_category"])
    for col in ("revenue", "purchased"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["revenue", "purchased"])
    df = df[(df["revenue"] >= 0) & df["purchased"].isin([0, 1])]
    return df.drop_duplicates(subset="session_id", keep="first").copy()


def populate_database(conn: sqlite3.Connection, frame: pd.DataFrame) -> dict:
    df = prepare_sessions(frame)
    customers = df[["customer_id"]].drop_duplicates()
    products = df[["product_id", "product_category"]].drop_duplicates(
        subset="product_id", keep="first"
    )
    sessions = df[[
        "session_id", "customer_id", "product_id", "visit_date",
        "marketing_channel", "purchased", "revenue"
    ]].copy()
    sessions["visit_date"] = sessions["visit_date"].dt.strftime("%Y-%m-%d")
    conn.execute("PRAGMA foreign_keys=ON")
    with conn:
        conn.executescript("""
            DROP TABLE IF EXISTS sessions;
            DROP TABLE IF EXISTS products;
            DROP TABLE IF EXISTS customers;
            CREATE TABLE customers (customer_id INTEGER PRIMARY KEY);
            CREATE TABLE products (
                product_id INTEGER PRIMARY KEY, product_category TEXT NOT NULL
            );
            CREATE TABLE sessions (
                session_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
                product_id INTEGER NOT NULL REFERENCES products(product_id),
                visit_date TEXT NOT NULL,
                marketing_channel TEXT NOT NULL,
                purchased INTEGER NOT NULL CHECK (purchased IN (0, 1)),
                revenue REAL NOT NULL CHECK (revenue >= 0)
            );
            CREATE INDEX idx_sessions_customer ON sessions(customer_id);
            CREATE INDEX idx_sessions_product ON sessions(product_id);
            CREATE INDEX idx_sessions_channel ON sessions(marketing_channel);
        """)
        customers.to_sql("customers", conn, if_exists="append", index=False)
        products.to_sql("products", conn, if_exists="append", index=False)
        sessions.to_sql("sessions", conn, if_exists="append", index=False)
    return {"source_rows": len(frame), "clean_sessions": len(df),
            "removed_rows": len(frame) - len(df)}


FUNNEL_QUERY = """
WITH channel_sessions AS (
    SELECT marketing_channel,
           COUNT(*) AS visits,
           SUM(CASE WHEN purchased = 1 THEN 1 ELSE 0 END) AS purchases,
           ROUND(SUM(revenue), 2) AS revenue
    FROM sessions
    GROUP BY marketing_channel
)
SELECT marketing_channel, visits, purchases, revenue,
       ROUND(100.0 * purchases / NULLIF(visits, 0), 2) AS conversion_pct
FROM channel_sessions
ORDER BY revenue DESC, marketing_channel
"""

CATEGORY_QUERY = """
SELECT p.product_category,
       COUNT(*) AS sessions,
       SUM(CASE WHEN s.purchased = 1 THEN 1 ELSE 0 END) AS purchases,
       ROUND(SUM(s.revenue), 2) AS revenue
FROM sessions AS s
JOIN products AS p ON s.product_id = p.product_id
GROUP BY p.product_category
ORDER BY revenue DESC, p.product_category
"""

REPEAT_CUSTOMERS_QUERY = """
SELECT c.customer_id, COUNT(s.session_id) AS visits,
       ROUND(SUM(s.revenue), 2) AS lifetime_revenue
FROM customers AS c
JOIN sessions AS s ON s.customer_id = c.customer_id
GROUP BY c.customer_id
HAVING COUNT(s.session_id) > 1
ORDER BY lifetime_revenue DESC
LIMIT 10
"""


def reports(conn: sqlite3.Connection) -> dict:
    return {
        "channel_performance": pd.read_sql_query(FUNNEL_QUERY, conn),
        "category_performance": pd.read_sql_query(CATEGORY_QUERY, conn),
        "repeat_customers": pd.read_sql_query(REPEAT_CUSTOMERS_QUERY, conn),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", default="Ecommerce.csv", type=Path)
    parser.add_argument("--db", default="ecommerce.sqlite", type=Path)
    args = parser.parse_args()
    if not args.csv.is_file():
        parser.error(f"CSV not found: {args.csv}")
    with sqlite3.connect(args.db) as conn:
        quality = populate_database(conn, pd.read_csv(args.csv))
        print("Data quality:", quality)
        for name, report in reports(conn).items():
            print(f"\\n{name}:\\n{report.to_string(index=False)}")


if __name__ == "__main__":
    main()
