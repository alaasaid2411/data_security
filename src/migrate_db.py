import sqlite3

try:
    from src.database import DATABASE_PATH
    from src.security import PasswordHasher
except ModuleNotFoundError:
    from database import DATABASE_PATH
    from security import PasswordHasher

# username , password , role
SEED_USERS = [
    ("admin", "admin123", "admin"),
    ("alaa", "user1_alaa", "user"),
    ("asel", "user2_asel", "user"),
    ("mrwa", "user3_mrwa", "user"),
    ("mira", "user4_mira", "user"),
    ("rema", "user5_rema", "user"),
    ("mdhat", "user6_mdhat", "user"),
    ("hsn", "user7_hsn", "user"),
    ("dodd", "user8_dodd", "user"),
    ("safa", "user9_safa", "user"),
    ("shada","user10_shada", "user"),

]

# credit-card of each user by username
# first_name, last_name, israeli_id, credit_card_number, valid_date, cvc
CARD_BY_USERNAME = {
    "admin": (
        "Admin",
        "User",
        "123456789",
        "4111 1111 1111 1111",
        "12/28",
        "123",
    ),

    "alaa": (
        "Alaa",
        "Saed",
        "234567891",
        "4242 4242 4242 4242",
        "11/27",
        "234",
    ),

    "asel": (
        "Asel",
        "Khatib",
        "345678912",
        "4000 0000 0000 0002",
        "10/29",
        "345",
    ),

    "mrwa": (
        "Mrwa",
        "Hassan",
        "456789123",
        "5555 5555 5555 4444",
        "09/28",
        "456",
    ),

    "mira": (
        "Mira",
        "Mizrahi",
        "567891234",
        "5105 1051 0510 5100",
        "08/30",
        "567",
    ),

    "rema": (
        "Rema",
        "BenDavid",
        "678912345",
        "3782 822463 10005",
        "07/27",
        "678",
    ),

    "mdhat": (
        "Mdhat",
        "Caty",
        "789123456",
        "6011 1111 1111 1117",
        "06/29",
        "789",
    ),

    "hsn": (
        "Hsn",
        "Bar",
        "891234567",
        "3530 1113 3330 0000",
        "05/28",
        "890",
    ),

    "dodd": (
        "Dodd",
        "Levi",
        "912345678",
        "2223 0031 2200 3222",
        "04/30",
        "901",
    ),

    "safa": (
        "Safa",
        "Shalom",
        "135792468",
        "3056 9309 0259 04",
        "03/29",
        "012",
    ),

    "shada": (
        "Shada",
        "Aviv",
        "246813579",
        "3566 0020 2036 0505",
        "02/31",
        "111",
    ),
}
# the connection between the users and the credit by the id of the user 
# create the users table 
# Creates the database tables if they do not already exist.
def create_tables(cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            status TEXT NOT NULL
        )
        """
    )
    # create the credit_cards table 
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS credit_cards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            israeli_id TEXT NOT NULL,
            credit_card_number TEXT NOT NULL,
            valid_date TEXT NOT NULL,
            cvc TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )

# add the defult users
# dont save the password in the data as password regular make hacj to it password_hasher.hash  
# Inserts the default users only when they are missing, storing hashed
# passwords instead of plain-text passwords.
def seed_users(cursor, password_hasher):
    for username, password, role in SEED_USERS:
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            continue

        cursor.execute(
            "INSERT INTO users (username, password_hash, role, status) VALUES (?, ?, ?, ?)",
            (username, password_hasher.hash(password), role, "logged_out"),
        )

# add there credit card information 

# Adds missing credit-card records for users that do not already have one.
def seed_missing_credit_cards(cursor):
    cursor.execute("SELECT id, username FROM users ORDER BY id")
    users = cursor.fetchall()

    for index, (user_id, username) in enumerate(users, start=1):
        cursor.execute("SELECT id FROM credit_cards WHERE user_id = ?", (user_id,))
        # if the user have a cridet card already skip to the next user
        if cursor.fetchone():
            continue

        card = CARD_BY_USERNAME.get(
            username,
            (
                username.title(),
                "User",
                f"{100000000 + index:09d}",
                f"4111 1111 1111 {index:04d}",
                "12/29",
                f"{index % 1000:03d}",
            ),
        )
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
            #put user_id first, then unpack all card fields.
            (user_id, *card),
        )


def upgrade_seed_password_hashes(cursor, password_hasher):
    for username, password, _role in SEED_USERS:
        cursor.execute(
            "SELECT password_hash FROM users WHERE username = ?",
            (username,),
        )
        row = cursor.fetchone()
        if not row:
            continue

        stored_hash = row[0]
        if password_hasher.is_legacy_hash(stored_hash) and password_hasher.verify(password, stored_hash):
            cursor.execute(
                "UPDATE users SET password_hash = ? WHERE username = ?",
                (password_hasher.hash(password), username),
            )

# main function.

# Runs the full database setup: creates tables, seeds users, seeds cards,
# and commits the changes while preserving existing records.
def migrate():
    #Creates the password hasher.
    password_hasher = PasswordHasher()
    conn = sqlite3.connect(DATABASE_PATH)
    try:
        #Connect , Creates a cursor, which is used to run SQL commands. 
        #Creates tables, add the defult users , c-card 
        cursor = conn.cursor()
        create_tables(cursor)
        seed_users(cursor, password_hasher)
        seed_missing_credit_cards(cursor)
        upgrade_seed_password_hashes(cursor, password_hasher)
        # save in the db 
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    migrate()
    print(f"Database migrated safely: {DATABASE_PATH}")
