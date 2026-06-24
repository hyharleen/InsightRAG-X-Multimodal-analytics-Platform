import pandas as pd


def calculate_metrics(df):

    if df.empty:

        return {
            "accuracy": 0,
            "helpful_percent": 0,
            "avg_confidence": 0
        }

    helpful = len(
        df[df["feedback"] == "Helpful"]
    )

    total = len(df)

    helpful_percent = round(
        (helpful / total) * 100,
        2
    )

    if "confidence" in df.columns:
        numeric_conf = pd.to_numeric(df["confidence"], errors="coerce")
        avg_confidence = round(numeric_conf.mean(), 2)
    else:
        avg_confidence = 0.0

    return {
        "accuracy": helpful_percent,
        "helpful_percent": helpful_percent,
        "avg_confidence": avg_confidence
    }
