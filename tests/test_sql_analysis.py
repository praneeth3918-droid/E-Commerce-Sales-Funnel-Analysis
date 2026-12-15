"""Run: python -m unittest discover -s tests -v"""
import sqlite3
import unittest

import pandas as pd

from sql_analysis import populate_database, prepare_sessions, reports


class SQLAnalysisTests(unittest.TestCase):
    def setUp(self):
        self.data = pd.DataFrame([
            dict(session_id=1, customer_id=10, product_id=101,
                 visit_date="01-06-2024", marketing_channel="organic",
                 product_category="Books", purchased=1, revenue=50.0),
            dict(session_id=2, customer_id=10, product_id=101,
                 visit_date="02-06-2024", marketing_channel="paid",
                 product_category="Books", purchased=0, revenue=0.0),
            dict(session_id=3, customer_id=11, product_id=102,
                 visit_date="03-06-2024", marketing_channel="organic",
                 product_category="Tech", purchased=1, revenue=20.0),
        ])

    def test_removes_duplicates_and_invalid_dates(self):
        bad = self.data.iloc[[0]].copy()
        bad["session_id"] = 4
        bad["visit_date"] = "not-a-date"
        cleaned = prepare_sessions(pd.concat(
            [self.data, self.data.iloc[[0]], bad], ignore_index=True))
        self.assertEqual(len(cleaned), 3)

    def test_rejects_missing_required_fields(self):
        with self.assertRaises(ValueError):
            prepare_sessions(self.data.drop(columns=["revenue"]))

    def test_sql_joins_and_conversion(self):
        with sqlite3.connect(":memory:") as conn:
            stats = populate_database(conn, self.data)
            result = reports(conn)
            self.assertEqual(stats["clean_sessions"], 3)
            channels = result["channel_performance"].set_index("marketing_channel")
            self.assertEqual(int(channels.loc["organic", "visits"]), 2)
            self.assertEqual(float(channels.loc["organic", "conversion_pct"]), 100.0)
            categories = result["category_performance"].set_index("product_category")
            self.assertEqual(float(categories.loc["Books", "revenue"]), 50.0)
            self.assertEqual(int(result["repeat_customers"].iloc[0]["customer_id"]), 10)


if __name__ == "__main__":
    unittest.main()
