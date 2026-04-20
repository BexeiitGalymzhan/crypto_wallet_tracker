{{ config(materialized='incremental', unique_key=['coin_id', 'fetched_at']) }}

SELECT
    raw:fetched_at::TIMESTAMP_TZ                        AS fetched_at,
    value:id::VARCHAR                                   AS coin_id,
    value:symbol::VARCHAR                               AS symbol,
    value:name::VARCHAR                                 AS name,
    value:market_cap_rank::INT                          AS market_cap_rank,
    value:current_price::FLOAT                          AS current_price,
    value:market_cap::FLOAT                             AS market_cap,
    value:total_volume::FLOAT                           AS total_volume,
    value:high_24h::FLOAT                               AS high_24h,
    value:low_24h::FLOAT                                AS low_24h,
    value:price_change_24h::FLOAT                       AS price_change_24h,
    value:price_change_percentage_24h::FLOAT            AS price_change_pct_24h,
    value:market_cap_change_24h::FLOAT                  AS market_cap_change_24h,
    value:market_cap_change_percentage_24h::FLOAT       AS market_cap_change_pct_24h,
    value:circulating_supply::FLOAT                     AS circulating_supply,
    value:max_supply::FLOAT                             AS max_supply,
    value:last_updated::TIMESTAMP_TZ                    AS last_updated
FROM {{ source('bronze', 'market_data_raw') }},
LATERAL FLATTEN(input => raw:data)

{%- if is_incremental() %}
WHERE raw:fetched_at::TIMESTAMP_TZ > (SELECT MAX(fetched_at) FROM {{ this }})
{% endif %}