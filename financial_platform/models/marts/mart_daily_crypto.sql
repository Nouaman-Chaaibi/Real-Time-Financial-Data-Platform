{{ config(materialized='table') }}

select
    coin_id,
    (price_at at time zone 'UTC')::date as price_date,
    avg(price_usd) as avg_price,
    max(price_usd) as max_price,
    min(price_usd) as min_price,
    count(*) as reading_count
from {{ ref('stg_crypto_prices') }}
group by
    coin_id,
    (price_at at time zone 'UTC')::date