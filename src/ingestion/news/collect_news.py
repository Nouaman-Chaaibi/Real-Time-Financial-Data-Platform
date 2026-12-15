from ..consumer.database import get_connection
from .rss_client import fetch_all


def insert_articles(articles: list[dict]) -> int:
    """Insère les articles, ignore ceux déjà connus (même lien). Renvoie le nombre de nouveaux."""
    query = """
        INSERT INTO crypto_news (link, source, title, summary, published_timestamp)
        VALUES (%(link)s, %(source)s, %(title)s, %(summary)s, %(published_timestamp)s)
        ON CONFLICT (link) DO NOTHING;
    """
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM crypto_news")
            before = cursor.fetchone()[0]
            cursor.executemany(query, articles)
            cursor.execute("SELECT COUNT(*) FROM crypto_news")
            after = cursor.fetchone()[0]
        conn.commit()
    return after - before


if __name__ == "__main__":
    articles = fetch_all()
    new = insert_articles(articles)
    print(f"{len(articles)} articles reçus, {new} nouveaux")