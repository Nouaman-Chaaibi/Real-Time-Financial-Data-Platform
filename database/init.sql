-- =====================================================
-- Real-Time Financial Data Platform
-- Initialisation de la base de données
-- =====================================================

-- Actions (Finnhub) : pipeline existant
CREATE TABLE IF NOT EXISTS stock_prices (
    id SERIAL PRIMARY KEY,
    symbol VARCHAR(10) NOT NULL,
    current_price DOUBLE PRECISION NOT NULL,
    open_price DOUBLE PRECISION,
    high_price DOUBLE PRECISION,
    low_price DOUBLE PRECISION,
    previous_close DOUBLE PRECISION,
    change_value DOUBLE PRECISION,
    change_percent DOUBLE PRECISION,
    market_timestamp BIGINT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_stock_prices_symbol_market_timestamp UNIQUE (symbol, market_timestamp)
);

-- Cryptomonnaies : relevés en direct (CoinGecko /simple/price, toutes les 5 min)
CREATE TABLE IF NOT EXISTS crypto_prices (
    id BIGSERIAL PRIMARY KEY,
    coin_id TEXT NOT NULL,
    price_usd DOUBLE PRECISION NOT NULL,
    market_cap_usd DOUBLE PRECISION,
    volume_24h_usd DOUBLE PRECISION,
    price_timestamp BIGINT NOT NULL,          -- last_updated_at de CoinGecko, secondes Unix
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_crypto_prices UNIQUE (coin_id, price_timestamp)
);

-- Cryptomonnaies : historique journalier (CoinGecko /market_chart, chargé une fois)
CREATE TABLE IF NOT EXISTS crypto_history (
    coin_id TEXT NOT NULL,
    price_timestamp BIGINT NOT NULL,          -- secondes Unix
    price_usd DOUBLE PRECISION NOT NULL,
    market_cap_usd DOUBLE PRECISION,
    volume_usd DOUBLE PRECISION,
    PRIMARY KEY (coin_id, price_timestamp)
);