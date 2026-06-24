def verify_answer(answer, context):

    answer = answer.lower()
    context = context.lower()

    words = answer.split()

    match_count = 0

    for word in words:

        if len(word) > 4 and word in context:
            match_count += 1

    if match_count >= 5:
        return "Verified "

    elif match_count >= 2:
        return "Partially Verified "

    else:
        return "Low Evidence "