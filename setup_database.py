"""
Creates the investment_stocks database/table if missing, then loads price data
for the app's tickers. Designed to run repeatedly (e.g. once a day via a
scheduled job): for each ticker it checks the latest date already stored and
only fetches from there forward, instead of re-downloading full history every
time. The very first run per ticker pulls full history automatically.

Before running:
  1. Install MySQL and make sure it's running (see setup instructions).
  2. In Terminal, set your MySQL root password as an environment variable:
       export MYSQL_PASSWORD='your-new-password'
  3. Make sure yfinance is installed and up to date: pip install --upgrade yfinance

Run with:  python3 setup_database.py
"""

import os
import sys
import time
import datetime
import pandas as pd
import yfinance as yf
import mysql.connector
from Project_constants import TICKERS  # single source of truth, shared with the app's dropdown

DB_NAME = "investment_stocks"
TABLE_NAME = "share_prices"

MAX_RETRIES = 5
INITIAL_BACKOFF_SECONDS = 15  # doubles each retry: 15, 30, 60, 120, 240

PASSWORD = os.environ.get("MYSQL_PASSWORD", "")
if not PASSWORD:
    sys.exit("ERROR: Set the MYSQL_PASSWORD environment variable first, e.g.\n  export MYSQL_PASSWORD='your-new-password'")

BASE_CONFIG = {"host": "localhost", "user": "root", "password": PASSWORD}


def log(message):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")


def create_database_and_table():
    conn = mysql.connector.connect(**BASE_CONFIG)
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    cursor.execute(f"USE {DB_NAME}")
    cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
            Date DATE NOT NULL,
            Ticker VARCHAR(10) NOT NULL,
            Open DOUBLE,
            High DOUBLE,
            Low DOUBLE,
            Close DOUBLE,
            Volume BIGINT,
            Dividends DOUBLE,
            `Stock Splits` DOUBLE,
            PRIMARY KEY (Date, Ticker)
        )
    """)
    conn.commit()
    cursor.close()
    conn.close()
    log(f"Database '{DB_NAME}' and table '{TABLE_NAME}' are ready.")


def get_latest_date(cursor, ticker):
    """Returns the most recent Date already stored for this ticker, or None if we have nothing yet."""
    cursor.execute(f"SELECT MAX(Date) FROM {TABLE_NAME} WHERE Ticker = %s", (ticker,))
    result = cursor.fetchone()
    return result[0] if result and result[0] else None


def fetch_history_with_retry(ticker, **history_kwargs):
    """Fetch price history for a ticker, retrying with backoff if Yahoo rate-limits us.
    Pass either period='max' (full history) or start=<date> (incremental) via history_kwargs."""
    backoff = INITIAL_BACKOFF_SECONDS
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            hist = yf.Ticker(ticker).history(**history_kwargs)
            return hist
        except Exception as e:
            is_last = attempt == MAX_RETRIES
            log(f"  Attempt {attempt}/{MAX_RETRIES} failed for {ticker}: {e}")
            if is_last:
                raise
            log(f"  Waiting {backoff}s before retrying...")
            time.sleep(backoff)
            backoff *= 2
    return pd.DataFrame()


def fetch_and_load():
    conn = mysql.connector.connect(database=DB_NAME, **BASE_CONFIG)
    cursor = conn.cursor()

    insert_sql = f"""
        INSERT INTO {TABLE_NAME}
            (Date, Ticker, Open, High, Low, Close, Volume, Dividends, `Stock Splits`)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            Open=VALUES(Open), High=VALUES(High), Low=VALUES(Low), Close=VALUES(Close),
            Volume=VALUES(Volume), Dividends=VALUES(Dividends), `Stock Splits`=VALUES(`Stock Splits`)
    """

    for i, ticker in enumerate(TICKERS):
        latest = get_latest_date(cursor, ticker)

        if latest is None:
            log(f"Fetching {ticker}: no existing data, pulling full history...")
            fetch_kwargs = {"period": "max"}
        else:
            log(f"Fetching {ticker}: have data through {latest}, pulling updates since then...")
            # Re-fetch from (and including) the latest stored day, in case that day's bar
            # wasn't finalized yet when we last ran (ON DUPLICATE KEY UPDATE just overwrites it).
            fetch_kwargs = {"start": latest.strftime("%Y-%m-%d")}

        try:
            hist = fetch_history_with_retry(ticker, **fetch_kwargs)
        except Exception as e:
            log(f"  Giving up on {ticker} after {MAX_RETRIES} attempts: {e}")
            continue

        if hist is None or hist.empty:
            log(f"  No new data for {ticker} (already up to date).")
            continue

        hist = hist.reset_index()
        hist["Date"] = hist["Date"].dt.date

        rows = [
            (
                row["Date"], ticker,
                float(row["Open"]), float(row["High"]), float(row["Low"]), float(row["Close"]),
                int(row["Volume"]), float(row.get("Dividends", 0.0)), float(row.get("Stock Splits", 0.0)),
            )
            for _, row in hist.iterrows()
        ]
        cursor.executemany(insert_sql, rows)
        conn.commit()
        log(f"  Loaded {len(rows)} row(s) for {ticker} (earliest: {rows[0][0]}, latest: {rows[-1][0]}).")

        # Be polite between tickers so we don't trip the rate limit again
        if i < len(TICKERS) - 1:
            time.sleep(5)

    cursor.close()
    conn.close()


if __name__ == "__main__":
    create_database_and_table()
    fetch_and_load()
    log("Done. The app should now find data via Project_helpers.get_raw_stock_data().")
