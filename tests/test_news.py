import pytest

from src.ingestion.news.rss_client import parse_rss
from src.ml.sentiment import to_sentiment

SAMPLE_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Test</title>
  <item>
    <title>Bitcoin jumps 5% after ETF news</title>
    <link>https://example.com/a</link>
    <pubDate>Mon, 14 Dec 2026 10:00:00 +0000</pubDate>
    <description>Résumé de test</description>
  </item>
  <item>
    <title>Article sans lien</title>
  </item>
  <item>
    <title>Date illisible</title>
    <link>https://example.com/b</link>
    <pubDate>pas une date</pubDate>
  </item>
</channel></rss>"""


def test_parse_rss_extrait_les_articles_valides():
    articles = parse_rss(SAMPLE_RSS, "test")
    assert len(articles) == 2                       # l'article sans lien est ignoré
    first = articles[0]
    assert first["title"] == "Bitcoin jumps 5% after ETF news"
    assert first["link"] == "https://example.com/a"
    assert first["source"] == "test"
    assert first["published_timestamp"] == 1_797_242_400   # 14 décembre 2026, 10:00 UTC


def test_parse_rss_date_illisible_donne_none():
    articles = parse_rss(SAMPLE_RSS, "test")
    assert articles[1]["published_timestamp"] is None


def test_to_sentiment_choisit_la_classe_la_plus_probable():
    row = to_sentiment({"Positive": 0.7, "negative": 0.1, "neutral": 0.2})
    assert row["label"] == "positive"
    assert row["sentiment_score"] == pytest.approx(0.6)


def test_to_sentiment_negatif():
    row = to_sentiment({"positive": 0.05, "negative": 0.85, "neutral": 0.10})
    assert row["label"] == "negative"
    assert row["sentiment_score"] < 0