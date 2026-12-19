"""FoodBridge entry point (Phase 2: authentication)."""
import streamlit as st
from donations.views import show_flash, show_my_requests
from donations.views import show_donation_form
from donations.views import show_donation_form, show_my_donations, show_available_donations
from authentication.auth import get_current_user, login_user, logout_user, register_user
from authentication.user_management import update_profile
from config import APP_NAME, APP_TAGLINE, missing_required_settings
from database.connection import check_supabase_connection
from utils.validators import REGISTERABLE_ROLES, ROLE_LABELS

st.set_page_config(page_title=APP_NAME, page_icon="🌱", layout="wide")

st.markdown(
    """
    <style>
    .fb-title { color: #2E7D32; font-size: 2.6rem; font-weight: 800; margin-bottom: 0; }
    .fb-tagline { color: #555; font-size: 1.1rem; margin-top: 0; }
    .fb-badge { background: #E8F5E9; color: #2E7D32; padding: 4px 12px;
                border-radius: 12px; font-weight: 600; }
    </style>
    """,
    unsafe_allow_html=True,
)


def show_header():
    st.markdown(
        f"""
        <div style="
            padding: 1.2rem 1.5rem;
            margin-bottom: 1rem;
            border: 1px solid rgba(128, 128, 128, 0.25);
            border-radius: 16px;
            text-align: center;
        ">
            <div style="font-size: 2rem; font-weight: 750;">
                🌱 FoodBridge
            </div>
            <div style="font-size: 1rem; opacity: 0.8; margin-top: 0.25rem;">
                Connecting surplus food with those who need it.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_auth_page():
    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary")
        if submitted:
            user, message = login_user(email, password)
            if user:
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            full_name = st.text_input("Full name")
            reg_email = st.text_input("Email", key="reg_email")
            reg_password = st.text_input("Password (min 8 characters)", type="password", key="reg_pw")
            role = st.selectbox(
                "I am a...",
                options=list(REGISTERABLE_ROLES.keys()),
                format_func=lambda r: REGISTERABLE_ROLES[r],
            )
            organization = st.text_input("Organization name (required for providers and NGOs)")
            location = st.text_input("City / Location")
            submitted = st.form_submit_button("Create account", type="primary")
        if submitted:
            ok, message = register_user(reg_email, reg_password, full_name, role, organization, location)
            if ok:
                st.success(message)
            else:
                st.error(message)


def show_dashboard(user):
    with st.sidebar:
        st.markdown(f"**{user['full_name']}**")
        st.markdown(f'<span class="fb-badge">{ROLE_LABELS[user["role"]]}</span>', unsafe_allow_html=True)
        st.caption(user["email"])
        if st.button("Log out"):
            logout_user()
            st.rerun()

    with st.container(border=True):
     left, right = st.columns([3, 1])

    with left:
        st.markdown(f"## Welcome, {user['full_name']}!")
        st.caption("Together, let’s connect surplus food with people who need it.")

    with right:
        st.caption("YOUR ACCOUNT")
        st.markdown(f"### {ROLE_LABELS[user['role']]}")
    if user["role"] in ("provider", "individual"):
        donate_tab, mine_tab = st.tabs(["Donate Food", "My Donations"])

        with donate_tab:
            show_donation_form(user)

        with mine_tab:
            show_my_donations(user)

    elif user["role"] == "ngo":
        avail_tab, req_tab = st.tabs(["Available Donations", "My Requests"])
        with avail_tab:
            show_flash()
            show_available_donations()
        with req_tab:
            show_my_requests(user)
    else:
        st.info("Admin panel baad mein aayega.")
    with st.expander("My profile"):
        with st.form("profile_form"):
            new_name = st.text_input("Full name", value=user["full_name"])
            new_org = st.text_input("Organization name", value=user.get("organization_name") or "")
            new_loc = st.text_input("Location", value=user.get("location") or "")
            new_phone = st.text_input("Phone number", value=user.get("phone") or "")
            saved = st.form_submit_button("Save changes")
        if saved:
            ok, message = update_profile(
    user["id"], new_name, new_org, new_loc, new_phone
)
            if ok:
                user["full_name"] = new_name.strip()
                user["organization_name"] = new_org.strip() or None
                user["location"] = new_loc.strip() or None
                user["phone"] = new_phone.strip()
                st.session_state["user"] = user
                st.success(message)
            else:
                st.error(message)


def main():
    show_header()

    missing = missing_required_settings()
    if missing:
        st.error(f"Missing settings in .streamlit/secrets.toml: {', '.join(missing)}")
        return
    ok, message = check_supabase_connection()
    if not ok:
        st.error(message)
        return

    user = get_current_user()
    if user:
        show_dashboard(user)
    else:
        show_auth_page()


main()