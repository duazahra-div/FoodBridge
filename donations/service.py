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