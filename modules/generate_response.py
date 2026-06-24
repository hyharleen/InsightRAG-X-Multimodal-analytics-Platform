from google import genai
from google.genai import errors as genai_errors
from config import GEMINI_API_KEY

_MODEL = "gemini-2.5-flash"


def generate_answer(
    context,
    question
):

    # Initialise client inside function so it always picks up the latest key
    client = genai.Client(api_key=GEMINI_API_KEY)

    prompt = f"""
    Answer ONLY using the context below.

    Context:
    {context}

    Question:
    {question}

    If answer is not present in context,
    say:
    'Information not found in uploaded document.'
    """

    try:
        response = client.models.generate_content(
            model=_MODEL,
            contents=prompt
        )

        return response.text.strip()

    except genai_errors.ClientError as e:
        code = getattr(e, 'code', None)
        status = getattr(e, 'status', '')

        if code == 429 or 'RESOURCE_EXHAUSTED' in str(status):
            return (
                "⚠️ Gemini API quota exceeded. "
                "Please generate a new key at https://aistudio.google.com/apikey "
                "and update GEMINI_API_KEY in your .env file."
            )
        elif code in (401, 403) or 'PERMISSION_DENIED' in str(status):
            return (
                "⚠️ Gemini API key is invalid or unauthorised. "
                "Please generate a new key at https://aistudio.google.com/apikey "
                "and update GEMINI_API_KEY in your .env file."
            )
        elif code == 400:
            return "⚠️ Bad request sent to Gemini API. Please check your inputs."
        else:
            return f"⚠️ Gemini API error {code}: {status}. Please try again later."

    except Exception as e:
        return f"⚠️ Unexpected error: {type(e).__name__}: {str(e)[:200]}"
