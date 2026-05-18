try:
    from src.migrate_db import migrate
except ModuleNotFoundError:
    from migrate_db import migrate


if __name__ == "__main__":
    migrate()
    print("Database initialized or updated safely. Existing data was preserved.")
