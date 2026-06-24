def calculate_confidence(docs):

    if not docs:
        return 0

    confidence = min(
        95,
        70 + (len(docs) * 5)
    )

    return confidence
