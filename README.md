# Data Security - Classwork 2 Login Management System

## Project Overview

This project is a Flask web application for a Data Security class assignment. It started as a Classwork 1 login/register system and was extended for Classwork 2 with SQLite credit card data, validation, an admin dashboard, and an intentional SQL Injection demonstration page.

The project still uses a simple SQLite database file:

```text
users.db
```

You can open and edit this file manually with DB Browser for SQLite.

## Main Features

- Safe regular login route using parameterized SQL queries.
- Register page for creating standard users.
- Every registered user has credit card information.
- SQLite database with `users` and `credit_cards` tables.
- At least 10 users in the database, including an admin.
- Admin and standard user roles.
- Admin dashboard that shows all users and all credit cards.
- Forgot password and reset password flow.
- Session-based login and logout.
- User status tracking with `logged_in` and `logged_out`.
- Regex validation for username, password, Israeli ID, credit card number, valid date, and CVC.
- Separate intentionally vulnerable login route for SQL Injection demonstration.

## Important Security Design

The project has two login systems on purpose:

| Route | Purpose | SQL Style |
|---|---|---|
| `/login` | Normal safe login | Uses prepared statements |
| `/vulnerable-login` | Classwork SQL Injection demo | Uses unsafe string concatenation intentionally |

The normal login route remains safe. The vulnerable login route exists only to demonstrate how SQL Injection works during the assignment defense.

Example SQL Injection input:

```text
' OR 1=1 --
```

When entered into `/vulnerable-login`, this input can make the SQL condition true and bypass the password check.

## Technologies

- Python
- Flask
- SQLite
- HTML
- CSS
- Regex validation with Python `re`
- SHA-256 hashing with Python `hashlib`

## File Structure

```text
project-root/
|-- main.py
|-- users.db
|-- README.md
|-- WEB_DESIGN_DESCRIPTION.md
|-- submission.txt
|-- src/
    |-- __init__.py
    |-- app.py
    |-- auth_service.py
    |-- database.py
    |-- init_db.py
    |-- migrate_db.py
    |-- routes.py
    |-- security.py
    |-- validators.py
    |-- styles/
    |   |-- style1.css
    |-- templates/
        |-- login.html
        |-- register.html
        |-- admin.html
        |-- user.html
        |-- forgot_pass.html
        |-- reset_pass.html
        |-- vulnerable_login.html
        |-- sql_injection_demo.html
```

## Layered Design Pattern

The project keeps the existing layered Flask structure.

### Entry Point

`main.py`

- Creates the Flask app by calling `create_app()`.
- Runs the application in debug mode when started directly.

### Application Factory

`src/app.py`

- Creates the Flask application.
- Sets the templates folder and static CSS folder.
- Runs the safe database migration.
- Registers all routes.

### Routes Layer

`src/routes.py`

- Contains all HTTP routes.
- Reads form data.
- Uses the service layer for login, register, reset, logout, and vulnerable-login logic.
- Renders templates or redirects users.

Main routes:

- `/`
- `/login`
- `/register`
- `/admin`
- `/user`
- `/forgot-password`
- `/reset-password/<username>`
- `/vulnerable-login`
- `/sql-injection-demo`
- `/logout`

### Service Layer

`src/auth_service.py`

- Handles authentication logic.
- Validates registration data.
- Creates users and credit card records.
- Hashes passwords before saving or comparing.
- Handles password reset.
- Handles logout status updates.
- Contains the intentionally vulnerable authentication function for the SQL Injection demo.

### Database Layer

`src/database.py`

- Opens SQLite connections to `users.db`.
- Contains safe parameterized queries for normal application behavior.
- Lists users and credit card data for the admin dashboard.
- Creates users and credit cards.
- Updates password and login status.
- Contains one intentionally vulnerable raw SQL query function for the demo route.

### Migration Layer

`src/migrate_db.py`

- Creates missing tables safely.
- Seeds at least 10 users.
- Adds credit card data for users who do not already have it.
- Does not use `DROP TABLE`.
- Preserves existing SQLite data.

`src/init_db.py`

- Calls the safe migration.
- Kept for convenience, but it no longer deletes tables.

### Validation Layer

`src/validators.py`

Contains regex validation for:

- Username
- Password
- Israeli ID
- Credit card number
- Expiration date
- CVC

### Security Layer

`src/security.py`

- Contains the `PasswordHasher` class.
- Uses SHA-256 hashing.
- Keeps hashing logic separate from routes and database code.

## Database Schema

The database file is:

