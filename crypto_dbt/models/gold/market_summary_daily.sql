{{ config(materialized='incremental', unique_key=['coin_id', 'date'], tags="daily" )}}

WITH daily_windows AS (
    SELECT
        coin_id,
        symbol,
        name,
        DATE(fetched_at)                AS date,
        current_price,
        total_volume,
        market_cap,
        FIRST_VALUE(current_price) OVER (
            PARTITION BY coin_id, DATE(fetched_at)
            ORDER BY fetched_at
        )                               AS open_price,
        LAST_VALUE(current_price) OVER (
            PARTITION BY coin_id, DATE(fetched_at)
            ORDER BY fetched_at
            ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
        )                               AS close_price,
        LAST_VALUE(total_volume) OVER (
            PARTITION BY coin_id, DATE(fetched_at)
            ORDER BY fetched_at
            ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING
        )                               AS last_volume

    FROM {{ ref('market_data') }}

    {%- if is_incremental() %}
    WHERE DATE(fetched_at) >= (SELECT MAX(date) FROM {{ this }})
    {% endif %}
)

SELECT
    coin_id,
    symbol,
    name,
    date,
    MAX(open_price)     AS open_price,
    MAX(close_price)    AS close_price,
    MAX(current_price)  AS high_price,
    MIN(current_price)  AS low_price,
    AVG(current_price)  AS avg_price,
    MAX(last_volume)    AS total_volume,
    AVG(market_cap)     AS avg_market_cap
FROM daily_windows
GROUP BY coin_id, symbol, name, date