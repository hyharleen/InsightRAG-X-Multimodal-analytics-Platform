import streamlit as st

# -------------------------------------------------------
# All credentials loaded exclusively from st.secrets.
#
# Local development  → .streamlit/secrets.toml
# Render deployment  → Environment Variables in Render dashboard
#                      (Streamlit reads them via st.secrets automatically)
# -------------------------------------------------------

GEMINI_API_KEY: str = st.secrets["API_KEY"]

if not GEMINI_API_KEY or not str(GEMINI_API_KEY).strip():
    raise ValueError(
        "API_KEY is missing from Streamlit secrets. "
        "Add it to .streamlit/secrets.toml for local dev, "
        "or to Environment Variables on Render for deployment."
    )

GEMINI_API_KEY = str(GEMINI_API_KEY).strip()
