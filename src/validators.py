import re


USERNAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_]{2,19}$")
PASSWORD_PATTERN = re.compile(r"^(?=.*[A-Za-z])(?=.*\d).{6,}$")
ISRAELI_ID_PATTERN = re.compile(r"^\d{9}$")
CREDIT_CARD_PATTERN = re.compile(r"^(?:\d[ -]?){13,19}$")
VALID_DATE_PATTERN = re.compile(r"^(0[1-9]|1[0-2])/\d{2}$")
CVC_PATTERN = re.compile(r"^\d{3}$")
SQL_INJECTION_PATTERNS = [
    re.compile(r"'", re.IGNORECASE),
    re.compile(r'"', re.IGNORECASE),
    re.compile(r";", re.IGNORECASE),
    re.compile(r"--", re.IGNORECASE),
    re.compile(r"/\*", re.IGNORECASE),
    re.compile(r"\*/", re.IGNORECASE),
    re.compile(r"\bor\s+1\s*=\s*1\b", re.IGNORECASE),
    re.compile(r"\bor\s+['\"]?1['\"]?\s*=\s*['\"]?1['\"]?", re.IGNORECASE),
    re.compile(r"\bunion\s+select\b", re.IGNORECASE),
    re.compile(r"\bunion\b", re.IGNORECASE),
    re.compile(r"\bselect\b", re.IGNORECASE),
    re.compile(r"\bdrop\b", re.IGNORECASE),
    re.compile(r"\binsert\b", re.IGNORECASE),
    re.compile(r"\bdelete\b", re.IGNORECASE),
    re.compile(r"\bupdate\b", re.IGNORECASE),
    re.compile(r"\bxp_", re.IGNORECASE),
    re.compile(r"\binformation_schema\b", re.IGNORECASE),
]


# Validation is a secondary defense layer. SQL safety must still come from
# parameterized queries, because blacklists cannot cover every possible attack.
def is_suspicious_sql_input(value):
    text = value or ""
    return any(pattern.search(text) for pattern in SQL_INJECTION_PATTERNS)


def contains_sql_injection_pattern(value):
    return is_suspicious_sql_input(value)


def validate_no_sql_injection(value, field_name="Input"):
    if is_suspicious_sql_input(value):
        return False, f"{field_name} contains suspicious SQL characters or keywords."
    return True, ""


def validate_text_field(value, field_name="Input", required=True):
    text = (value or "").strip()
    if required and not text:
        return False, f"{field_name} is required."

    # This rejects obvious SQL Injection strings before they reach service
    # logic. It is only an extra layer; parameterized SQL queries remain the
    # real protection because filters can never catch every attack variant.
    return validate_no_sql_injection(text, field_name)


# Checks that a username starts with a letter and contains only allowed
# characters with a length of 3-20.
def validate_username(username):
    is_safe, message = validate_text_field(username, "Username")
    if not is_safe:
        return False, message

    if not USERNAME_PATTERN.fullmatch((username or "").strip()):
        return False, "Username must start with a letter and use 3-20 letters, numbers, or underscores."
    return True, ""


# Checks that a password has at least 6 characters and includes letters
# and numbers.
def validate_password(password):
    is_safe, message = validate_no_sql_injection(password, "Password")
    if not is_safe:
        return False, message

    if not PASSWORD_PATTERN.fullmatch(password or ""):
        return False, "Password must be at least 6 characters and include letters and numbers."
    return True, ""


# Checks that an Israeli ID contains exactly 9 digits.
def validate_israeli_id(israeli_id):
    if not ISRAELI_ID_PATTERN.fullmatch((israeli_id or "").strip()):
        return False, "Israeli ID must contain exactly 9 digits."
    return True, ""


# Checks that a credit-card number has 13-19 digits, allowing spaces
# or hyphens as separators.
def validate_credit_card_number(credit_card_number):
    value = (credit_card_number or "").strip()
    normalized = re.sub(r"[ -]", "", value)
    if not CREDIT_CARD_PATTERN.fullmatch(value) or not normalized.isdigit():
        return False, "Credit card number must contain 13-19 digits, optionally separated by spaces or hyphens."
    return True, ""


# Checks that the credit-card expiration date uses MM/YY format.
def validate_valid_date(valid_date):
    if not VALID_DATE_PATTERN.fullmatch((valid_date or "").strip()):
        return False, "Expiration date must use MM/YY format."
    return True, ""


# Checks that the CVC contains exactly 3 digits.
def validate_cvc(cvc):
    if not CVC_PATTERN.fullmatch((cvc or "").strip()):
        return False, "CVC must contain exactly 3 digits."
    return True, ""


# Validates all credit-card form fields together and returns the first
# validation error found.
def validate_credit_card(first_name, last_name, israeli_id, credit_card_number, valid_date, cvc):
    required_fields = {
        "First name": first_name,
        "Last name": last_name,
    }
    for label, value in required_fields.items():
        is_safe, message = validate_text_field(value, label)
        if not is_safe:
            return False, message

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
