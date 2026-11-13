{{ config(materialized='view') }}

select
    id,
    symbol,
    current_price,
    open_price,
    high_price,
    low_price,
    previous_close,
    change_value,
    change_percent,
    to_timestamp(market_timestamp) as market_timestamp,
    created_at
from {{ source('postgres', 'stock_prices') }}