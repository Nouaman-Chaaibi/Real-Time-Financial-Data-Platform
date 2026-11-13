{{ config(materialized='table') }}

select
    symbol,
    (market_timestamp at time zone 'UTC')::date as price_date,
    avg(current_price) as avg_price,
    max(current_price) as max_price,
    min(current_price) as min_price,
    count(*) as reading_count
from {{ ref('stg_stock_prices') }}
group by
    symbol,
    (market_timestamp at time zone 'UTC')::date