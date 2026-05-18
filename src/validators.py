import re


USERNAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_]{2,19}$")
PASSWORD_PATTERN = re.compile(r"^(?=.*[A-Za-z])(?=.*\d).{6,}$")
ISRAELI_ID_PATTERN = re.compile(r"^\d{9}$")
CREDIT_CARD_PATTERN = re.compile(r"^(?:\d[ -]?){13,19}$")
VALID_DATE_PATTERN = re.compile(r"^(0[1-9]|1[0-2])/\d{2}$")
CVC_PATTERN = re.compile(r"^\d{3}$")


def validate_username(username):
    if not USERNAME_PATTERN.fullmatch((username or "").strip()):
        return False, "Username must start with a letter and use 3-20 letters, numbers, or underscores."
    return True, ""


def validate_password(password):
    if not PASSWORD_PATTERN.fullmatch(password or ""):
        return False, "Password must be at least 6 characters and include letters and numbers."
    return True, ""


def validate_israeli_id(israeli_id):
    if not ISRAELI_ID_PATTERN.fullmatch((israeli_id or "").strip()):
        return False, "Israeli ID must contain exactly 9 digits."
    return True, ""


def validate_credit_card_number(credit_card_number):
    value = (credit_card_number or "").strip()
    normalized = re.sub(r"[ -]", "", value)
    if not CREDIT_CARD_PATTERN.fullmatch(value) or not normalized.isdigit():
        return False, "Credit card number must contain 13-19 digits, optionally separated by spaces or hyphens."
    return True, ""


def validate_valid_date(valid_date):
    if not VALID_DATE_PATTERN.fullmatch((valid_date or "").strip()):
        return False, "Expiration date must use MM/YY format."
    return True, ""


def validate_cvc(cvc):
    if not CVC_PATTERN.fullmatch((cvc or "").strip()):
        return False, "CVC must contain exactly 3 digits."
    return True, ""


def validate_credit_card(first_name, last_name, israeli_id, credit_card_number, valid_date, cvc):
    required_fields = {
        "First name": first_name,
        "Last name": last_name,
    }
    for label, value in required_fields.items():
        if not (value or "").strip():
            return False, f"{label} is required."

    checks = [
        validate_israeli_id(israeli_id),
        validate_credit_card_number(credit_card_number),
        validate_valid_date(valid_date),
        validate_cvc(cvc),
    ]
    for is_valid, message in checks:
        if not is_valid:
            return False, message

    return True, ""
