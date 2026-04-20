{{ config(materialized='incremental', unique_key='asset', tags='silver') }}

WITH deduplicated AS (
    SELECT
        raw:fetched_at::TIMESTAMP_TZ                    AS fetched_at,
        value:asset::VARCHAR                            AS asset,
        value:free::FLOAT                               AS free,
        value:locked::FLOAT                             AS locked,
        value:free::FLOAT + value:locked::FLOAT         AS total,
        ROW_NUMBER() OVER (
            PARTITION BY value:asset::VARCHAR
            ORDER BY raw:fetched_at::TIMESTAMP_TZ DESC
        ) AS rn
    FROM {{ source('bronze', 'wallet_data_raw') }},
    LATERAL FLATTEN(input => raw:data)
    WHERE value:free::FLOAT + value:locked::FLOAT > 0
    {%- if is_incremental() %}
    AND raw:fetched_at::TIMESTAMP_TZ > (SELECT MAX(fetched_at) FROM {{ this }})
    {% endif %}
)

SELECT fetched_at, asset, free, locked, total
FROM deduplicated
WHERE rn = 1