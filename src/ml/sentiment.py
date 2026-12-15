def to_sentiment(probs: dict) -> dict:
    """
    probs : {"positive": 0.7, "negative": 0.1, "neutral": 0.2}
    Renvoie l'étiquette (la plus probable) et un score entre -1 et +1.
    """
    probs = {name.lower(): float(value) for name, value in probs.items()}
    label = max(probs, key=probs.get)
    return {
        "label": label,
        "p_positive": probs["positive"],
        "p_negative": probs["negative"],
        "p_neutral": probs["neutral"],
        "sentiment_score": probs["positive"] - probs["negative"],
    }