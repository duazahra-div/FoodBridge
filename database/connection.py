import streamlit as st
from supabase import create_client


def get_supabase_client():
    # Har browser session ka apna client
    if "supabase_client" not in st.session_state:
        st.session_state["supabase_client"] = create_client(
            st.secrets["SUPABASE_URL"], st.secrets["SUPABASE_KEY"]
        )
    return st.session_state["supabase_client"]


def check_supabase_connection():
    try:
        get_supabase_client().table("users").select("id").limit(1).execute()
        return True, "Supabase connected successfully."
    except Exception as error:
        return False, f"Supabase connection failed: {error}"