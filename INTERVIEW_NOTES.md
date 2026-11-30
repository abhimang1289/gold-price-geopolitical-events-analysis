# Gold Project — Interview Notes (English, short)

Project: **Gold Price & Geopolitical Events Analysis** — this is the second project on my resume.
These notes are only for explaining this project in an interview. Numbers are taken from README.md / main.py.

## The project in 30 seconds

"I took real daily gold futures prices for 1,801 trading days from 2020 to 2026, cleaned them with Python, stored them in SQLite, and used SQL to measure how gold's price moved around 5 major geopolitical events. The finding was that there is no single direction — after an event, gold sometimes went up, sometimes down."

## Data and pipeline — step by step

1. **Data:** Daily gold futures (GC=F, USD per troy ounce), from a public GitHub mirror of Yahoo Finance data — `raw.githubusercontent.com/Mario-SO/ohlcv/main/data/gold.csv`. The raw file had 6,649 rows from 2000-08-30 to 2026-10-21; for the analysis I kept data from 2020-01-01 onwards.
2. **Python (pandas):** Cleaned the data, removed duplicate dates, calculated `daily_return_pct` (`pct_change() * 100`), and built 7-day / 30-day moving averages.
3. **SQLite (`gold.db`):** 3 tables — `gold_prices` (1,801 rows), `events` (5 rows), `yearly_summary`.
4. **SQL (`queries.sql`):** Coverage, yearly summary, biggest daily rises/falls, event windows, and average close 30 days before vs after each event.
5. **Output:** Power BI-ready CSV (`gold_analysis.csv`, one row per trading day) and a chart (`gold_price_chart.png`) — close + 30-day moving average, with events marked.

To run it: `pip install -r requirements.txt` then `python3 main.py`. For the SQL: `sqlite3 gold.db < queries.sql`.

## Main findings — remember these numbers

- Window: **1,801 trading days, 2020-01-02 to 2026-10-21**
- Gold: **$1,524.50 (2020-01-02) → $4,130.80 (2026-10-21), about +171%**
- Gold was roughly flat in 2020–2022 (avg close ~$1,770–$1,800); +27.48% in 2024, +64.77% in 2025 (year-end close basis).

| Event | +5 trading days | +30 trading days |
|---|---|---|
| COVID-19 pandemic declared, 2020-03-11 | −10.00% | +5.60% |
| Russia invades Ukraine, 2022-02-24 | +0.48% | +0.45% |
| Israel-Hamas war begins, 2023-10-07 | +3.87% | +6.93% |
| US presidential election, 2024-11-05 | −5.12% | −3.79% |
| US "reciprocal" tariffs, 2025-04-02 | −2.66% | +4.68% |

**Conclusion in one line:** "An event alone does not predict which way gold will go — 30 days after the Israel-Hamas war began it was +6.93%, and 30 days after the US election it was −3.79%."

## Answers to tough questions

- **"Is this a trading signal?"** No. This is a learning/portfolio project, not investment advice. Correlation is not causation — interest rates, the US dollar, inflation and central-bank buying also move gold, and they are not in this project.
- **"Why only 5 events?"** I kept the scope small so the analysis stays clean. More events and a longer window can be added later.
- **"Is it a futures price or spot?"** Futures (GC=F), not spot XAU/USD — close to spot, but not identical.
- **"Why didn't you use volume?"** The Volume column in the source was inconsistent, so I did not use it.
- **"Was there any problem in the data?"** Yes, there were 77 Sunday-dated rows from Apr 2025 to Oct 2026, so the row counts for 2025 (293) and 2026 (250) are higher than a Mon–Fri calendar. Event windows are counted in rows of the file.
- **"What would you improve next?"** Add the dollar index / interest rates, and grow the list of events — so more factors are covered than just the event itself.

## Where the files are

- Code: `main.py`, SQL: `queries.sql`, DB: `gold.db`
- CSV: `gold_analysis.csv`, Chart: `gold_price_chart.png`
- Full detail: `README.md`, resume line: `resume_summary.txt`
