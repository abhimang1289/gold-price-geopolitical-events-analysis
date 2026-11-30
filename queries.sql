-- Gold Price & Geopolitical Events Analysis — SQL queries
-- Run against gold.db (created by main.py), e.g.:
--   sqlite3 gold.db < queries.sql
-- or open gold.db in DB Browser for SQLite / Power BI.

-- 1. How many trading days, and what date range does the data cover?
SELECT COUNT(*) AS trading_days,
       MIN(date) AS first_date,
       MAX(date) AS last_date,
       MIN(close) AS lowest_close_usd,
       MAX(close) AS highest_close_usd,
       ROUND(AVG(close), 2) AS avg_close_usd
FROM gold_prices;

-- 2. Yearly summary: average close, year-end close, high/low, volatility.
SELECT * FROM yearly_summary ORDER BY year;

-- 3. The 10 biggest single-day rises in gold (daily return %).
SELECT date, ROUND(close, 2) AS close_usd,
       ROUND(daily_return_pct, 2) AS daily_return_pct
FROM gold_prices
WHERE daily_return_pct IS NOT NULL
ORDER BY daily_return_pct DESC
LIMIT 10;

-- 4. The 10 biggest single-day falls in gold.
SELECT date, ROUND(close, 2) AS close_usd,
       ROUND(daily_return_pct, 2) AS daily_return_pct
FROM gold_prices
WHERE daily_return_pct IS NOT NULL
ORDER BY daily_return_pct ASC
LIMIT 10;

-- 5. Gold price around each geopolitical event.
--    (The event-day / 5-day / 30-day columns are computed in main.py
--     and stored in the events table.)
SELECT event_date, event, trading_day,
       close_5d_before_usd, close_on_event_day_usd,
       close_5d_after_usd, close_30d_after_usd,
       pct_change_event_day_to_5d_after,
       pct_change_event_day_to_30d_after
FROM events
ORDER BY event_date;

-- 6. Average gold close in the 30 trading days before vs after each event.
--    This is a second, independent check of the event window using only
--    the gold_prices table (no pre-computed columns).
WITH event_days AS (
    SELECT event_date, event,
           (SELECT MIN(date) FROM gold_prices WHERE date >= e.event_date) AS trading_day
    FROM events e
)
SELECT ed.event_date, ed.event,
       ROUND(AVG(CASE WHEN gp.date < ed.trading_day
                      THEN gp.close END), 2) AS avg_close_30d_before_usd,
       ROUND(AVG(CASE WHEN gp.date >= ed.trading_day
                      THEN gp.close END), 2) AS avg_close_30d_after_usd
FROM event_days ed
JOIN gold_prices gp
  ON gp.date BETWEEN date(ed.trading_day, '-30 days') AND date(ed.trading_day, '+30 days')
GROUP BY ed.event_date, ed.event, ed.trading_day
ORDER BY ed.event_date;
