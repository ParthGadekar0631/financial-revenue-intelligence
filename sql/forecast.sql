-- Rolling one-month-ahead predictions on a continuous month spine.
CREATE VIEW forecast_predictions AS
WITH actuals AS (
    SELECT month, sum(net_revenue) AS actual FROM monthly_performance GROUP BY month
), timeline AS (
    SELECT * FROM actuals
    UNION ALL SELECT (max(month) + INTERVAL '1 month')::DATE, NULL FROM actuals
), history AS (
    SELECT month, actual, lag(month) OVER w AS history_through,
           lag(actual, 12) OVER w AS seasonal_naive,
           round(avg(actual) OVER (ORDER BY month ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING))::BIGINT AS trailing_mean
    FROM timeline WINDOW w AS (ORDER BY month)
)
SELECT month, actual, history_through, model, prediction
FROM history UNPIVOT (prediction FOR model IN (seasonal_naive, trailing_mean))
WHERE month >= DATE '2025-07-01';

CREATE VIEW forecast_scores AS
SELECT model, min(month) AS first_target, max(month) AS last_target, count(*) AS months,
       avg(abs(actual-prediction))/100 AS mae_usd,
       sum(abs(actual-prediction))/nullif(sum(abs(actual)),0) AS wape
FROM forecast_predictions WHERE actual IS NOT NULL GROUP BY model;
