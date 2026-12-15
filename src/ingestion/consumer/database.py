import psycopg

from ...config import (
    POSTGRES_HOST,
    POSTGRES_PORT,
    POSTGRES_DB,
    POSTGRES_USER,
    POSTGRES_PASSWORD,
)


def get_connection():
    """
    Crée une connexion à PostgreSQL.
    """
    return psycopg.connect(
        host=POSTGRES_HOST,
        port=POSTGRES_PORT,
        dbname=POSTGRES_DB,
        user=POSTGRES_USER,
        password=POSTGRES_PASSWORD,
    )


def insert_stock_price(data: dict):
    """
    Insère un prix d'action dans la table stock_prices.
    """

    query = """
        INSERT INTO stock_prices (
            symbol,
            current_price,
            open_price,
            high_price,
            low_price,
            previous_close,
            change_value,
            change_percent,
            market_timestamp
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (symbol, market_timestamp) DO NOTHING;
    """

    with get_connection() as conn:
        with conn.cursor() as cursor:

            cursor.execute(
                query,
                (
                    data["symbol"],
                    data["current_price"],
                    data["open_price"],
                    data["high_price"],
                    data["low_price"],
                    data["previous_close"],
                    data["change_value"],
                    data["change_percent"],
                    data["market_timestamp"],
                ),
            )

        conn.commit()

    print("Données enregistrées dans PostgreSQL.")


def insert_crypto_price(data: dict):
    """
    Insère un relevé en direct dans crypto_prices (idempotent).
    """
    query = """
        INSERT INTO crypto_prices (
            coin_id, price_usd, market_cap_usd, volume_24h_usd, price_timestamp
        )
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (coin_id, price_timestamp) DO NOTHING;
    """
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                query,
                (
                    data["coin_id"],
                    data["price_usd"],
                    data["market_cap_usd"],
                    data["volume_24h_usd"],
                    data["price_timestamp"],
                ),
            )
        conn.commit()


def insert_crypto_history(rows: list[tuple]):
    """
    Insère plusieurs points d'historique d'un coup (idempotent).
    """
    query = """
        INSERT INTO crypto_history (
            coin_id, price_timestamp, price_usd, market_cap_usd, volume_usd
        )
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (coin_id, price_timestamp) DO NOTHING;
    """
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.executemany(query, rows)
        conn.commit()


if __name__ == "__main__":
    try:
        conn = get_connection()
        print("Connexion PostgreSQL réussie !")
        conn.close()
    except Exception as e:
        print(e)
