-- =====================================================
-- Real-Time Financial Data Platform
-- Initialisation de la base de données
-- =====================================================

CREATE TABLE IF NOT EXISTS stock_prices (
    id SERIAL PRIMARY KEY,

    -- Informations sur l'action
    symbol VARCHAR(10) NOT NULL,

    -- Données de marché
    current_price DOUBLE PRECISION NOT NULL,
    open_price DOUBLE PRECISION,
    high_price DOUBLE PRECISION,
    low_price DOUBLE PRECISION,
    previous_close DOUBLE PRECISION,

    -- Variation
    change_value DOUBLE PRECISION,
    change_percent DOUBLE PRECISION,

    -- Timestamp renvoyé par Finnhub
    market_timestamp BIGINT NOT NULL,

    -- Date d'insertion dans notre plateforme
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);