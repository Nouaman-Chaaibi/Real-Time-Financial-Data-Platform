import sys

import pandas as pd

from src.ingestion.consumer.database import get_connection

PATH = "data/ml/sentiment_review.csv"
LABELS = ["positive", "negative", "neutral"]

if sys.argv[1:] == ["export"]:
    # On n'exporte PAS l'avis du modèle, pour ne pas influencer ton jugement
    with get_connection() as conn:
        df = pd.read_sql(
            "SELECT link, title FROM crypto_news ORDER BY random() LIMIT 40", conn
        )
    df["my_label"] = ""
    df.to_csv(PATH, index=False, encoding="utf-8-sig")
    print(f"Fichier écrit : {PATH}")
    print("Remplis la colonne my_label avec : positive, negative ou neutral.")
else:
    mine = pd.read_csv(PATH)
    mine = mine[mine["my_label"].isin(LABELS)]
    with get_connection() as conn:
        model = pd.read_sql("SELECT link, label AS model_label FROM news_sentiment", conn)
    df = mine.merge(model, on="link")
    print(f"{len(df)} titres annotés")
    print(f"Accord modèle / moi : {(df['model_label'] == df['my_label']).mean():.0%}")
    print(pd.crosstab(df["my_label"], df["model_label"]))