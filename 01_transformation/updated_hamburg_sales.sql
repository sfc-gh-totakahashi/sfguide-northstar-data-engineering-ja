USE ROLE accountadmin;
USE WAREHOUSE compute_wh;
USE DATABASE tasty_bytes;

-- UDF を適用し、正常に実行できることを確認
-- 【原文からの変更】原文は daily_weather_v と orders_v を日付で直接結合してから SUM していたため、
--   1日の気象の行数 × 注文の明細の数だけ行が増え、daily_sales が実際の約100倍になっていた。
--   この版では、気象（w）と売上（s）をそれぞれ日ごとに集計してから結合する。列の名前と並びは原文と同じ。
CREATE OR REPLACE VIEW harmonized. -- ビューの名前を入れる（-- の前に書く）
AS
WITH w AS (
    -- 気象：日ごとに1行にまとめる
    SELECT
        fd.date_valid_std,
        fd.city_name,
        fd.country_desc,
        AVG(fd.avg_temperature_air_2m_f) AS t_f,
        AVG(fd.tot_precipitation_in) AS p_in,
        MAX(fd.max_wind_speed_100m_mph) AS wind
    FROM harmonized.daily_weather_v fd
    WHERE 1=1
        AND fd.country_desc = 'Germany'
        AND fd.city = 'Hamburg'
        AND fd.yyyy_mm = '2022-02'
    GROUP BY fd.date_valid_std, fd.city_name, fd.country_desc
),
s AS (
    -- 売上：日ごとに1行にまとめる
    SELECT
        DATE(odv.order_ts) AS order_date,
        SUM(odv.price) AS sales
    FROM harmonized.orders_v odv
    WHERE odv.country = 'Germany'
        AND odv.primary_city = 'Hamburg'
    GROUP BY DATE(odv.order_ts)
)
SELECT
    w.date_valid_std AS date,
    w.city_name,
    w.country_desc,
    ZEROIFNULL(s.sales) AS daily_sales,
    ROUND(w.t_f,2) AS avg_temperature_fahrenheit,
    ROUND(analytics.fahrenheit_to_celsius(w.t_f),2) AS avg_temperature_celsius,
    ROUND(w.p_in,2) AS avg_precipitation_inches,
    ROUND(analytics.inch_to_millimeter(w.p_in),2) AS avg_precipitation_millimeters,
    w.wind AS max_wind_speed_100m_mph
FROM w
LEFT JOIN s
    ON s.order_date = w.date_valid_std
ORDER BY w.date_valid_std ASC;
