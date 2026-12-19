"""Registration, login, logout and session handling (Supabase Auth)."""
import streamlit as st

from authentication.user_management import get_profile
from database.connection import get_supabase_client
from utils.validators import validate_email, validate_registration


def _friendly_auth_error(error: Exception) -> str:
    """Convert raw Supabase errors into messages a user can understand."""
    text = str(error).lower()
    if "invalid login credentials" in text:
        return "Incorrect email or password."
    if "already registered" in text or "already been registered" in text:
        return "An account with this email already exists."
    if "email not confirmed" in text:
        return "Please confirm your email before logging in."
    if "rate limit" in text:
        return "Too many attempts. Please wait a minute and try again."
    if "password" in text:
        return "Password is not acceptable. Use at least 8 characters."
    if "network" in text or "connect" in text or "timed out" in text:
        return "Cannot reach the server. Check your internet connection."
    return f"Authentication error: {error}"


def register_user(email, password, full_name, role, organization_name, location):
    """Create an account. Returns (ok: bool, message: str)."""

    errors = validate_registration(email, password, full_name, role, organization_name)

    if errors:
        return False, " ".join(errors)

    client = get_supabase_client()

    try:
        response = client.auth.sign_up({
            "email": email.strip().lower(),
            "password": password,
            "options": {
                "data": {
                    "full_name": full_name.strip(),
                    "role": role,
                    "organization_name": (organization_name or "").strip(),
                    "location": (location or "").strip(),
                }
            },
        })

        print("USER:", response.user)
        print("IDENTITIES:", response.user.identities if response.user else None)

    except Exception as error:
        return False, _friendly_auth_error(error)

    # Start clean: the user logs in explicitly after registering
    try:
        client.auth.sign_out()
    except Exception:
        pass

    return True, "Account created! You can now log in."


def login_user(email, password):
    """Log in. Returns (user_dict | None, message)."""
    if validate_email(email) or not password:
        return None, "Please enter a valid email and password."

    client = get_supabase_client()
    try:
        response = client.auth.sign_in_with_password({
            "email": email.strip().lower(),
            "password": password,
        })
    except Exception as error:
        return None, _friendly_auth_error(error)

    if response.user is None:
        return None, "Login failed. Please try again."

    try:
        profile = get_profile(response.user.id)
    except Exception as error:
        return None, f"Could not load your profile: {error}"

    if profile is None:
        client.auth.sign_out()
        return None, "Your profile was not found. Please contact support."

    user = {
        "id": profile["id"],
        "email": profile["email"],
        "role": profile["role"],
        "full_name": profile["full_name"],
        "organization_name": profile.get("organization_name"),
        "location": profile.get("location"),
        "phone": profile.get("phone") or "",
    }
    st.session_state["user"] = user
    return user, "Logged in successfully."


def logout_user():
    """Log out and clear this browser session's data."""
    try:
        get_supabase_client().auth.sign_out()
    except Exception:
        pass
    st.session_state.pop("user", None)
    st.session_state.pop("supabase_client", None)


def get_current_user():
    """Return the logged-in user dict, or None."""
    return st.session_state.get("user")


def has_role(*allowed_roles) -> bool:
    """UI-level role check. Real enforcement is done by database RLS policies."""
    user = get_current_user()
    return bool(user and user["role"] in allowed_roles)