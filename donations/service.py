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


def get_available_donations(
    food_name=None,
    location=None,
    min_quantity=None,
    expiry_before=None,
):
    """Return available, non-expired donations matching optional filters."""
    query = (
        get_supabase_client()
        .table("donations")
        .select("*")
        .eq("status", "available")
        .gte("expiry_date", str(date.today()))
    )

    if food_name and food_name.strip():
        query = query.ilike("food_name", f"%{food_name.strip()}%")

    if location and location.strip():
        query = query.ilike("location", f"%{location.strip()}%")

    if min_quantity and min_quantity > 0:
        query = query.gte("quantity", int(min_quantity))

    if expiry_before:
        query = query.lte("expiry_date", str(expiry_before))

    response = query.order("created_at", desc=True).execute()
    return response.data
def request_donation(donation_id):
    """NGO requests a donation. Returns (ok, message)."""
    try:
        get_supabase_client().rpc("request_donation", {"p_donation_id": donation_id}).execute()
        return True, "Request sent! The donor can now see it."
    except Exception as error:
        return False, f"Could not send request: {error}"
def respond_to_donation(donation_id, accept):
    """Donor accepts or rejects an NGO's request."""
    try:
        get_supabase_client().rpc(
            "respond_to_donation",
            {
                "p_donation_id": donation_id,
                "p_accept": accept,
            },
        ).execute()

        if accept:
            return True, "Donation request accepted."
        return True, "Request rejected. Donation is available again."

    except Exception as error:
        return False, f"Could not update request: {error}"


def complete_donation(donation_id):
    """NGO marks an accepted donation as completed."""
    try:
        get_supabase_client().rpc(
            "complete_donation",
            {"p_donation_id": donation_id},
        ).execute()
        return True, "Donation marked as completed."

    except Exception as error:
        return False, f"Could not complete donation: {error}"  
def edit_donation(donation_id, food_name, quantity, unit, expiry_date, location):
    """Update an available donation."""
    try:
        get_supabase_client().rpc(
            "edit_donation",
            {
                "p_donation_id": donation_id,
                "p_food_name": food_name,
                "p_quantity": int(quantity),
                "p_unit": unit,
                "p_expiry_date": str(expiry_date),
                "p_location": location,
            },
        ).execute()
        return True, "Donation updated successfully."
    except Exception as error:
        return False, f"Could not update donation: {error}"


def cancel_donation(donation_id):
    """Cancel an available or requested donation."""
    try:
        get_supabase_client().rpc(
            "cancel_donation",
            {"p_donation_id": donation_id},
        ).execute()
        return True, "Donation cancelled."
    except Exception as error:
        return False, f"Could not cancel donation: {error}"    


def get_my_requests(ngo_id):
    """Donations this NGO has requested."""
    response = (
        get_supabase_client().table("donations").select("*")
        .eq("requested_by", ngo_id)
        .order("created_at", desc=True)
        .execute()
    )
    return response.data

def get_donation_contact(donation_id):
    """Get the other party's contact after a donation is accepted."""
    try:
        response = get_supabase_client().rpc(
            "get_donation_contact",
            {"p_donation_id": donation_id},
        ).execute()

        if response.data:
            return response.data[0], None
        return None, "Contact details were not found."

    except Exception as error:
        return None, f"Could not load contact details: {error}"