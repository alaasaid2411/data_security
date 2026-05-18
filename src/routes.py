from flask import flash, redirect, render_template, request, session, url_for

from src.auth_service import *
from src.database import get_all_admin_dashboard_data

# routes.py  →  auth_service.py  →  database.py
# this class call the authentication and the auth connect the database class 


def register_routes(app):
    @app.route("/")
    def home():
        return redirect(url_for("login"))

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

    @app.route("/user")
    def user_page():
        if "username" not in session or session.get("role") != "user":
            return redirect(url_for("login"))

        return render_template("user.html", username=session.get("username"))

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

    @app.route("/vulnerable-login", methods=["GET", "POST"])
    def vulnerable_login():
        message = ""
        executed_query = ""

        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]

            user, message, executed_query = authenticate_user_vulnerable(username, password)

            if user:
                session["username"] = user["username"]
                session["role"] = user["role"]
                session["sql_injection_demo"] = {
                    "attacker_input": username,
                    "executed_query": executed_query,
                    "became_user": user["username"],
                    "became_role": user["role"],
                }
                flash("SQL Injection demo succeeded. The attacker is now logged in.", "danger")
                return redirect(url_for("sql_injection_demo"))

        return render_template(
            "vulnerable_login.html",
            message=message,
            executed_query=executed_query,
        )

    @app.route("/sql-injection-demo")
    def sql_injection_demo():
        if "username" not in session or "sql_injection_demo" not in session:
            return redirect(url_for("vulnerable_login"))

        dashboard_data = get_all_admin_dashboard_data()
        return render_template(
            "sql_injection_demo.html",
            demo=session["sql_injection_demo"],
            users=dashboard_data["users"],
            credit_cards=dashboard_data["credit_cards"],
        )

    @app.route("/logout", methods=["GET", "POST"])
    def logout():
        logout_user(session.get("username"))
        session.clear()
        return redirect(url_for("login"))
