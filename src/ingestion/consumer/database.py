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

if __name__ == "__main__":
    try:
        conn = get_connection()
        print("Connexion PostgreSQL réussie !")
        conn.close()
    except Exception as e:
        print(e)