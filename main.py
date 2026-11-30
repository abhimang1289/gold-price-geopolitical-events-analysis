"""
Gold Price & Geopolitical Events Analysis
=========================================
Abhiman Gaurav — B.Tech CSE (Big Data Analytics), Parul University

What it does
------------
1. Downloads real daily gold price data (gold futures, GC=F, OHLC in USD
   per troy ounce) from a public source.
2. Cleans it, keeps 2020-01-01 onwards, and adds daily returns plus
   7-day and 30-day moving averages.
3. Stores the prices and a small table of major geopolitical events in
   a SQLite database (gold.db).
4. Measures the gold price around each event: the close 5 trading days
   before the event, on the first trading day on/after the event, and
   5 and 30 trading days after it.
5. Writes a Power BI-ready CSV (gold_analysis.csv) and a chart
   (gold_price_chart.png).

Run:
    pip install -r requirements.txt
    python3 main.py

No price numbers are invented in this project. Every price comes from
the downloaded file. The events list is a small, dated list of
well-known public events (see EVENTS below); the price moves around
them are computed from the data, not assumed.
"""

import sqlite3
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no display needed; saves the chart to a file
import matplotlib.pyplot as plt
import pandas as pd
import requests

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Public data source: daily OHLC for gold futures (GC=F), mirrored as a
# CSV on GitHub by the @mso/ohlcv project (source data: Yahoo Finance).
# File: Date,Open,High,Low,Close,Volume — 2000-08-30 to 2026-10-21
# (6,649 trading days) at the time this project was built.
DATA_URL = "https://raw.githubusercontent.com/Mario-SO/ohlcv/main/data/gold.csv"
RAW_CSV = DATA_DIR / "gold_raw.csv"

DB_PATH = BASE_DIR / "gold.db"
OUTPUT_CSV = BASE_DIR / "gold_analysis.csv"
CHART_PATH = BASE_DIR / "gold_price_chart.png"

START_DATE = "2020-01-01"

# Major geopolitical events. Dates are the calendar dates of the events;
# the analysis uses the first trading day on or after each date, because
# markets are closed on weekends / holidays.
EVENTS = [
    ("2020-03-11", "WHO declares COVID-19 a pandemic"),
    ("2022-02-24", "Russia invades Ukraine"),
    ("2023-10-07", "Hamas attack on Israel; Israel-Hamas war begins"),
    ("2024-11-05", "US presidential election"),
    ("2025-04-02", "US announces broad 'reciprocal' tariffs"),
]


def download_data() -> pd.DataFrame:
    """Download the raw CSV, or reuse a previously downloaded copy."""
    try:
        response = requests.get(DATA_URL, timeout=60)
        response.raise_for_status()
        RAW_CSV.write_bytes(response.content)
        print(f"Downloaded {DATA_URL} -> {RAW_CSV}")
    except Exception as exc:  # offline? reuse the saved copy if we have one
        if RAW_CSV.exists():
            print(f"Download failed ({exc}); reusing saved {RAW_CSV}")
        else:
            print(f"ERROR: could not download data and no saved copy exists: {exc}")
            sys.exit(1)
    df = pd.read_csv(RAW_CSV, parse_dates=["Date"])
    return df


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns=str.lower)
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").drop_duplicates("date")
    df = df[df["date"] >= START_DATE].copy()
    df["daily_return_pct"] = df["close"].pct_change() * 100
    df["close_7d_ma"] = df["close"].rolling(7).mean()
    df["close_30d_ma"] = df["close"].rolling(30).mean()
    return df


