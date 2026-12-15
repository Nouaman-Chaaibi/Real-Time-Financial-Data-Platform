{{ config(materialized='view') }}

select
    id,
    coin_id,
    price_usd,
    market_cap_usd,
    volume_24h_usd,
    to_timestamp(price_timestamp) as price_at,
    created_at
from {{ source('postgres', 'crypto_prices') }}