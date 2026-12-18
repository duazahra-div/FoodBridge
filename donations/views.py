"""Simple screens for donating food, listing food and requesting food."""
from datetime import date

import streamlit as st
from donations.service import get_my_requests, request_donation
from donations.service import add_donation, get_available_donations, get_my_donations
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


def show_my_donations(user):
    st.subheader("My Donations")
    donations = get_my_donations(user["id"])
    if not donations:
        st.info("You have not donated anything yet.")
    for d in donations:
        show_donation_card(d)

def show_flash():
    """Ek baar dikhne wala success message (rerun ke baad)."""
    message = st.session_state.pop("flash", None)
    if message:
        st.success(message)


def show_donation_card(d, can_request=False):
    with st.container(border=True):
        st.markdown(f"**🍲 {d['food_name']}**")
        st.write(f"📦 {d['quantity']} {d['unit']}  |  ⏳ Expires: {d['expiry_date']}")
        st.write(f"📍 {d['location']}  |  🙋 {d['donor_name']}")
        if d["status"] == "requested":
            st.caption(f"✅ Requested by {d['requested_by_name']}")
        if can_request and st.button("Request this food", key=f"req_{d['id']}"):
            ok, message = request_donation(d["id"])
            if ok:
                st.session_state["flash"] = message
                st.rerun()
            else:
                st.error(message)


def show_available_donations():
    st.subheader("Available Donations")
    donations = get_available_donations()
    if not donations:
        st.info("No food available right now. Please check again later.")
    for d in donations:
        show_donation_card(d, can_request=True)


def show_my_requests(user):
    st.subheader("My Requests")
    donations = get_my_requests(user["id"])
    if not donations:
        st.info("You have not requested any food yet.")
    for d in donations:
        show_donation_card(d)