def event_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Price around each event, computed from the trading-day index."""
    df = df.reset_index(drop=True)
    dates = df["date"]
    rows = []
    for event_date_str, event_name in EVENTS:
        event_date = pd.Timestamp(event_date_str)
        # First trading day on or after the event date.
        pos = dates.searchsorted(event_date)
        if pos >= len(df):
            continue
        event_row = df.iloc[pos]
        pre5 = df.iloc[pos - 5]["close"] if pos >= 5 else None
        post5 = df.iloc[pos + 5]["close"] if pos + 5 < len(df) else None
        post30 = df.iloc[pos + 30]["close"] if pos + 30 < len(df) else None
        rows.append(
            {
                "event_date": event_date_str,
                "event": event_name,
                "trading_day": event_row["date"].strftime("%Y-%m-%d"),
                "close_5d_before_usd": round(pre5, 2) if pre5 else None,
                "close_on_event_day_usd": round(event_row["close"], 2),
                "close_5d_after_usd": round(post5, 2) if post5 else None,
                "close_30d_after_usd": round(post30, 2) if post30 else None,
                "pct_change_5d_before_to_event_day": (
                    round((event_row["close"] / pre5 - 1) * 100, 2) if pre5 else None
                ),
                "pct_change_event_day_to_5d_after": (
                    round((post5 / event_row["close"] - 1) * 100, 2) if post5 else None
                ),
                "pct_change_event_day_to_30d_after": (
                    round((post30 / event_row["close"] - 1) * 100, 2) if post30 else None
                ),
            }
        )
    return pd.DataFrame(rows)


def yearly_summary(df: pd.DataFrame) -> pd.DataFrame:
    yearly = (
        df.groupby(df["date"].dt.year)
        .agg(
            trading_days=("close", "count"),
            avg_close_usd=("close", "mean"),
            year_end_close_usd=("close", "last"),
            year_high_usd=("close", "max"),
            year_low_usd=("close", "min"),
            volatility_daily_return_std_pct=("daily_return_pct", "std"),
        )
        .reset_index()
        .rename(columns={"date": "year"})
    )
    yearly["annual_return_pct"] = yearly["year_end_close_usd"].pct_change() * 100
    return yearly.round(2)


def save_database(df: pd.DataFrame, events_df: pd.DataFrame) -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()
    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("gold_prices", conn, index=False)
        events_df.to_sql("events", conn, index=False)
        yearly_summary(df).to_sql("yearly_summary", conn, index=False)
    print(f"Saved SQLite database -> {DB_PATH}")


def save_chart(df: pd.DataFrame, events_df: pd.DataFrame) -> None:
    plt.figure(figsize=(12, 6))
    plt.plot(df["date"], df["close"], linewidth=1.2, label="Gold close (USD/oz)")
    plt.plot(df["date"], df["close_30d_ma"], linewidth=1.0, label="30-day moving average")
    for _, row in events_df.iterrows():
        plt.axvline(pd.Timestamp(row["trading_day"]), linestyle="--", linewidth=0.9)
        plt.text(
            pd.Timestamp(row["trading_day"]),
            df["close"].max() * 0.97,
            row["event_date"],
            rotation=90,
            va="top",
            fontsize=7,
        )
    plt.title("Gold price (GC=F) 2020–2026 with major geopolitical events")
    plt.xlabel("Date")
    plt.ylabel("USD per troy ounce")
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_PATH, dpi=150)
    plt.close()
    print(f"Saved chart -> {CHART_PATH}")


def main() -> None:
    raw = download_data()
    print(f"Raw rows downloaded: {len(raw)} ({raw['Date'].min()} to {raw['Date'].max()})")
    df = clean_data(raw)
    print(f"Rows from {START_DATE}: {len(df)} ({df['date'].min().date()} to {df['date'].max().date()})")

    events_df = event_analysis(df)
    yearly = yearly_summary(df)

    # Power BI-ready output: one row per trading day, with returns and MAs.
    df_out = df.copy()
    df_out["date"] = df_out["date"].dt.strftime("%Y-%m-%d")
    df_out.to_csv(OUTPUT_CSV, index=False)
    print(f"Saved Power BI-ready CSV -> {OUTPUT_CSV} ({len(df_out)} rows)")

    save_database(df, events_df)
    save_chart(df, events_df)

    print("\n=== Yearly summary ===")
    print(yearly.to_string(index=False))
    print("\n=== Gold price around geopolitical events ===")
    print(events_df.to_string(index=False))
    print(
        f"\nOverall: gold closed at ${df['close'].iloc[0]:.2f} on "
        f"{df['date'].iloc[0].date()} and ${df['close'].iloc[-1]:.2f} on "
        f"{df['date'].iloc[-1].date()}."
    )


if __name__ == "__main__":
    main()
