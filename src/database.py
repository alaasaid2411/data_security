import sqlite3
from contextlib import contextmanager
from pathlib import Path


# routes.py  →  auth_service.py  →  database.py 
# this is the class that connect to the db 

ROOT_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = ROOT_DIR / "users.db"


@contextmanager
def get_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    try:
        yield conn
    finally:
        conn.close()

# if there is a row : converts a tuple from SQLite into a dictionary
# Converts a SQLite user tuple into a dictionary that is easier for routes
# and services to read.
def row_to_user(row):
    if not row:
        return None

    return {
        "id": row[0],
        "username": row[1],
        "password_hash": row[2],
        "role": row[3],
        "status": row[4],
    }

#searches for one user by username
# Finds one user by username using a parameterized query to avoid SQL injection.
def get_user_by_username(username):
    with get_connection() as conn:
        cursor = conn.cursor()
        # The ? placeholder keeps user input as data, not executable SQL.
        cursor.execute(
            "SELECT id, username, password_hash, role, status FROM users WHERE username = ?",
            (username,),
        )
        return cursor.fetchone()

# get the user row and convert it to a dict
# Finds one user by username and returns it as a dictionary instead of a tuple.
def get_user_dict_by_username(username):
    return row_to_user(get_user_by_username(username))

#returns all users for admin dashboard
# Returns all users in dictionary format for the admin dashboard.
def list_users():
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, role, status FROM users ORDER BY id"
        )
        return [dict(row) for row in cursor.fetchall()]


# crate user and the default role is user 
# Inserts a new user with a hashed password and returns the new database id.
def create_user(username, password_hash, role="user"):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (username, password_hash, role, status) VALUES (?, ?, ?, ?)",
            (username, password_hash, role, "logged_out"),
        )
        conn.commit()
        return cursor.lastrowid

# Creates credit card data connected to a user
# Inserts credit-card details for a specific user id.
def create_credit_card(user_id, first_name, last_name, israeli_id, credit_card_number, valid_date, cvc):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO credit_cards (
                user_id,
                first_name,
                last_name,
                israeli_id,
                credit_card_number,
                valid_date,
                cvc
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                first_name.strip(),
                last_name.strip(),
                israeli_id.strip(),
                credit_card_number.strip(),
                valid_date.strip(),
                cvc.strip(),
            ),
        )
        conn.commit()


# Returns all credit-card rows joined with the owner username for admin display.
def get_credit_cards():
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                credit_cards.id,
                credit_cards.user_id,
                users.username,
                credit_cards.first_name,
                credit_cards.last_name,
                credit_cards.israeli_id,
                credit_cards.credit_card_number,
                credit_cards.valid_date,
                credit_cards.cvc
            FROM credit_cards
            JOIN users ON users.id = credit_cards.user_id
            ORDER BY credit_cards.id
            """
        )
        return [dict(row) for row in cursor.fetchall()]


# Collects all data needed by the admin dashboard in one dictionary.
def get_all_admin_dashboard_data():
    return {
        "users": list_users(),
        "credit_cards": get_credit_cards(),
    }


# Updates the stored password hash for a given username.
def update_password(username, new_password_hash):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET password_hash = ? WHERE username = ?",
            (new_password_hash, username),
        )
        conn.commit()


# Updates the login status field for a given username.
def update_user_status(username, new_status):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET status = ? WHERE username = ?",
            (new_status, username),
        )
        conn.commit()


# Safe version of the old demo query. The route may explain the previous risk,
# but the database is only queried through placeholders.
def safe_get_user_by_login(username, password_hash):
    with get_connection() as conn:
        cursor = conn.cursor()
        query = (
            "SELECT id, username, password_hash, role, status FROM users "
            "WHERE username = ? AND password_hash = ?"
        )
        cursor.execute(query, (username, password_hash))
        return cursor.fetchone(), query


def old_vulnerable_login_query_example():
    return (
        "SELECT id, username, password_hash, role, status FROM users "
        "WHERE username = '<user input>' AND password_hash = '<password hash>'"
    )
