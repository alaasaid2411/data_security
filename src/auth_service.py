from src.database import * 
from src.security import PasswordHasher
from src.validators import validate_credit_card, validate_password, validate_username

# routes.py  →  auth_service.py  →  database.py
# routes call these functions, and these functions use the database.


#object for hashing passwords.
password_hasher = PasswordHasher()

# save log-in function 
def authenticate_user(username, password):
    # searches the user in the database.
    user = get_user_by_username(username)

    if not user:
        return None, "User not found"
    # unpacks the row
    user_id, db_username, db_password_hash, role, status = user

    # checks the password
    if password_hasher.hash(password) != db_password_hash:
        return None, "Wrong password"

    update_user_status(db_username, "logged_in")
    # returns user data
    return {
        "id": user_id,
        "username": db_username,
        "role": role,
        "status": "logged_in",
    }, ""

# checks if username already exists.
def username_exists(username):
    return get_user_by_username(username) is not None

# creates : username and cridet 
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
def reset_user_password(username, new_password):
    #validates the new password
    is_valid_password, password_message = validate_password(new_password)
    if not is_valid_password:
        return False, password_message
    hashed_password = password_hasher.hash(new_password)
    update_password(username, hashed_password)
    return True, ""

#unsafe login
def authenticate_user_vulnerable(username, password):
    # step 1 hash the password
    hashed_password = password_hasher.hash(password)
    #builds SQL manually using string concatenation and then its the attack of OR 1=1 -- 
    user_row, query = vulnerable_get_user_by_login(username, hashed_password)
    if not user_row:
        return None, "Vulnerable login failed", query
    # Converts database row into dictionary
    user = row_to_user(user_row)
    update_user_status(user["username"], "logged_in")
    user["status"] = "logged_in"
    return user, "", query


def logout_user(username):
    if username:
        update_user_status(username, "logged_out")
