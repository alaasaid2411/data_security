import sqlite3
from pathlib import Path


# routes.py  →  auth_service.py  →  database.py 
# this is the class that connect to the db 

ROOT_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = ROOT_DIR / "users.db"


def get_connection():
    return sqlite3.connect(DATABASE_PATH)

# if there is a row : converts a tuple from SQLite into a dictionary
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
def get_user_by_username(username):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, password_hash, role, status FROM users WHERE username = ?",
            (username,),
        )
        return cursor.fetchone()

# get the user row and convert it to a dict
def get_user_dict_by_username(username):
    return row_to_user(get_user_by_username(username))

#returns all users for admin dashboard
def list_users():
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, username, role, status FROM users ORDER BY id"
        )
        return [dict(row) for row in cursor.fetchall()]


# crate user and the default role is user 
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


def get_all_admin_dashboard_data():
    return {
        "users": list_users(),
        "credit_cards": get_credit_cards(),
    }


def update_password(username, new_password_hash):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET password_hash = ? WHERE username = ?",
            (new_password_hash, username),
        )
        conn.commit()


def update_user_status(username, new_status):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE users SET status = ? WHERE username = ?",
            (new_status, username),
        )
        conn.commit()


def vulnerable_get_user_by_login(username, password_hash):
    with get_connection() as conn:
        cursor = conn.cursor()
        query = (
            "SELECT id, username, password_hash, role, status FROM users "
            "WHERE username = '" + username + "' "
            "AND password_hash = '" + password_hash + "'"
        )
        cursor.execute(query)
        return cursor.fetchone(), query
