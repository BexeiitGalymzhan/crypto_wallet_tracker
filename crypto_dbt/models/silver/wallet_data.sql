{{ config(materialized='incremental', unique_key='asset') }}

SELECT
    raw:fetched_at::TIMESTAMP_TZ                 AS fetched_at,
    value:asset::VARCHAR                         AS asset,
    value:free::FLOAT                            AS free,
    value:locked::FLOAT                          AS locked,
    value:free::FLOAT + value:locked::FLOAT      AS total
FROM {{ source('bronze', 'wallet_data_raw') }},
LATERAL FLATTEN(input => raw:data)

{%- if is_incremental() %}
WHERE raw:fetched_at::TIMESTAMP_TZ > (SELECT MAX(fetched_at) FROM {{ this }})
{% endif %}