import mysql.connector
import streamlit as st


def get_connection():
    """
    Return a MySQL connection using credentials from st.secrets.

    Keys required in .streamlit/secrets.toml (local)
    or Render Environment Variables (deployed):

        API_KEY                  = "your_gemini_key"
        DATABASE_HOST            = "your_db_host"
        DATABASE_USER            = "your_db_user"
        DATABASE_ROOT_PASSWORD   = "your_db_password"
        DATABASE_NAME            = "insightragx"
    """
    conn = mysql.connector.connect(
        host=st.secrets["DATABASE_HOST"],
        user=st.secrets["DATABASE_USER"],
        password=st.secrets["DATABASE_ROOT_PASSWORD"],
        database=st.secrets["DATABASE_NAME"]
    )

    return conn
