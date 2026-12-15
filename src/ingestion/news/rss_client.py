import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

import requests

from ...config import NEWS_FEEDS

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; financial-data-platform/1.0)"}


def parse_rss(xml_text: str, source: str) -> list[dict]:
    """Transforme un flux RSS en liste d'articles (une fonction pure, facile à tester)."""
    root = ET.fromstring(xml_text)
    articles = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        if not title or not link:
            continue                                   # article inutilisable : on l'ignore

        published = None
        pub_date = item.findtext("pubDate")
        if pub_date:
            try:
                published = int(parsedate_to_datetime(pub_date).timestamp())
            except (TypeError, ValueError):
                published = None                       # date illisible : on garde l'article sans date

        articles.append({
            "source": source,
            "title": title,
            "summary": (item.findtext("description") or "").strip() or None,
            "link": link,
            "published_timestamp": published,
        })
    return articles


def fetch_feed(source: str, url: str) -> list[dict]:
    response = requests.get(url, headers=HEADERS, timeout=15)
    response.raise_for_status()
    return parse_rss(response.text, source)


def fetch_all() -> list[dict]:
    """Interroge tous les flux. Si l'un échoue, les autres continuent."""
    articles = []
    for source, url in NEWS_FEEDS.items():
        try:
            items = fetch_feed(source, url)
            print(f"{source} : {len(items)} articles")
            articles.extend(items)
        except Exception as e:
            print(f"{source} : erreur -> {e}")
    return articles