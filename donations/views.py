"""Simple screens for donating food, listing food and requesting food."""

from datetime import date

import streamlit as st

from donations.service import (
    add_donation,
    complete_donation,
    get_available_donations,
    get_my_donations,
    get_my_requests,
    request_donation,
    respond_to_donation, 
    cancel_donation,
    edit_donation,
    get_donation_contact,
)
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
        location = st.text_input(
            "Pickup location",
            value=user.get("location") or "",
        )
        submitted = st.form_submit_button("Submit donation", type="primary")

    if submitted:
        errors = validate_donation(food_name, location)
        if errors:
            st.error(" ".join(errors))
            return

        ok, message = add_donation(
            user, food_name, quantity, unit, expiry_date, location
        )
        if ok:
            st.success(message)
        else:
            st.error(message)


def show_my_donations(user):
    st.subheader("My Donations")
    show_flash()
    donations = get_my_donations(user["id"])

    if not donations:
        st.info("You have not donated anything yet.")
        return

    for donation in donations:
        show_donation_card(donation, donor_actions=True)


def show_flash():
    """Show a one-time success message after a rerun."""
    message = st.session_state.pop("flash", None)
    if message:
        st.success(message)


def show_donation_card(
    donation,
    can_request=False,
    donor_actions=False,
    ngo_actions=False,
):
    status_labels = {
        "available": "Available",
        "requested": "Request pending",
        "accepted": "Accepted — pickup pending",
        "completed": "Completed",
        "cancelled": "Cancelled",
    }

    with st.container(border=True):
        st.markdown(f"**🍲 {donation['food_name']}**")
        st.write(
            f"📦 {donation['quantity']} {donation['unit']}  "
            f"|  ⏳ Expires: {donation['expiry_date']}"
        )
        st.write(f"📍 {donation['location']}  |  🙋 {donation['donor_name']}")
        st.caption(
            f"Status: {status_labels.get(donation['status'], donation['status'])}"
        )

        if donation["status"] == "requested":
            st.caption(
                f"Requested by: {donation.get('requested_by_name') or 'NGO'}"
            )

        if (
            donation["status"] == "accepted"
            and (donor_actions or ngo_actions)
        ):
            with st.expander("Contact details"):
                contact, error = get_donation_contact(donation["id"])

                if error:
                    st.error(error)
                elif contact:
                    st.write(f"**Name:** {contact['contact_name']}")
                    st.write(f"**Email:** {contact['contact_email']}")
                    st.write(
                        f"**Phone:** {contact.get('contact_phone') or 'Not added'}"
                    )

        if can_request and donation["status"] == "available":
            if st.button(
                "Request this food",
                key=f"req_{donation['id']}",
            ):
                ok, message = request_donation(donation["id"])
                if ok:
                    st.session_state["flash"] = message
                    st.rerun()
                else:
                    st.error(message)

        if donor_actions and donation["status"] == "available":
            with st.expander("Edit donation"):
                with st.form(f"edit_form_{donation['id']}"):
                    new_food_name = st.text_input(
                        "Food name",
                        value=donation["food_name"],
                        key=f"food_{donation['id']}",
                    )

                    col1, col2 = st.columns(2)
                    new_quantity = col1.number_input(
                        "Quantity",
                        min_value=1,
                        step=1,
                        value=int(donation["quantity"]),
                        key=f"quantity_{donation['id']}",
                    )

                    current_unit = donation["unit"]
                    unit_index = (
                        UNITS.index(current_unit)
                        if current_unit in UNITS
                        else 0
                    )
                    new_unit = col2.selectbox(
                        "Unit",
                        UNITS,
                        index=unit_index,
                        key=f"unit_{donation['id']}",
                    )

                    new_expiry = st.date_input(
                        "Expiry date",
                        value=date.fromisoformat(donation["expiry_date"]),
                        min_value=date.today(),
                        key=f"expiry_{donation['id']}",
                    )

                    new_location = st.text_input(
                        "Pickup location",
                        value=donation["location"],
                        key=f"location_{donation['id']}",
                    )

                    save_edit = st.form_submit_button("Save changes")

                if save_edit:
                    ok, message = edit_donation(
                        donation["id"],
                        new_food_name,
                        new_quantity,
                        new_unit,
                        new_expiry,
                        new_location,
                    )
                    if ok:
                        st.session_state["flash"] = message
                        st.rerun()
                    else:
                        st.error(message)

        if donor_actions and donation["status"] in ("available", "requested"):
            if st.button(
                "Cancel donation",
                key=f"cancel_{donation['id']}",
            ):
                ok, message = cancel_donation(donation["id"])
                if ok:
                    st.session_state["flash"] = message
                    st.rerun()
                else:
                    st.error(message)

        if donor_actions and donation["status"] == "requested":
            st.caption("An NGO has requested this donation.")
            col1, col2 = st.columns(2)

            if col1.button(
                "Accept request",
                key=f"accept_{donation['id']}",
            ):
                ok, message = respond_to_donation(donation["id"], True)
                if ok:
                    st.session_state["flash"] = message
                    st.rerun()
                else:
                    st.error(message)

            if col2.button(
                "Reject request",
                key=f"reject_{donation['id']}",
            ):
                ok, message = respond_to_donation(donation["id"], False)
                if ok:
                    st.session_state["flash"] = message
                    st.rerun()
                else:
                    st.error(message)

        if ngo_actions and donation["status"] == "accepted":
            if st.button(
                "Mark as completed",
                key=f"complete_{donation['id']}",
            ):
                ok, message = complete_donation(donation["id"])
                if ok:
                    st.session_state["flash"] = message
                    st.rerun()
                else:
                    st.error(message)


def show_available_donations():
    st.subheader("Available Donations")
    show_flash()

    col1, col2 = st.columns(2)
    food_name = col1.text_input("Search food name")
    location = col2.text_input("Filter by location")

    col3, col4 = st.columns(2)
    min_quantity = col3.number_input(
        "Minimum quantity (0 means any)",
        min_value=0,
        step=1,
        value=0,
    )

    filter_expiry = col4.checkbox("Filter by latest expiry date")
    expiry_before = None
    if filter_expiry:
        expiry_before = st.date_input(
            "Show food expiring on or before",
            min_value=date.today(),
        )

    donations = get_available_donations(
        food_name=food_name,
        location=location,
        min_quantity=min_quantity,
        expiry_before=expiry_before,
    )

    if not donations:
        st.info("No donations match these filters.")
        return

    for donation in donations:
        show_donation_card(donation, can_request=True)

def show_my_requests(user):
    st.subheader("My Requests")
    show_flash()
    donations = get_my_requests(user["id"])

    if not donations:
        st.info("You have not requested any food yet.")
        return

    for donation in donations:
        show_donation_card(donation, ngo_actions=True)