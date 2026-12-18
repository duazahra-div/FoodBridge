"""Input validation helpers shared by all modules."""
import re

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

# Roles a person may choose when registering (admin is never self-service)
REGISTERABLE_ROLES = {
    "provider": "Food Provider (restaurant, hotel, bakery, caterer)",
    "ngo": "NGO / Orphanage / Shelter",
    "individual": "Individual",
}

ROLE_LABELS = {
    "provider": "Food Provider",
    "ngo": "NGO / Orphanage / Shelter",
    "individual": "Individual",
    "admin": "Admin",
}


def validate_email(email: str):
    """Return an error message, or None if the email looks valid."""
    if not email or not EMAIL_PATTERN.match(email.strip()):
        return "Please enter a valid email address."
    return None


def validate_password(password: str):
    """Return an error message, or None if the password is acceptable."""
    if not password or len(password) < 8:
        return "Password must be at least 8 characters long."
    return None


def validate_registration(email, password, full_name, role, organization_name) -> list:
    """Return a list of error messages (empty list means valid)."""
    errors = []
    if not full_name or not full_name.strip():
        errors.append("Full name is required.")
    email_error = validate_email(email)
    if email_error:
        errors.append(email_error)
    password_error = validate_password(password)
    if password_error:
        errors.append(password_error)
    if role not in REGISTERABLE_ROLES:
        errors.append("Please choose a valid account type.")
    if role in ("provider", "ngo") and not (organization_name and organization_name.strip()):
        errors.append("Organization name is required for providers and NGOs.")
    return errors

def validate_donation(food_name, location) -> list:
    errors = []
    if not food_name or not food_name.strip():
        errors.append("Food name is required.")
    if not location or not location.strip():
        errors.append("Pickup location is required.")
    return errors