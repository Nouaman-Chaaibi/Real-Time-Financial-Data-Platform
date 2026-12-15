import os
from dotenv import load_dotenv

# Charge les variables du fichier .env
load_dotenv()

# API Finnhub
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")
FINNHUB_BASE_URL = "https://finnhub.io/api/v1"

# API CoinGecko
COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY")
COINGECKO_BASE_URL = "https://api.coingecko.com/api/v3"

# Kafka : topic des cryptomonnaies
KAFKA_TOPIC_CRYPTO = "crypto_prices"

# Kafka : topic de test pour rejouer l'historique (ne pas mélanger avec les données en direct)
KAFKA_TOPIC_REPLAY = "crypto_replay"

# Interrogation de CoinGecko : toutes les 5 minutes (limite : 10 000 appels/mois)
POLL_INTERVAL_SECONDS = 300

# 20 monnaies suivies (identifiants CoinGecko)
COIN_IDS = [
    "bitcoin", "ethereum", "solana", "ripple", "cardano",
    "dogecoin", "polkadot", "avalanche-2", "chainlink", "litecoin",
    "binancecoin", "tron", "stellar", "monero", "cosmos",
    "uniswap", "near", "algorand", "bitcoin-cash", "ethereum-classic",
]

# Kafka
KAFKA_BOOTSTRAP_SERVER = os.getenv("KAFKA_BOOTSTRAP_SERVER", "localhost:9092")
KAFKA_TOPIC = "stock_prices"

# PostgreSQL
POSTGRES_HOST = os.getenv("POSTGRES_HOST")
POSTGRES_PORT = os.getenv("POSTGRES_PORT")
POSTGRES_DB = os.getenv("POSTGRES_DB")
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")

# MinIO
MINIO_ROOT_USER = os.getenv("MINIO_ROOT_USER")
MINIO_ROOT_PASSWORD = os.getenv("MINIO_ROOT_PASSWORD")

# Stocks suivis
STOCK_SYMBOLS = [
    "AAPL",
    "TSLA",
    "MSFT",
]

# Actualités crypto (flux RSS, sans clé)
NEWS_FEEDS = {
    "cointelegraph": "https://cointelegraph.com/rss",
    "coindesk": "https://www.coindesk.com/arc/outboundfeeds/rss/?outputType=xml",
    "decrypt": "https://decrypt.co/feed",
}

# Modèle de sentiment (Hugging Face)
FINBERT_MODEL = "ProsusAI/finbert"
