"""
agents/sql_agent.py
-------------------
Agent 1: SQL Analyst Agent
- Executes SQL queries against the Northwind SQLite database
- Returns results as list of dicts (or pandas DataFrame if needed)
"""

import os
import sqlite3
import pandas as pd
from typing import List, Dict, Any


def get_db_path() -> str:
    """Find the northwind.db file (expects it in ./data/ or project root)."""
    candidates = [
        os.path.join(os.getcwd(), "northwind.db"),
        os.path.join(os.getcwd(), "data", "northwind.db"),
    ]
    for path in candidates:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("northwind.db not found. Put it in project root or ./data/.")


def run_sql(sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
    """
    Execute SQL query on Northwind DB and return rows as list of dicts.

    Args:
        sql: SQL string
        params: tuple of parameters (optional)

    Returns:
        List of dicts (column → value)
    """
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    try:
        cur.execute(sql, params)
        rows = cur.fetchall()
        result = [dict(r) for r in rows]
    except Exception as e:
        conn.close()
        raise RuntimeError(f"SQL execution failed: {e}") from e

    conn.close()
    return result


def run_sql_df(sql: str, params: tuple = ()) -> pd.DataFrame:
    """
    Execute SQL and return pandas DataFrame (useful for display in GUI).
    """
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    try:
        df = pd.read_sql_query(sql, conn, params=params)
    except Exception as e:
        conn.close()
        raise RuntimeError(f"SQL execution failed: {e}") from e
    conn.close()
    return df