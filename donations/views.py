"""Simple screens for donating food, listing food and requesting food."""
from datetime import date

import streamlit as st

from donations.service import add_donation
from utils.validators import validate_donation

UNITS = ["plates", "kg", "packets", "pieces"]


def show_donation_form(user):
    st.subheader("Donate Food")
    with st.form("donation_form"):
        food_name = st.text_input("Food name")
        col1, col2 = st.columns(2)
        quantity = col1.number_input("Quantity", min_value=1, step=1)
        unit = col2.selectbox("Unit", UNITS)
        expiry_date = st.date_input("Expiry date", min_value=date.today())
        location = st.text_input("Pickup location", value=user.get("location") or "")
        submitted = st.form_submit_button("Submit donation", type="primary")
    if submitted:
        errors = validate_donation(food_name, location)
        if errors:
            st.error(" ".join(errors))
            return
        ok, message = add_donation(user, food_name, quantity, unit, expiry_date, location)
        if ok:
            st.success(message)
        else:
            st.error(message)