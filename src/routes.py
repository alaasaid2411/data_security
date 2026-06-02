from flask import flash, redirect, render_template, request, session, url_for

from src.auth_service import *
from src.database import get_all_admin_dashboard_data

# routes.py  →  auth_service.py  →  database.py
# this class call the authentication and the auth connect the database class 
# Attaches all URL routes to the Flask app and connects each page
# to the matching authentication/database service function.
def register_routes(app):
    # Redirects the site root to the login page.
    @app.route("/")
    def home():
        return redirect(url_for("login"))

    # Shows the secure login form and, on submit, authenticates the user
    # with hashed-password comparison and redirects by role.
    @app.route("/login", methods=["GET", "POST"])
    def login():
        message = ""

        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]

            user, message = authenticate_user(username, password)

            if user:
                session["username"] = user["username"]
                session["role"] = user["role"]
                session.pop("sql_injection_demo", None)
                flash("Logged in successfully.", "success")

                if user["role"] == "admin":
                    return redirect(url_for("admin_page"))

                return redirect(url_for("user_page"))

        return render_template("login.html", message=message)

    # Shows the registration form and, on submit, validates user and
    # credit-card details before creating the account.
    @app.route("/register", methods=["GET", "POST"])
    def register():
        message = ""

        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]
            card_data = {
                "first_name": request.form["first_name"],
                "last_name": request.form["last_name"],
                "israeli_id": request.form["israeli_id"],
                "credit_card_number": request.form["credit_card_number"],
                "valid_date": request.form["valid_date"],
                "cvc": request.form["cvc"],
            }

            created, message = register_user(username, password, card_data)

            if created:
                flash("Account created successfully. You can log in now.", "success")
                return redirect(url_for("login"))

        return render_template("register.html", message=message)

    # Shows the admin dashboard only to logged-in admins, including
    # all users and saved credit-card records.
    @app.route("/admin")
    def admin_page():
        if "username" not in session or session.get("role") != "admin":
            return redirect(url_for("login"))

        dashboard_data = get_all_admin_dashboard_data()
        return render_template(
            "admin.html",
            username=session.get("username"),
            users=dashboard_data["users"],
            credit_cards=dashboard_data["credit_cards"],
            sql_injection_demo=session.get("sql_injection_demo"),
        )

    # Shows the normal user page only to logged-in users with role "user".
    @app.route("/user")
    def user_page():
        if "username" not in session or session.get("role") != "user":
            return redirect(url_for("login"))

        return render_template("user.html", username=session.get("username"))

    # Starts the password-reset flow by checking that the username exists
    # and storing permission to reset that specific account in the session.
    @app.route("/forgot-password", methods=["GET", "POST"])
    def forgot_password():
        message = ""

        if request.method == "POST":
            username = request.form["username"]

            if username_exists(username):
                session["reset_allowed_for"] = username
                return redirect(url_for("reset_password", username=username))

            message = "Username does not exist"

        return render_template("forgot_pass.html", message=message)

    # Lets a user set a new password only after the forgot-password route
    # has approved a reset for the same username.
    @app.route("/reset-password/<username>", methods=["GET", "POST"])
    def reset_password(username):
        if session.get("reset_allowed_for") != username:
            return redirect(url_for("forgot_password"))

        message = ""

        if request.method == "POST":
            new_password = request.form["new_password"]
            updated, message = reset_user_password(username, new_password)
            if updated:
                session.pop("reset_allowed_for", None)
                flash("Password updated successfully.", "success")
                return redirect(url_for("login"))

        return render_template("reset_pass.html", username=username, message=message)

    # Shows the old SQL injection idea without keeping an exploitable endpoint.
    # The submitted site must be safe, so this route never concatenates input
    # into SQL and never logs the visitor in through the demo.
    @app.route("/vulnerable-login", methods=["GET", "POST"])
    def vulnerable_login():
        message = ""
        demo = None

        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]

            demo = run_safe_sql_injection_demo(username, password)
            session["sql_injection_demo"] = demo
            if demo["blocked"]:
                message = "Blocked suspicious SQL Injection input. The database was not queried with that payload."
            else:
                message = "Demo completed safely. Input was handled as data, not SQL code."

        return render_template(
            "vulnerable_login.html",
            message=message,
            demo=demo,
        )

    # Displays an educational explanation only. It no longer exposes admin
    # data or credit cards, because the attack is not actually executed.
    @app.route("/sql-injection-demo")
    def sql_injection_demo():
        return render_template(
            "sql_injection_demo.html",
            demo=session.get("sql_injection_demo"),
        )

    # Logs out the current user by updating the database status and
    # clearing all session values.
    @app.route("/logout", methods=["GET", "POST"])
    def logout():
        logout_user(session.get("username"))
        session.clear()
        return redirect(url_for("login"))
