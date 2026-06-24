def detect_hallucination(
    answer,
    verification_status
):

    if "Low Evidence" in verification_status:
        return "High "

    elif "Partially Verified" in verification_status:
        return "Medium "

    else:
        return "Low "