{{ config(materialized='view') }}

select
    coin_id,
    price_usd,
    market_cap_usd,
    volume_usd,
    to_timestamp(price_timestamp) as price_at
from {{ source('postgres', 'crypto_history') }}