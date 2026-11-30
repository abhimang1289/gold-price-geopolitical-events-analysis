# Gold Price & Geopolitical Events Analysis

**Author:** Abhiman Gaurav — B.Tech CSE (Big Data Analytics), Parul University, Vadodara
**Tech:** Python (pandas, matplotlib, requests), SQL (SQLite), Power BI-ready CSV

## What this project does

It asks a simple question — *did gold move in a consistent way around
major geopolitical events?* — and answers it only from real price data:

1. Downloads daily gold futures prices (GC=F, USD per troy ounce).
2. Cleans the data, keeps 2020-01-01 onwards, and adds daily returns
   plus 7-day and 30-day moving averages.
3. Stores prices and events in a SQLite database (`gold.db`).
4. Measures the gold price 5 trading days before each event, on the
   first trading day on/after the event, and 5 and 30 trading days after it.
5. Writes a Power BI-ready CSV and a chart with the events marked.

## Data source

- **Prices:** `https://raw.githubusercontent.com/Mario-SO/ohlcv/main/data/gold.csv`
  — a public GitHub mirror (`@mso/ohlcv`) of Yahoo Finance daily OHLC
  data for gold futures (GC=F). The file downloaded for this project
  covers **2000-08-30 to 2026-10-21 (6,649 rows)**. A copy is saved in
  `data/gold_raw.csv` so the analysis can be re-run offline.
  Prices are **futures** prices, not spot XAU/USD — close to spot, but
  not identical.
- **Events:** five well-known public events, dated in `main.py`:
  WHO declares COVID-19 a pandemic (2020-03-11), Russia invades
  Ukraine (2022-02-24), Hamas attack on Israel / Israel-Hamas war
  begins (2023-10-07), US presidential election (2024-11-05),
  US announces broad "reciprocal" tariffs (2025-04-02).
  Only the *dates* are taken from public knowledge; every price move
  is computed from the downloaded data.

## Files

| File | What it is |
|---|---|
| `main.py` | The whole pipeline: download → clean → analyse → SQLite → CSV → chart |
| `requirements.txt` | `pandas`, `matplotlib`, `requests` |
| `data/gold_raw.csv` | Raw downloaded prices (saved by `main.py`) |
| `gold.db` | SQLite database: `gold_prices` (1,801 rows), `events` (5 rows), `yearly_summary` |
| `queries.sql` | 6 SQL queries: coverage, yearly summary, biggest daily rises/falls, event windows |
| `gold_analysis.csv` | Power BI-ready output: one row per trading day, 2020-01-02 to 2026-10-21 |
| `gold_price_chart.png` | Gold close + 30-day moving average, 2020–2026, events marked |
| `resume_summary.txt` | Short, resume-ready description of this project |

## How to run

```bash
pip install -r requirements.txt
python3 main.py
```

To run the SQL analysis:

```bash
sqlite3 gold.db < queries.sql
# or open gold.db in DB Browser for SQLite
```

For Power BI: **Get Data → Text/CSV → `gold_analysis.csv`**.
Useful visuals: line chart of `close` by `date`, 30-day moving
average, and a table of `daily_return_pct` by year.

Verified: `python3 main.py` runs end-to-end (23 Nov 2026) and
re-running it rebuilds `gold.db`, `gold_analysis.csv` and the chart.

## What the data actually found

Analysis window: **1,801 trading days, 2020-01-02 to 2026-10-21**.
Gold closed at **$1,524.50** on 2020-01-02 and **$4,130.80** on
2026-10-21 — about **+171%** over the window.

**Yearly (year-end close, annual return):**

| Year | Avg close | Year-end close | Annual return |
|---|---|---|---|
| 2020 | $1,773.16 | $1,893.10 | — (first year) |
| 2021 | $1,797.67 | $1,827.50 | −3.47% |
| 2022 | $1,800.07 | $1,819.70 | −0.43% |
| 2023 | $1,942.77 | $2,062.40 | +13.34% |
| 2024 | $2,390.01 | $2,629.20 | +27.48% |
| 2025 | $3,497.28 | $4,332.10 | +64.77% |
| 2026* | $4,538.80 | $4,130.80 | −4.65% |

\*2026 is to 21 Oct only; its high was $5,517.30. Gold was roughly
flat in 2020–2022 (avg. close ≈ $1,770–$1,800) and rose sharply
in 2024–2025.

**Gold around the five events (change from the event-day close):**

| Event | +5 trading days | +30 trading days |
|---|---|---|
| COVID-19 pandemic declared, 2020-03-11 | −10.00% | +5.60% |
| Russia invades Ukraine, 2022-02-24 | +0.48% | +0.45% |
| Israel-Hamas war begins, 2023-10-07 | +3.87% | +6.93% |
| US presidential election, 2024-11-05 | −5.12% | −3.79% |
| US "reciprocal" tariffs, 2025-04-02 | −2.66% | +4.68% |

**The main finding is that there is no consistent direction.**
Gold fell sharply in the 5 days after the pandemic declaration
($1,641 → $1,477) but was up 30 days later; it barely moved in the
30 days after the Ukraine invasion (+0.45%); it rose after the
Israel-Hamas war began (+6.93% in 30 days) and fell after the
2024 US election (−3.79% in 30 days). An event alone does not
predict which way gold will go in this data.

Daily volatility (std. dev. of daily returns) was highest in 2026
(1.69%) and 2020 (1.35%), and lowest in 2023 (0.83%).

## Limitations — read before quoting this

- **Correlation is not causation.** Interest rates, the US dollar,
  inflation, central-bank buying and many other factors also move
  gold; none of them are in this project.
- Only **5 events** and short 5-/30-day windows were tested.
- The source file contains **77 Sunday-dated rows from Apr 2025
  to Oct 2026**, so the row counts for 2025 (293) and 2026 (250)
  are higher than a Mon–Fri calendar. Event windows are counted
  in rows of the file, and the "Volume" column in the source is
  inconsistent, so volume was not used in the analysis.
- Re-running `main.py` later will download newer data, so the
  numbers above (which are from 23 Nov 2026) can change.
- This is a learning / portfolio project, not investment advice,
  and not a trading signal.
