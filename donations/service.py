"""Donation database functions (table: donations)."""
from datetime import date

from database.connection import get_supabase_client


def add_donation(user, food_name, quantity, unit, expiry_date, location):
    """Save a new donation. Returns (ok, message)."""
    try:
        get_supabase_client().table("donations").insert({
            "donor_id": user["id"],
            "donor_name": user.get("organization_name") or user["full_name"],
            "food_name": food_name.strip(),
            "quantity": int(quantity),
            "unit": unit,
            "expiry_date": str(expiry_date),
            "location": location.strip(),
        }).execute()
        return True, "Donation submitted successfully!"
    except Exception as error:
        return False, f"Could not save donation: {error}"

def get_my_donations(donor_id):
    """All donations made by this donor (newest first)."""
    response = (
        get_supabase_client().table("donations").select("*")
        .eq("donor_id", donor_id)
        .order("created_at", desc=True)
        .execute()
    )
    return response.data


def get_available_donations():
    """Donations that are still available and not expired."""
    response = (
        get_supabase_client().table("donations").select("*")
        .eq("status", "available")
        .gte("expiry_date", str(date.today()))
        .order("created_at", desc=True)
        .execute()
    )
    return response.data  
def request_donation(donation_id):
    """NGO requests a donation. Returns (ok, message)."""
    try:
        get_supabase_client().rpc("request_donation", {"p_donation_id": donation_id}).execute()
        return True, "Request sent! The donor can now see it."
    except Exception as error:
        return False, f"Could not send request: {error}"


def get_my_requests(ngo_id):
    """Donations this NGO has requested."""
    response = (
        get_supabase_client().table("donations").select("*")
        .eq("requested_by", ngo_id)
        .order("created_at", desc=True)
        .execute()
    )
    return response.data