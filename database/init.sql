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

-- Actualités crypto : données brutes (RSS)
CREATE TABLE IF NOT EXISTS crypto_news (
    link TEXT PRIMARY KEY,                    -- l'URL identifie l'article : clé naturelle d'idempotence
    source TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT,
    published_timestamp BIGINT,               -- secondes Unix (NULL si la date est illisible)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sentiment calculé par FinBERT (donnée enrichie, séparée du brut)
CREATE TABLE IF NOT EXISTS news_sentiment (
    link TEXT PRIMARY KEY REFERENCES crypto_news(link),
    label TEXT NOT NULL,                      -- positive / negative / neutral
    p_positive DOUBLE PRECISION NOT NULL,
    p_negative DOUBLE PRECISION NOT NULL,
    p_neutral DOUBLE PRECISION NOT NULL,
    sentiment_score DOUBLE PRECISION NOT NULL,   -- p_positive - p_negative, entre -1 et +1
    model_name TEXT NOT NULL,
    scored_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);