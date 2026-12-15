import torch
from transformers import AutoModelForSequenceClassification, AutoTokenizer

from src.config import FINBERT_MODEL
from src.ingestion.consumer.database import get_connection
from src.ml.sentiment import to_sentiment

BATCH_SIZE = 16


def load_model():
    tokenizer = AutoTokenizer.from_pretrained(FINBERT_MODEL)
    model = AutoModelForSequenceClassification.from_pretrained(FINBERT_MODEL)
    model.eval()                                   # mode inférence : pas d'entraînement
    return tokenizer, model


def score_titles(titles: list[str], tokenizer, model) -> list[dict]:
    """Une liste de titres en entrée, une liste de probabilités {étiquette: proba} en sortie."""
    inputs = tokenizer(titles, padding=True, truncation=True, max_length=128, return_tensors="pt")
    with torch.no_grad():                          # pas de calcul de gradient : plus rapide
        logits = model(**inputs).logits
    probs = torch.softmax(logits, dim=-1)
    labels = [model.config.id2label[i] for i in range(probs.shape[1])]
    return [dict(zip(labels, row.tolist())) for row in probs]


def fetch_unscored() -> list[tuple]:
    query = """
        SELECT n.link, n.title
        FROM crypto_news n
        LEFT JOIN news_sentiment s ON s.link = n.link
        WHERE s.link IS NULL;
    """
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query)
            return cursor.fetchall()


def save(rows: list[dict]):
    query = """
        INSERT INTO news_sentiment
            (link, label, p_positive, p_negative, p_neutral, sentiment_score, model_name)
        VALUES
            (%(link)s, %(label)s, %(p_positive)s, %(p_negative)s, %(p_neutral)s,
             %(sentiment_score)s, %(model_name)s)
        ON CONFLICT (link) DO NOTHING;
    """
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.executemany(query, rows)
        conn.commit()


if __name__ == "__main__":
    pending = fetch_unscored()
    print(f"{len(pending)} articles à scorer")
    if not pending:
        raise SystemExit

    tokenizer, model = load_model()
    results = []
    for start in range(0, len(pending), BATCH_SIZE):
        batch = pending[start:start + BATCH_SIZE]
        probs = score_titles([title for _, title in batch], tokenizer, model)
        for (link, _), p in zip(batch, probs):
            results.append({"link": link, "model_name": FINBERT_MODEL, **to_sentiment(p)})
        print(f"{min(start + BATCH_SIZE, len(pending))}/{len(pending)}")

    save(results)
    print(f"{len(results)} sentiments enregistrés")