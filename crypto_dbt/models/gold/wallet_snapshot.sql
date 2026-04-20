{{ config(materialized='table') }}

SELECT
    w.asset,
    w.total                                AS amount_held,
    l.symbol,
    l.name,
    l.current_price,
    l.market_cap_rank,
    w.total * l.current_price              AS current_value_usd,
    l.price_change_pct_24h,
    w.total * l.price_change_24h           AS pnl_24h_usd,
    l.fetched_at                           AS price_as_of
FROM {{ ref("wallet_data") }} w
LEFT JOIN {{ ref('latest_prices') }} l
    ON lower(w.asset) = l.symbol OR lower(w.asset) = l.coin_id
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY w.asset 
    ORDER BY l.fetched_at DESC
) = 1