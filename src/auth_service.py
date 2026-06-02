import logging
import sqlite3

from src.database import * 
from src.security import PasswordHasher
from src.validators import validate_credit_card, validate_no_sql_injection, validate_password, validate_username

# routes.py  →  auth_service.py  →  database.py
# routes call these functions, and these functions use the database.


#object for hashing passwords.
password_hasher = PasswordHasher()
LOGIN_FAILED_MESSAGE = "Invalid input or login failed."

# save log-in function 
# Authenticates a user safely by reading the user row, hashing the entered
# password, comparing hashes, and marking the user as logged in.
def authenticate_user(username, password):
    is_safe_username, username_message = validate_no_sql_injection(username, "Username")
    if not is_safe_username:
        return None, LOGIN_FAILED_MESSAGE

    is_safe_password, password_message = validate_no_sql_injection(password, "Password")
    if not is_safe_password:
        return None, LOGIN_FAILED_MESSAGE

    try:
        # Searches the user with a parameterized query in database.py. User
        # input is sent as a value, so SQL syntax typed in the form cannot
        # change the WHERE clause or bypass the password check.
        user = get_user_by_username(username)

        if not user:
            return None, LOGIN_FAILED_MESSAGE
        # unpacks the row
        user_id, db_username, db_password_hash, role, status = user

        # checks the password without exposing the saved hash.
        if not password_hasher.verify(password, db_password_hash):
            return None, LOGIN_FAILED_MESSAGE

        if password_hasher.is_legacy_hash(db_password_hash):
            update_password(db_username, password_hasher.hash(password))

        update_user_status(db_username, "logged_in")
        # returns user data
        return {
            "id": user_id,
            "username": db_username,
            "role": role,
            "status": "logged_in",
        }, ""
    except sqlite3.DatabaseError:
        # Do not expose raw database errors in the page. Internal details can
        # reveal table names or query structure, so users get a generic message.
        logging.exception("Database error during login")
        return None, LOGIN_FAILED_MESSAGE

# checks if username already exists.
# Returns True when a user with this username already exists in the database.
def username_exists(username):
    is_safe, _message = validate_no_sql_injection(username, "Username")
    if not is_safe:
        return False
    return get_user_by_username(username) is not None

# creates : username and cridet 
# Validates registration input, hashes the password, creates the user,
# and saves the connected credit-card details.
def register_user(username, password, card_data=None):
    #Removes spaces before/after username.
    username = username.strip()
    #validate username
    is_valid_username, username_message = validate_username(username)
    if not is_valid_username:
        return False, username_message
    #validate password
    is_valid_password, password_message = validate_password(password)
    if not is_valid_password:
        return False, password_message
    #check duplicate username
    if username_exists(username):
        return False, "Username already exists"
    #check that credit card info exists
    if card_data is None:
        return False, "have to init credit card information."
    #validate credit card data
    is_valid_card, card_message = validate_credit_card(
        card_data.get("first_name"),
        card_data.get("last_name"),
        card_data.get("israeli_id"),
        card_data.get("credit_card_number"),
        card_data.get("valid_date"),
        card_data.get("cvc"),
    )
    if not is_valid_card:
        return False, card_message
    #everything is okay, hash password and creaate user and credit card in the database
    hashed_password = password_hasher.hash(password)
    user_id = create_user(username, hashed_password)
    create_credit_card(
        user_id,
        card_data["first_name"],
        card_data["last_name"],
        card_data["israeli_id"],
        card_data["credit_card_number"],
        card_data["valid_date"],
        card_data["cvc"],
    )
    return True, ""

# changes a user password.
# Validates and hashes a new password, then updates the stored password hash.
def reset_user_password(username, new_password):
    #validates the new password
    is_valid_password, password_message = validate_password(new_password)
    if not is_valid_password:
        return False, password_message
    hashed_password = password_hasher.hash(new_password)
    update_password(username, hashed_password)
    return True, ""

# Safe educational SQL Injection demo. It shows the old vulnerable idea, but
# never executes raw SQL and never logs in a user through the demo route.
def run_safe_sql_injection_demo(username, password):
    is_safe_username, username_message = validate_no_sql_injection(username, "Username")
    is_safe_password, password_message = validate_no_sql_injection(password, "Password")

    demo = {
        "attacker_input": username,
        "old_vulnerable_query": old_vulnerable_login_query_example(),
        "safe_query": (
            "SELECT id, username, password_hash, role, status FROM users "
            "WHERE username = ? AND password_hash = ?"
        ),
        "blocked": not is_safe_username or not is_safe_password,
        "message": username_message or password_message,
    }

    if demo["blocked"]:
        return demo

    # The demo route uses placeholders too. No user text is concatenated into
    # the SQL command, so payloads cannot change the WHERE clause. This keeps
    # the page educational without leaving a real login bypass in the project.
    hashed_password = password_hasher.hash(password)
    user_row, query = safe_get_user_by_login(username, hashed_password)
    demo["safe_query"] = query
    demo["matched_user"] = row_to_user(user_row)["username"] if user_row else "No user matched"
    return demo


# Marks a user as logged out when a username is available.
def logout_user(username):
    if username:
        update_user_status(username, "logged_out")
