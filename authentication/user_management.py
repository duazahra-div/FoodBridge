"""Profile read/update helpers (table: users)."""
from database.connection import get_supabase_client


def get_profile(user_id: str):
    """Return the user's profile dict, or None if not found."""
    client = get_supabase_client()
    response = client.table("users").select("*").eq("id", user_id).execute()
    return response.data[0] if response.data else None


def update_profile(user_id: str, full_name: str, organization_name: str, location: str):
    """Update editable profile fields. Returns (ok: bool, message: str).

    The database only allows these three columns to change (see schema.sql).
    """
    if not full_name or not full_name.strip():
        return False, "Full name cannot be empty."
    try:
        client = get_supabase_client()
        response = (
            client.table("users")
            .update({
                "full_name": full_name.strip(),
                "organization_name": (organization_name or "").strip() or None,
                "location": (location or "").strip() or None,
            })
            .eq("id", user_id)
            .execute()
        )
        if not response.data:
            return False, "Profile was not updated. Please log in again."
        return True, "Profile updated successfully."
    except Exception as error:
        return False, f"Could not update profile: {error}"