```text
users.db
```

### users Table

```sql
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL,
    status TEXT NOT NULL
);
```

### credit_cards Table

```sql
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
);
```

Each credit card belongs to a user through:

```text
credit_cards.user_id -> users.id
```

## Seed Data

The migration adds at least 10 users if they do not already exist.

Example test accounts:

| Username | Password | Role |
|---|---|---|
| `admin` | `admin123` | admin |
| `alaa` | `user123` | user |
| `dana` | `Dana123` | user |
| `moshe` | `Moshe123` | user |
| `mira` | `Mira123` | user |
| `noam` | `Noam123` | user |
| `liron` | `Liron123` | user |
| `tamar` | `Tamar123` | user |
| `yossi` | `Yossi123` | user |
| `sara` | `Sara123` | user |

Passwords are stored as SHA-256 hashes in the database, not as plaintext.

## Validation Rules

| Field | Rule |
|---|---|
| Username | Starts with a letter, 3-20 characters, letters/numbers/underscore |
| Password | At least 6 characters, includes letters and numbers |
| Israeli ID | Exactly 9 digits |
| Credit card number | 13-19 digits, spaces or hyphens allowed |
| Valid date | `MM/YY` format |
| CVC | Exactly 3 digits |

## Regular Login Flow

1. User opens `/login`.
2. User enters username and password.
3. The backend searches for the username with a safe parameterized query.
4. The entered password is hashed.
5. The hash is compared with the saved hash.
6. If correct:
   - username is saved in the session
   - role is saved in the session
   - status is updated to `logged_in`
   - admin users go to `/admin`
   - standard users go to `/user`

## Registration Flow

1. User opens `/register`.
2. User enters account data and credit card data.
3. The backend validates all fields using regex.
4. The backend checks if the username already exists.
5. The user is inserted into the `users` table.
6. The credit card is inserted into the `credit_cards` table with the new user id.

This keeps the Classwork 2 rule that every user has credit card information.

## Admin Dashboard

The admin dashboard is available at:

```text
/admin
```

Only users with role `admin` can access it.

The dashboard shows:

- all users
- all credit card records
- user roles
- login status

## SQL Injection Demonstration

The vulnerable route is:

```text
/vulnerable-login
```

Example attack username:

```text
' OR 1=1 --
```

The vulnerable code intentionally builds SQL using string concatenation. This allows attacker input to become part of the SQL command.

The demo result page is:

```text
/sql-injection-demo
```

It shows:

- attacker input
- SQL query that ran
- the user/role the attacker became
- all users visible to the attacker
- all credit cards visible to the attacker

This route is intentionally unsafe for educational purposes only. The normal `/login` route remains safe.

## Password Reset

The password reset flow does not recover old passwords.

Instead:

1. User enters username at `/forgot-password`.
2. If username exists, the user can enter a new password.
3. The new password is validated.
4. The new password is hashed.
5. The old hash is replaced.

## Running the Project

### 1. Create a virtual environment

```powershell
python -m venv .venv
```

### 2. Activate the virtual environment

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install Flask

```powershell
pip install flask
```

### 4. Safely initialize/update the database

```powershell
python src\init_db.py
```

This preserves existing data.

### 5. Run the application

```powershell
python main.py
```

Open:

```text
http://127.0.0.1:5000
```

## DB Browser for SQLite

To inspect or edit the database:

1. Open DB Browser for SQLite.
2. Open `users.db`.
3. View the `users` table.
4. View the `credit_cards` table.

Notes:

- You can edit normal text fields manually.
- Passwords are hashes, so editing a password manually requires entering a valid hash.
- User roles are stored as text: `admin` or `user`.
- Status is stored as text: `logged_in` or `logged_out`.

## Current Implementation Status

Implemented:

- Layered Flask structure.
- SQLite database with DB Browser-compatible `.db` file.
- Safe migration without `DROP TABLE`.
- Users table.
- Credit cards table.
- At least 10 users.
- Credit card data for every user.
- Safe regular login.
- Register with credit card fields.
- Admin/user role separation.
- Admin dashboard with all users and cards.
- Forgot/reset password.
- Regex validation.
- Intentional SQL Injection demo route.
- SQL Injection result page.
- Flash messages and cleaner UI.

Not production-level and intentionally educational:

- SHA-256 is used for class simplicity. A real system should use bcrypt or Argon2.
- The vulnerable login route is intentionally unsafe for the assignment demo.
- The secret key is hardcoded for local classwork.
- There is no real email-based password reset.
