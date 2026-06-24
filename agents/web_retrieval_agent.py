import requests


def web_search(query):

    try:

        url = "https://api.duckduckgo.com/"

        params = {
            "q": query,
            "format": "json",
            "no_html": "1"
        }

        response = requests.get(url, params=params, timeout=10)

        response.raise_for_status()

        data = response.json()

        abstract = data.get("AbstractText", "").strip()

        if abstract:
            return abstract

        related = data.get("RelatedTopics", [])

        for topic in related:
            if isinstance(topic, dict) and topic.get("Text"):
                return topic["Text"]

        return "No web result found"

    except Exception as e:

        return f"Web Search Error: {str(e)}"
