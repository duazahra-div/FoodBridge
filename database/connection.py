import streamlit as st
from supabase import create_client


@st.cache_resource
def get_supabase_client():
    url = st.secrets["SUPABASE_URL"]
    key = st.secrets["SUPABASE_KEY"]

    return create_client(url, key)


def check_supabase_connection():
    try:
        client = get_supabase_client()
        client.table("users").select("id").limit(1).execute()
        return True, "Supabase connected successfully."

    except Exception as error:
        return False, f"Supabase connection failed: {error}"