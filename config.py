import streamlit as st

APP_NAME = "FoodBridge"
APP_TAGLINE = "Connecting surplus food with those who need it."


def missing_required_settings():
    required = ["SUPABASE_URL", "SUPABASE_KEY"]

    return [
        key for key in required
        if not st.secrets.get(key)
    ]