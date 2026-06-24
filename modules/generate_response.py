import time
from google import genai
from google.genai import errors as genai_errors
from config import GEMINI_API_KEY

# Ordered list of models to try — first available one wins
_MODELS = [
    "gemini-2.5-flash-lite",
    "gemma-4-26b-a4b-it",
    "gemma-4-31b-it",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
]

# Seconds to wait between retries on 503
_RETRY_DELAYS = [2, 5, 10]


def _call_once(client, model: str, prompt: str) -> str:
    """Single attempt — raises on any error."""
    response = client.models.generate_content(
        model=model,
        contents=prompt
    )
    return response.text.strip()


def generate_answer(context: str, question: str) -> str:
    """
    Generate a grounded answer using Gemini.

    Strategy:
    1. Try each model in _MODELS in order.
    2. On 503 (overloaded): retry the same model up to 3 times
       with backoff, then move to the next model.
    3. On 4xx (quota / auth / bad request): return immediately
       with a user-friendly message — no retry.
    4. If all models fail: return a clear unavailability message.
    """
    client = genai.Client(api_key=GEMINI_API_KEY)

    prompt = f"""Answer ONLY using the context below.

Context:
{context}

Question:
{question}

If the answer is not present in the context, say exactly:
'Information not found in uploaded document.'"""

    for model in _MODELS:
        for attempt, delay in enumerate([0] + _RETRY_DELAYS):
            if delay:
                time.sleep(delay)
            try:
                return _call_once(client, model, prompt)

            except genai_errors.ServerError:
                # 503 — overloaded, retry same model then move on
                if attempt < len(_RETRY_DELAYS):
                    continue
                else:
                    break   # exhausted retries, try next model

            except genai_errors.ClientError as e:
                code = getattr(e, "code", None)
                if code == 429:
                    # Quota exhausted on this model — skip to next model
                    break
                # Any other 4xx (401, 403, 400) — not retriable at all
                return _handle_client_error(e)

            except Exception as e:
                return (
                    f"⚠️ Unexpected error: {type(e).__name__}: "
                    f"{str(e)[:200]}"
                )

    # Every model and every retry failed
    return (
        "⚠️ Gemini AI is currently experiencing high demand across all models. "
        "This is a temporary issue on Google's side. "
        "Please wait 1–2 minutes and try again."
    )


def _handle_client_error(e: genai_errors.ClientError) -> str:
    """Return a clean user-facing message for 4xx API errors."""
    code   = getattr(e, "code",   None)
    status = getattr(e, "status", "")

    if code == 429 or "RESOURCE_EXHAUSTED" in str(status):
        return (
            "⚠️ Gemini API quota exceeded. "
            "Please generate a new key at https://aistudio.google.com/apikey "
            "and update GEMINI_API_KEY in your Streamlit secrets."
        )
    elif code in (401, 403) or "PERMISSION_DENIED" in str(status):
        return (
            "⚠️ Gemini API key is invalid or unauthorised. "
            "Please generate a new key at https://aistudio.google.com/apikey "
            "and update GEMINI_API_KEY in your Streamlit secrets."
        )
    elif code == 400:
        return "⚠️ Bad request sent to Gemini API. Please check your inputs."
    else:
        return (
            f"⚠️ Gemini API error {code}: {status}. "
            "Please try again later."
        )
