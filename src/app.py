from flask import Flask

from src.migrate_db import migrate
from src.routes import register_routes


# Creates and configures the Flask application, prepares the database,
# registers all web routes, and returns the ready app object.
def create_app():
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="styles",
        static_url_path="/static",
    )
    app.secret_key = "data_security_secret_key"

    migrate()
    register_routes(app)

    return app
