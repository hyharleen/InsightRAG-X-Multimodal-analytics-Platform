def classify_query(query):

    query = query.lower()

    if "summarize" in query or "summary" in query:
        return "Summarize"

    elif "compare" in query or "difference" in query:
        return "Compare"

    elif "analyze" in query or "analysis" in query:
        return "Analyze"

    elif "report" in query:
        return "Generate Report"

    elif "explain" in query or "what is" in query or "how does" in query:
        return "Explain"

    else:
        return "General Question"
