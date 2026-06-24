def detect_fake_information(answer):

    suspicious_words = [
        "rumour",
        "fake",
        "unverified",
        "unknown source",
        "may be true",
        "possibly"
    ]

    score = 100

    for word in suspicious_words:

        if word.lower() in answer.lower():

            score -= 15

    score = max(0, score)

    if score >= 80:
        status = "Trusted"

    elif score >= 60:
        status = "Moderately Reliable"

    else:
        status = "Potentially Misleading"

    return score, status
