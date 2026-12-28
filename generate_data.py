import duckdb

con = duckdb.connect("ads.duckdb")

con.execute("""
CREATE OR REPLACE TABLE campaigns AS
SELECT
    i AS campaign_id,
    'Campaign ' || i AS campaign_name,
    ['Search', 'Social', 'Video', 'Display'][i % 4 + 1] AS channel
FROM range(1, 21) AS t(i)
""")

con.execute("""
CREATE OR REPLACE TABLE daily_stats AS
WITH days AS (
    SELECT CAST(range AS DATE) AS stat_date
    FROM range(DATE '2026-01-01', DATE '2027-01-01', INTERVAL 1 DAY)
),
base AS (
    SELECT
        campaign_id,
        stat_date,
        CAST(1000 + hash(campaign_id, stat_date) % 9000 AS INTEGER) AS impressions
    FROM campaigns CROSS JOIN days
),
clicked AS (
    SELECT *,
        CAST(impressions * (1 + hash(stat_date, campaign_id) % 40) / 1000 AS INTEGER) AS clicks
    FROM base
)
SELECT *,
    ROUND(clicks * (5 + hash(campaign_id, clicks) % 20) / 10.0, 2) AS spend
FROM clicked
""")

print(con.sql("SELECT COUNT(*) AS total_rows FROM daily_stats"))
print(con.sql("""
SELECT c.channel, ROUND(SUM(s.spend), 2) AS total_spend
FROM daily_stats s JOIN campaigns c USING (campaign_id)
GROUP BY c.channel
ORDER BY total_spend DESC
"""))
con.close()