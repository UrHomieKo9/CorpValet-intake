"""
validators.py
Server-side validation for the intake form. Client-side JS gives
instant feedback, but every field is re-checked here — the server
never trusts the browser.
"""

import re

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
VALID_ENTITY_TYPES = {"LLC", "Corporation"}
VALID_YES_NO = {"Yes", "No"}

REQUIRED_FIELDS = [
    "full_name",
    "email",
    "business_name",
    "entity_type",
    "state_of_formation",
    "registered_agent_required",
]

FIELD_LABELS = {
    "full_name": "Full name",
    "email": "Email",
    "business_name": "Business name",
    "entity_type": "Entity type",
    "state_of_formation": "State of formation",
    "registered_agent_required": "Registered agent required",
}


def validate_submission(form_data: dict) -> dict:
    """
    Returns a dict of {field_name: error_message} for anything invalid.
    An empty dict means the submission is clean.
    """
    errors = {}

    for field in REQUIRED_FIELDS:
        value = (form_data.get(field) or "").strip()
        if not value:
            errors[field] = f"{FIELD_LABELS[field]} is required."

    if "email" not in errors:
        email = form_data["email"].strip()
        if not EMAIL_PATTERN.match(email):
            errors["email"] = "Enter a valid email address."

    if "entity_type" not in errors:
        if form_data["entity_type"].strip() not in VALID_ENTITY_TYPES:
            errors["entity_type"] = "Select LLC or Corporation."

    if "registered_agent_required" not in errors:
        if form_data["registered_agent_required"].strip() not in VALID_YES_NO:
            errors["registered_agent_required"] = "Select Yes or No."

    return errors
