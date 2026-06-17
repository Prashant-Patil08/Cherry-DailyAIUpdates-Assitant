import sqlite3
import pandas as pd

DB_PATH = "database/cherry.db"

def load_reports():

    conn = sqlite3.connect(
        DB_PATH
    )

    df = pd.read_sql(
        """
        SELECT *
        FROM reports
        """,
        conn
    )

    conn.close()

    return df